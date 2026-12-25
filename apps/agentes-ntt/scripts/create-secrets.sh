#!/usr/bin/env bash
# Creates the Secrets used by Hermes. Values are typed at the prompt (hidden) and never appear in
# arguments, shell history or Git. Run with the talos-prod context active.
set -euo pipefail
NS=agentes-ntt

ask() {  # ask <variable> <prompt>
  local v; read -r -s -p "$2: " v; echo
  [ -n "$v" ] || { echo "empty value, aborting" >&2; exit 1; }
  printf -v "$1" '%s' "$v"
}

ask ANTHROPIC_API_KEY "Anthropic API key (dedicated key with a spend limit)"
ask TELEGRAM_BOT_TOKEN "Telegram bot token"
ask TELEGRAM_ALLOWED_USERS "Your numeric Telegram user id (comma-separated for several)"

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
