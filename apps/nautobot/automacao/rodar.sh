#!/usr/bin/env bash
# Uso: ./rodar.sh [inventario|relatorio|validacao|versao|python]   (token lido do Secret do cluster; nada e gravado)
set -euo pipefail; cd "$(dirname "$0")"
export NAUTOBOT_TOKEN=$(kubectl --context talos-prod -n nautobot get secret nautobot-superuser -o jsonpath='{.data.api-token}' | base64 -d)
export NAUTOBOT_URL=http://127.0.0.1:8080 ANSIBLE_LOCAL_TEMP=/tmp ANSIBLE_CONFIG=$PWD/ansible.cfg PATH=$PWD/.venv/bin:$PATH
kubectl --context talos-prod -n nautobot port-forward svc/nautobot-default 8080:80 >/dev/null 2>&1 & PF=$!; trap 'kill $PF 2>/dev/null' EXIT
for i in $(seq 1 20); do curl -s -o /dev/null http://127.0.0.1:8080/health/ && break; sleep 1; done
case "${1:-inventario}" in
  inventario) ansible-inventory --graph ;;
  relatorio)  ansible-playbook playbooks/relatorio.yml --tags resumo ;;
  validacao)  ansible-playbook playbooks/relatorio.yml --tags validacao ;;
  versao)     ansible-playbook playbooks/relatorio.yml --tags versao ;;
  python)     python relatorio_pynautobot.py ;;
esac
