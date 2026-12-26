#!/usr/bin/env bash
# Run the repo's check command where code the builder wrote cannot reach tokens. Linux runners only.
# Needs env: CHECK (script with the check command). Run from the repo root.
# Inside: no inherited env vars, no network, no sudo or docker, /home /run /tmp hidden,
# everything read-only except the repo, and .git read-only so no hook or config can be planted.
set -euo pipefail
repo=$(pwd -P)
exec sudo bwrap \
  --ro-bind / / --dev /dev --proc /proc --perms 1777 --tmpfs /dev/shm \
  --tmpfs /home --tmpfs /root --tmpfs /run --perms 1777 --tmpfs /tmp \
  --bind "$repo" "$repo" --ro-bind "$repo/.git" "$repo/.git" \
  --ro-bind "$CHECK" /tmp/al-check.sh \
  --unshare-pid --unshare-net --unshare-ipc --die-with-parent --new-session \
  --cap-add CAP_SETUID --cap-add CAP_SETGID \
  --chdir "$repo" -- \
  setpriv --reuid="$(id -u)" --regid="$(id -g)" --clear-groups --no-new-privs \
  env -i PATH="$PATH" LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" HOME=/tmp LANG=C.UTF-8 CI=true \
  bash /tmp/al-check.sh
