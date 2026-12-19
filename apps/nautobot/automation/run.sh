#!/usr/bin/env bash
# Usage: ./run.sh [inventory|report|validation|version|python]
# Opens a temporary port-forward to Nautobot and reads the API token from the cluster Secret (nothing is written to disk).
set -euo pipefail; cd "$(dirname "$0")"
export NAUTOBOT_TOKEN=$(kubectl --context talos-prod -n nautobot get secret nautobot-superuser -o jsonpath='{.data.api-token}' | base64 -d)
export NAUTOBOT_URL=http://127.0.0.1:8080 ANSIBLE_LOCAL_TEMP=/tmp ANSIBLE_CONFIG=$PWD/ansible.cfg PATH=$PWD/.venv/bin:$PATH
kubectl --context talos-prod -n nautobot port-forward svc/nautobot-default 8080:80 >/dev/null 2>&1 & PF=$!; trap 'kill $PF 2>/dev/null' EXIT
for i in $(seq 1 20); do curl -s -o /dev/null http://127.0.0.1:8080/health/ && break; sleep 1; done
case "${1:-inventory}" in
  inventory)  ansible-inventory --graph ;;
  report)     ansible-playbook playbooks/report.yml --tags summary ;;
  validation) ansible-playbook playbooks/report.yml --tags validation ;;
  version)    ansible-playbook playbooks/report.yml --tags version ;;
  python)     python report_pynautobot.py ;;
esac
