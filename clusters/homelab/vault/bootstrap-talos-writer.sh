#!/usr/bin/env bash
# Cria no Vault (k3s do Pi5) a policy + AppRole que grava os segredos do Talos e das apps.
# Idempotente. Precisa de um token root/sudo (usado so em memoria, nunca gravado).
#   VAULT_TOKEN=<root> ./bootstrap-talos-writer.sh
# Saida: ~/.config/homelab-vault/talos-writer.env (chmod 600)
set -euo pipefail
: "${VAULT_TOKEN:?defina VAULT_TOKEN (root/sudo)}"
kexec() { kubectl --context "${K3S_CTX:-k3s-homelab}" -n vault exec -i vault-0 -- env VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN="$VAULT_TOKEN" "$@"; }

kexec sh -s <<'IN'
set -eu
vault secrets list -format=json | grep -q '"homelab/"' || vault secrets enable -path=homelab -version=2 kv
vault auth list -format=json | grep -q '"approle/"' || vault auth enable approle
vault policy write talos-writer - <<'POL'
path "homelab/data/talos/*"       { capabilities = ["create","update","read"] }
path "homelab/data/apps/*"        { capabilities = ["create","update","read"] }
path "homelab/metadata/talos/*"   { capabilities = ["read","list"] }
path "homelab/metadata/apps/*"    { capabilities = ["read","list"] }
POL
vault write auth/approle/role/talos-writer token_policies=talos-writer \
  token_ttl=1h token_max_ttl=4h secret_id_ttl=0 secret_id_num_uses=0 >/dev/null
IN
RID=$(kexec vault read -field=role_id auth/approle/role/talos-writer/role-id)
SID=$(kexec vault write -f -field=secret_id auth/approle/role/talos-writer/secret-id)
umask 077; mkdir -p ~/.config/homelab-vault
printf 'VAULT_ADDR=http://10.43.164.161:8200\nVAULT_ROLE_ID=%s\nVAULT_SECRET_ID=%s\n' "$RID" "$SID" > ~/.config/homelab-vault/talos-writer.env
echo "OK: talos-writer.env criado (valores nao exibidos)"
