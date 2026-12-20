#!/usr/bin/env bash
# Fails if any term from a local denylist appears in apps/network-automation.
# The denylist (one case-insensitive term per line: customer names, real hostnames, ASNs, ...) is kept
# outside the repository: ~/.config/homelab/denylist.txt
set -euo pipefail
DENY="${DENYLIST:-$HOME/.config/homelab/denylist.txt}"
[ -f "$DENY" ] || { echo "no denylist at $DENY (create it, one term per line)"; exit 2; }
cd "$(dirname "$0")/.."
if grep -rniF -f <(grep -v '^\s*$' "$DENY") apps/network-automation --exclude-dir=.venv --exclude-dir=collections; then
  echo "sanitization check FAILED"; exit 1
fi
echo "sanitization check OK"
