#!/usr/bin/env bash
# Creates the Secrets used by Hermes. Values are typed at the prompt (hidden) and never appear in
# arguments, shell history or Git. Run with the talos-prod context active.
#
# Terminals with bracketed paste wrap pasted text in ESC[200~ ... ESC[201~. Those markers (with or without the
# ESC byte), any control character and any whitespace are stripped, then the format is validated.
# Only the length of each value is ever printed.
set -euo pipefail
export LC_ALL=C
NS=agentes-ntt

clean() {  # clean <value>: strips paste markers, control characters and whitespace
  printf '%s' "$1" | sed -e $'s/\x1b\\{0,1\\}\\[20[01]~//g' | tr -d '[:cntrl:][:space:]'
}

ask() {  # ask <variable> <prompt> <regex> <format hint>
  local raw v; read -r -s -p "$2: " raw; echo
  v=$(clean "$raw")
  [ -n "$v" ] || { echo "empty value, aborting" >&2; exit 1; }
  if ! [[ "$v" =~ $3 ]]; then
    echo "invalid format (expected $4), aborting. Nothing was created." >&2
    exit 1
  fi
  echo "  ok: ${#v} characters (typed/pasted: ${#raw})"
  printf -v "$1" '%s' "$v"
}

ask ANTHROPIC_API_KEY "Anthropic API key (dedicated key with a spend limit)" \
  '^sk-ant-[A-Za-z0-9_-]{20,}$' "starts with sk-ant-"
ask TELEGRAM_BOT_TOKEN "Telegram bot token" \
  '^[0-9]{6,}:[A-Za-z0-9_-]{30,}$' "<digits>:<30+ chars>"
ask TELEGRAM_ALLOWED_USERS "Your numeric Telegram user id (comma-separated for several)" \
  '^[0-9]+(,[0-9]+)*$' "digits, comma-separated"

echo "Target: context=$(kubectl config current-context) namespace=$NS"
read -r -p "Create/update secrets hermes-anthropic and hermes-telegram? [y/N] " ok
[ "$ok" = "y" ] || exit 1

kubectl -n "$NS" create secret generic hermes-anthropic \
  --from-file=ANTHROPIC_API_KEY=<(printf %s "$ANTHROPIC_API_KEY") \
  --dry-run=client -o yaml | kubectl apply -f -
kubectl -n "$NS" create secret generic hermes-telegram \
  --from-file=TELEGRAM_BOT_TOKEN=<(printf %s "$TELEGRAM_BOT_TOKEN") \
  --from-file=TELEGRAM_ALLOWED_USERS=<(printf %s "$TELEGRAM_ALLOWED_USERS") \
  --dry-run=client -o yaml | kubectl apply -f -
echo done
