# Source after agent.sh. The spec and build stages, shared by the pipeline and the evals.

# spec_agent: reads issue.md, prints the spec.
spec_agent() {
  agent spec "You are the spec agent. Read issue.md and the repo. Write a short spec with these sections: what to change, acceptance criteria, '## Predicted files' (one path per bullet), '## Open questions' (bullets, or the single word None). An open question is only a real ambiguity that would change what gets built and that the issue does not settle. Do not ask about anything the issue already scopes out or states (explicit types, limits or error cases, 'no other changes'); take the simplest reading of the issue as written and list such choices as bullets under '## Assumptions' instead. If a real ambiguity remains, do not guess: ask. Output only the markdown." \
    --disallowedTools "Edit,Write,Bash"
}

# build_stage: implements spec.md on a new branch and opens its PR.
build_stage() {
  git checkout -b "factory/issue-$N" || return
  cp spec.md "$RUNNER_TEMP/spec.md"  # saved before any builder-written code runs
  agent build "You are the builder agent. Implement spec.md in this repo, with tests. Run: bash $AL/factory/sandbox.sh until it passes. Do not touch .github, factory/, or dependency files." \
    --permission-mode acceptEdits --allowedTools "Bash(bash $AL/factory/sandbox.sh)" || return
  rm -f issue.md spec.md
  git add -A && git commit -m "Assembly Line: implement #$N" && git push -u origin "factory/issue-$N" &&
    gh pr create --base "$BASE" --head "factory/issue-$N" --title "Assembly Line: #$N" --body "Closes #$N"
}
