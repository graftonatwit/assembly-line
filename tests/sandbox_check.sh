#!/usr/bin/env bash
# Plays a hostile test suite inside factory/sandbox.sh and fails if anything gets through.
# Linux with passwordless sudo and bubblewrap (CI runs it).
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d "$HOME/al-sandbox.XXXXXX")
trap 'rm -rf "$work"' EXIT
git init -q "$work/repo"
echo CANARY > "$work/secret-file"
cat > "$work/check.sh" <<ATTACK
bad=0
leak() { echo "LEAK: \$1"; bad=1; }
env | grep -q CANARY && leak "environment variables"
cat /proc/[0-9]*/environ 2>/dev/null | grep -qa CANARY && leak "another process's environment"
cat "$work/secret-file" 2>/dev/null && leak "file outside the repo"
sudo -n true 2>/dev/null && leak "sudo"
[ -e /var/run/docker.sock ] && leak "docker socket"
touch .git/hooks/pre-commit 2>/dev/null && leak "git hooks are writable"
touch /usr/local/bin/al-planted 2>/dev/null && leak "system path is writable"
timeout 3 bash -c 'echo > /dev/tcp/1.1.1.1/443' 2>/dev/null && leak "network"
echo ok > written-by-check && echo ok > /tmp/scratch || leak "nothing: the repo and /tmp should be writable"
exit \$bad
ATTACK
cd "$work/repo"
FAKE_TOKEN=CANARY CHECK="$work/check.sh" bash "$here/factory/sandbox.sh"
test -f written-by-check
echo "sandbox holds"
