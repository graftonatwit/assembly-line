#!/usr/bin/env bash
# Gate loop: CI -> reviewer -> approver, with builder retries. Policy lives in factory/decide.py.
# Needs env: N (issue number), GH_TOKEN, CLAUDE_CODE_OAUTH_TOKEN, RUNNER_TEMP.
set -uo pipefail
source factory/agent.sh
B="factory/issue-$N"
FB="$RUNNER_TEMP/feedback.md"   # last failure output or review, shown to builder and humans
r=0
m=0

field() { python -c "import json,sys;print(json.load(sys.stdin)['$1'])" <<<"$ACTION"; }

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

ci_gate() {
  sleep 20
  if gh pr checks "$B" --watch --interval 10; then CI=green; else CI=red; fi
  : > "$FB"
  if [ "$CI" = red ]; then
    id=$(gh run list --branch "$B" --event pull_request --limit 1 --json databaseId --jq '.[0].databaseId')
    gh run view "$id" --log-failed 2>&1 | tail -n 80 > "$FB"
  fi
}

fix() {  # builder retry, feedback in $FB
  cp "$RUNNER_TEMP/spec.md" spec.md; cp "$FB" feedback.md
  agent "retry-$r" "You are the builder agent. Your last attempt on this branch was rejected. Read feedback.md (CI failure output or reviewer comments) and spec.md, then fix the code and tests. Run: python -m unittest discover -s tests -t . and ruff check . until both pass. Do not touch .github, factory/, or dependency files." \
    --permission-mode acceptEdits --allowedTools "Read,Edit,Write,Bash(python -m unittest:*),Bash(ruff check:*)"
  rm -f spec.md feedback.md
  git add -A && git commit -m "Factory: retry $r for #$N" && git push
}

while true; do
  ci_gate
  ACTION=$(python -m factory.cli ci --ci "$CI" --retries "$r" --cost "$(python -m factory.cost total)"); kind=$(field kind)
  if [ "$kind" = review ]; then
    roles=$(python -c "import json,sys;print(' '.join(json.load(sys.stdin)['roles']))" <<<"$ACTION")
    args=(); : > "$FB"
    for role in $roles; do
      out="$RUNNER_TEMP/review-$role.md"
      git diff origin/main...HEAD | agent "review-$role" "You are the $role reviewer for this change. The diff is on stdin. Check it against the issue: gh issue view $N. Focus on: $(focus "$role"). Reply with a short review; last line exactly 'VERDICT: approve' or 'VERDICT: reject'." \
        --disallowedTools "Edit,Write" --allowedTools "Bash(gh issue view:*)" > "$out"
      { echo "**Reviewer: $role**"; echo; cat "$out"; } > "$out.comment"
      gh pr comment "$B" --body-file "$out.comment"
      cat "$out.comment" >> "$FB"; echo >> "$FB"
      args+=(--verdict "$(tail -n1 "$out" | tr -d '\r' | sed 's/VERDICT: *//')")
    done
    ACTION=$(python -m factory.cli review --ci "$CI" "${args[@]}" --retries "$r" --cost "$(python -m factory.cost total)"); kind=$(field kind)
  fi
  case "$kind" in
    merge)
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
