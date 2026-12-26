# Source me. agent <stage> <claude -p args...>: run claude, log its cost, print its text result.
agent() {
  local stage=$1 rc; shift
  # No GitHub token for agents. Settings, hooks and MCP servers committed to the repo are not loaded;
  # CLAUDE.md is taken from the default branch, so a run cannot rewrite its own instructions.
  env -u GH_TOKEN -u GITHUB_TOKEN claude -p "$@" --setting-sources user --strict-mcp-config \
    --append-system-prompt "$(git show "origin/$BASE:CLAUDE.md" 2>/dev/null)" \
    --output-format json > "$RUNNER_TEMP/agent.json"; rc=$?
  "$PY" -m factory.cost record "$stage" "$RUNNER_TEMP/agent.json"
  return $rc
}
