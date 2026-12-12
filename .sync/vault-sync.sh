#!/usr/bin/env bash
# Headless sync for the vault: commit local changes, pull (merge), push.
# Safe to run from cron / systemd / launchd while Obsidian is open or closed.
#
# Usage: vault-sync.sh [path-to-vault]   (defaults to the vault this script lives in)
set -euo pipefail

VAULT="${1:-$(cd "$(dirname "$0")/.." && pwd)}"
cd "$VAULT"

HOST="$(hostname -s 2>/dev/null || hostname)"
STAMP="$(date '+%Y-%m-%d %H:%M:%S')"

# Another git process (e.g. the Obsidian Git plugin) is mid-operation: try next run.
if [ -e .git/index.lock ]; then
  echo "[$STAMP] git busy, skipping"
  exit 0
fi

# Never stack a new sync on top of an unresolved conflict.
if [ -f .git/MERGE_HEAD ] || [ -d .git/rebase-merge ] || [ -d .git/rebase-apply ]; then
  echo "[$STAMP] unresolved merge in $VAULT - fix it, then run again" >&2
  exit 1
fi

git add -A
if ! git diff --cached --quiet; then
  git commit -q -m "vault sync: $HOST $STAMP"
fi

if ! git pull --no-rebase --no-edit -q; then
  echo "[$STAMP] merge conflict in $VAULT - resolve the files marked <<<<<<< and commit" >&2
  exit 1
fi

git push -q
echo "[$STAMP] synced"
