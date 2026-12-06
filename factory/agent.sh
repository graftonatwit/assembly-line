# Source me. agent <stage> <claude -p args...>: run claude, log its cost, print its text result.
agent() {
  local stage=$1 rc; shift
  claude -p "$@" --output-format json > "$RUNNER_TEMP/agent.json"; rc=$?
  python -m factory.cost record "$stage" "$RUNNER_TEMP/agent.json"
  return $rc
}
