#!/usr/bin/env bash
# Add Assembly Line to a GitHub repo in one step.
#   bash install.sh owner/repo [--check "command"] [--automerge] [--forbid "glob glob"]
# Needs the gh CLI (logged in, with the workflow scope) and three files in ~/.assembly-line/:
#   claude-token  output of `claude setup-token`
#   app-id        the GitHub App's ID
#   app.pem       a private key for that App
# The GitHub App must be installed on the repo; installing it on all repositories makes that a one-time step.
set -euo pipefail
R=${1:?usage: install.sh owner/repo [--check cmd] [--automerge] [--forbid globs]}; shift
CHECK="" AUTOMERGE=false FORBID=""
while [ $# -gt 0 ]; do
  case "$1" in
    --check) CHECK=$2; shift 2 ;;
    --automerge) AUTOMERGE=true; shift ;;
    --forbid) FORBID=$2; shift 2 ;;
    *) echo "unknown option $1"; exit 2 ;;
  esac
done
CFG="$HOME/.assembly-line"
for f in claude-token app-id app.pem; do
  [ -s "$CFG/$f" ] || { echo "missing $CFG/$f (see the top of this script)"; exit 1; }
done

if [ -z "$CHECK" ]; then  # guess from the repo's root files
  files=$(gh api "repos/$R/contents" --jq '.[].name')
  if grep -qx package.json <<<"$files"; then CHECK="npm test"; else CHECK="python -m pytest -q"; fi
fi
echo "repo: $R   check: $CHECK   automerge: $AUTOMERGE"

echo "secrets..."
tr -d '\r\n' < "$CFG/claude-token" | gh secret set CLAUDE_CODE_OAUTH_TOKEN -R "$R"
tr -d '\r\n' < "$CFG/app-id" | gh secret set FACTORY_APP_ID -R "$R"
gh secret set FACTORY_APP_KEY -R "$R" < "$CFG/app.pem"

echo "labels..."
gh label create factory -R "$R" --color 1d76db --description "Run Assembly Line on this issue" --force
gh label create spec-ok -R "$R" --color 0e8a16 --description "Spec approved, continue the run" --force
gh label create needs-human -R "$R" --color d93f0b --description "Assembly Line stopped; see the reason comment" --force

echo "workflow..."
q() { printf '"%s"' "${1//\"/\\\"}"; }  # YAML double-quoted string
WF=".github/workflows/assembly-line.yml"
cat > "${TMPDIR:-/tmp}/al-wf.yml" <<YAML
name: Assembly Line
on:
  issues:
    types: [labeled]
permissions:
  contents: write
  pull-requests: write
  issues: write
  actions: read
jobs:
  run:
    if: github.event.label.name == 'factory' || github.event.label.name == 'spec-ok'
    uses: graftonatwit/assembly-line/.github/workflows/run.yml@main
    with:
      check: $(q "$CHECK")
      automerge: $AUTOMERGE
      forbidden: $(q "$FORBID")
    secrets: inherit
YAML
content=$(base64 -w0 < "${TMPDIR:-/tmp}/al-wf.yml")
sha=$(gh api "repos/$R/contents/$WF" --jq .sha 2>/dev/null || true)
if gh api -X PUT "repos/$R/contents/$WF" -f message="Add Assembly Line workflow" -f content="$content" ${sha:+-f sha="$sha"} --silent 2>/dev/null; then
  echo "committed $WF to the default branch"
else  # protected default branch: open a PR instead
  base=$(gh api "repos/$R" --jq .default_branch)
  head=$(gh api "repos/$R/git/ref/heads/$base" --jq .object.sha)
  gh api "repos/$R/git/refs" -f ref=refs/heads/assembly-line-setup -f sha="$head" --silent 2>/dev/null || true
  gh api -X PUT "repos/$R/contents/$WF" -f message="Add Assembly Line workflow" -f content="$content" -f branch=assembly-line-setup ${sha:+-f sha="$sha"} --silent
  gh pr create -R "$R" --base "$base" --head assembly-line-setup --title "Add Assembly Line" --body "Adds the Assembly Line workflow. Merge it, then label an issue \`factory\`."
fi
echo "done. Label an issue 'factory' in $R to start a run."
