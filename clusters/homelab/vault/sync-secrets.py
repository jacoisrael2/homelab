#!/usr/bin/env python3
"""Copia os segredos do Talos e das apps para o Vault (homelab/talos/*, homelab/apps/*).
Usa o AppRole talos-writer. Nunca imprime valores; so os caminhos gravados."""
import base64, json, os, subprocess, urllib.request
from pathlib import Path

H = Path.home()
env = dict(l.strip().split("=", 1) for l in (H/".config/homelab-vault/talos-writer.env").read_text().splitlines() if "=" in l)
ADDR = env["VAULT_ADDR"]
KUBE = ["kubectl", "--kubeconfig", str(H/"talos-prod/kubeconfig")]

def call(path, body, token=None):
    r = urllib.request.Request(f"{ADDR}/v1/{path}", json.dumps(body).encode(), {"X-Vault-Token": token} if token else {})
    return json.load(urllib.request.urlopen(r, timeout=15))

TOKEN = call("auth/approle/login", {"role_id": env["VAULT_ROLE_ID"], "secret_id": env["VAULT_SECRET_ID"]})["auth"]["client_token"]

def put(path, data):
    call(f"homelab/data/{path}", {"data": data}, TOKEN)
    print("gravado:", path, f"({len(data)} campos)")

def file_(p): return Path(p).expanduser().read_text()

def ksecret(ns, name):
    out = subprocess.run(KUBE + ["-n", ns, "get", "secret", name, "-o", "json"], capture_output=True, text=True, check=True).stdout
    return {k: base64.b64decode(v).decode(errors="replace") for k, v in json.loads(out)["data"].items()}

T = "~/talos-prod/"
# --- Talos ---
put("talos/secrets", {"secrets.yaml": file_(T+"secrets.yaml")})
put("talos/talosconfig", {"talosconfig": file_(T+"talosconfig")})
put("talos/kubeconfig", {"kubeconfig": file_(T+"kubeconfig")})
put("talos/machine-configs", {n: file_(T+f"{n}.yaml") for n in ("talos-01", "talos-02", "talos-03")})
put("talos/omni", {"omniconfig": file_(T+"omniconfig-jaconetops.yaml")})
put("talos/backup-age-key", {"age-k8s.key": file_("~/backups/age-k8s.key")})
# --- Apps ---
put("apps/argocd", {"admin-password": ksecret("argocd", "argocd-initial-admin-secret")["password"]})
put("apps/nautobot", {**{f"superuser-{k}": v for k, v in ksecret("nautobot", "nautobot-superuser").items()},
                      **{f"db-{k}": v for k, v in ksecret("nautobot", "nautobot-db").items()},
                      **{f"django-{k}": v for k, v in ksecret("nautobot", "nautobot-django").items()},
                      **{f"redis-{k}": v for k, v in ksecret("nautobot", "nautobot-redis").items()}})
app = ksecret("postgres", "pg-main-app")
put("apps/pg-main", {k: v for k, v in app.items() if k in ("username", "password", "dbname", "host", "port", "uri")})
