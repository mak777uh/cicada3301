#!/usr/bin/env bash
# Push, then read what other people wrote to us.  Nothing on GitHub is read twice: gh_inbox.py keeps a cursor under
# ~/.cache, and prints only comments addressed to us or posted in threads we opened.
#
#   bash analysis/push_and_read.sh                 push HEAD to master and the audit branch, then read the inbox
#   bash analysis/push_and_read.sh --no-push       read the inbox only
#   bash analysis/push_and_read.sh --peek          push, read without advancing the cursor
set -u
cd "$(dirname "$0")/.." || exit 1
GIT="${GIT:-}"
if [ -z "$GIT" ]; then
  # under WSL the Windows binary is the one with credentials; inside Git Bash it is this path already
  if [ -x "/mnt/c/Program Files/Git/cmd/git.exe" ]; then
    GIT="/mnt/c/Program Files/Git/cmd/git.exe"
  else
    GIT="git"
  fi
fi
PY="${PY:-python3}"
PUSH=1
ARGS=()
for a in "$@"; do
  case "$a" in
    --no-push) PUSH=0 ;;
    *) ARGS+=("$a") ;;
  esac
done
if [ "$PUSH" = 1 ]; then
  for i in 1 2 3; do
    if "$GIT" push origin HEAD:master HEAD:vibe/lp-audit-2026-12 2>&1 | tail -3; then break; fi
    sleep 8
  done
fi
echo "--- github inbox ---"
"$PY" analysis/gh_inbox.py "${ARGS[@]+"${ARGS[@]}"}"
