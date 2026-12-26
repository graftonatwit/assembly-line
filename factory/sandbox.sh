#!/usr/bin/env bash
# Run the repo's check command where code the builder wrote cannot reach tokens. Linux runners only.
# Needs env: CHECK (script with the check command). Run from the repo root.
# Inside: no inherited env vars, no network, no sudo or docker, /home /run /tmp hidden,
# everything read-only except the repo, and .git read-only so no hook or config can be planted.
set -euo pipefail
repo=$(pwd -P)
# The switch away from sudo's root (and the runner's docker group) happens before bwrap: Ubuntu's
# AppArmor profile takes all capabilities from whatever bwrap starts, so it cannot be done inside.
exec sudo setpriv --reuid="$(id -u)" --regid="$(id -g)" --clear-groups \
  env -i /usr/bin/bwrap \
  --ro-bind / / --dev /dev --proc /proc --perms 1777 --tmpfs /dev/shm \
  --tmpfs /home --tmpfs /root --tmpfs /run --perms 1777 --tmpfs /tmp \
  --bind "$repo" "$repo" --ro-bind "$repo/.git" "$repo/.git" \
  --ro-bind "$CHECK" /tmp/al-check.sh \
  --unshare-pid --unshare-net --unshare-ipc --die-with-parent --new-session \
  --chdir "$repo" -- \
  env -i PATH="$PATH" LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" HOME=/tmp LANG=C.UTF-8 CI=true PYTHONDONTWRITEBYTECODE=1 \
  bash /tmp/al-check.sh
