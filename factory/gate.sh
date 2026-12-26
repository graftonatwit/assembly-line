#!/usr/bin/env bash
# Gate loop: CI -> reviewer -> approver, with builder retries. Policy lives in factory/decide.py.
# Needs env: N (issue number), GH_TOKEN, CLAUDE_CODE_OAUTH_TOKEN, RUNNER_TEMP, AL (Assembly Line checkout),
# PY (system python), CHECK (script with the repo's check command), BASE (default branch), AUTOMERGE (true|false).
set -uo pipefail
source "$AL/factory/agent.sh"
B="factory/issue-$N"
FB="$RUNNER_TEMP/feedback.md"   # last failure output or review, shown to builder and humans
r=0
m=0

field() { "$PY" -c "import json,sys;print(json.load(sys.stdin)['$1'])" <<<"$ACTION"; }

escalate() {  # $1 reason; last failure from $FB is attached
  gh issue edit "$N" --add-label needs-human
  { echo "Needs human: $1"; if [ -s "$FB" ]; then printf '\n```\n'; tail -n 40 "$FB"; printf '```\n'; fi; } > "$RUNNER_TEMP/esc.md"
  gh issue comment "$N" --body-file "$RUNNER_TEMP/esc.md"
}

focus() {
  case "$1" in
    correctness) echo "logic errors, edge cases, and whether the diff does what the issue asks" ;;
    security) echo "injection, secrets, unsafe input handling, risky file or network access" ;;
    tests) echo "whether the tests cover the change and would fail if it broke" ;;
    *) echo "overall correctness against the issue" ;;
  esac
}

ci_gate() {  # the repo's check command here, then its own CI if it has any
  CI=green
  if ! bash "$AL/factory/sandbox.sh" > "$FB" 2>&1; then CI=red; tail -n 80 "$FB" > "$FB.t"; mv "$FB.t" "$FB"; return; fi
  : > "$FB"
  sleep "${CI_WAIT:-20}"  # let the repo's own CI register
  [ "$(gh pr checks "$B" --json name --jq length 2>/dev/null || echo 0)" = 0 ] && return
  if ! gh pr checks "$B" --watch --interval 10; then
    CI=red
    id=$(gh run list --branch "$B" --event pull_request --limit 1 --json databaseId --jq '.[0].databaseId')
    gh run view "$id" --log-failed 2>&1 | tail -n 80 > "$FB"
  fi
}

fix() {  # builder retry, feedback in $FB
  rm -f spec.md feedback.md  # never write through a link left in the repo
  cp "$RUNNER_TEMP/spec.md" spec.md; cp "$FB" feedback.md
  agent "retry-$r" "You are the builder agent. Your last attempt on this branch was rejected. Read feedback.md (CI failure output or reviewer comments) and spec.md, then fix the code and tests. Run: bash $AL/factory/sandbox.sh until it passes. Do not touch .github, factory/, or dependency files." \
    --permission-mode acceptEdits --allowedTools "Bash(bash $AL/factory/sandbox.sh)"
  rm -f spec.md feedback.md
  git add -A && git commit -m "Assembly Line: retry $r for #$N" && git push
}

while true; do
  ci_gate
  ACTION=$("$PY" -m factory.cli ci --ci "$CI" --retries "$r" --cost "$("$PY" -m factory.cost total)"); kind=$(field kind)
  if [ "$kind" = review ]; then
    roles=$("$PY" -c "import json,sys;print(' '.join(json.load(sys.stdin)['roles']))" <<<"$ACTION")
    args=(); : > "$FB"
    for role in $roles; do
      out="$RUNNER_TEMP/review-$role.md"
      { echo "# Issue"; gh issue view "$N" --json title,body --jq '.title + "\n\n" + .body'; echo; echo "# Approved spec"; cat "$RUNNER_TEMP/spec.md"; echo; echo "# Diff"; git diff "origin/$BASE...HEAD"; } | agent "review-$role" "You are the $role reviewer for this change. The issue, the approved spec and the diff are on stdin. Check the diff against the spec and the issue; where they differ, the spec's maintainer answers win. Focus on: $(focus "$role"). Reply with a short review; last line exactly 'VERDICT: approve' or 'VERDICT: reject'." \
        --disallowedTools "Edit,Write,Bash" > "$out"
      { echo "**Reviewer: $role**"; echo; cat "$out"; } > "$out.comment"
      gh pr comment "$B" --body-file "$out.comment"
      cat "$out.comment" >> "$FB"; echo >> "$FB"
      args+=(--verdict "$(tail -n1 "$out" | tr -d '\r' | sed 's/VERDICT: *//')")
    done
    ACTION=$("$PY" -m factory.cli review --ci "$CI" "${args[@]}" --retries "$r" --cost "$("$PY" -m factory.cost total)"); kind=$(field kind)
  fi
  case "$kind" in
    merge)
      if [ "$AUTOMERGE" != true ]; then escalate "ready to merge: checks and reviews passed, low risk. Auto-merge is off for this repo, so merge the PR yourself."; exit 0; fi
      gh pr merge "$B" --squash --delete-branch && exit 0
      # main moved while we ran (parallel factory runs): update the branch, re-run CI and review
      m=$((m + 1))
      if [ "$m" -gt 2 ] || ! gh pr update-branch "$B"; then escalate "merge failed after $m tries"; exit 0; fi
      git fetch -q origin && git reset -q --hard "origin/$B" ;;
    retry)
      r=$((r + 1))
      if ! fix; then escalate "builder retry $r changed nothing or could not push"; exit 0; fi ;;
    *) escalate "$(field reason)"; exit 0 ;;
  esac
done
