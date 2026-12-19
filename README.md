# 🏠 My Homelab Platform

Documentation and configuration of my DevOps / Cloud Native homelab: a **bare-metal Kubernetes cluster running Talos Linux**,
managed from a Raspberry Pi 5, used to learn and operate a small production-like platform (ingress, storage, databases,
backups, observability, network automation).

> **Status (Dec 2026):** the cluster was migrated from **kubeadm on Ubuntu** to **Talos Linux**. See
> [docs/kubeadm-to-talos-migration.md](docs/kubeadm-to-talos-migration.md) for what changed and why.

---

## 🎯 Objectives

- Kubernetes platform engineering on immutable infrastructure (Talos)
- Bare-metal networking: Cilium, MetalLB, Traefik, Cloudflare Tunnel
- Cloud-native databases (CloudNativePG) and backup/restore discipline
- Network automation: Nautobot as Source of Truth + Ansible / Python
- Self-hosted applications

---

## 🖥️ Hardware

| Device | Specs | Role |
|---|---|---|
| Lenovo ThinkCentre M900 (`talos-01`, 192.168.1.241) | Intel i5 · 4 CPU · 32 GB RAM · 256 GB SSD | Talos control plane + workloads (heavy apps) |
| HP EliteDesk 800 G2 Mini (`talos-02`, 192.168.1.242) | Intel i5 · 8 GB RAM · SSD | Talos control plane + workloads |
| Lenovo ThinkPad T470 (`talos-03`, 192.168.1.243) | Intel i5 · 8 GB RAM · SSD | Talos control plane + workloads |
| Raspberry Pi 5 (`pi5`, 192.168.1.230) | 16 GB RAM · 256 GB SSD (USB) · **Ubuntu Server 26.04 LTS** | **Management and automation hub** for the Talos cluster (see below) |
| Synology DS212j | 2 TB HDD | Internal DNS (`*.jaco.lab`) and NFS for a few volumes |

All three Talos nodes are control-plane members **and** run workloads (etcd with 3 members, floating VIP `192.168.1.240`).

---

## 🧠 Management & automation hub — Raspberry Pi 5

The Talos nodes have no SSH, so everything that operates the cluster runs from one always-on host outside it:
a **Raspberry Pi 5**. It is the single entry point for administration, backups and automation (including the AI coding assistant used to build this repo).

| Spec | Detail |
|---|---|
| Board | Raspberry Pi 5 Model B Rev 1.1 · 4× Cortex-A76 · **16 GB RAM** |
| Storage | **256 GB SSD** on a USB adapter (system + all cluster backups, ~48 GB used by backups) |
| OS | **Ubuntu Server 26.04 LTS** (ARM64), kernel `7.0.0-1024-raspi` · LAN `192.168.1.230` (outside the cluster) |

**What it does**

- **Cluster access:** `talosctl` (v1.14.8, API on :50000) and `kubectl`/`kubectx`/`kubens`/`k9s` against the VIP `192.168.1.240`; `omnictl` (v1.14.2) for [Sidero Omni](https://omni.siderolabs.com) and access from outside the LAN.
- **Automatic backup:** a systemd user timer runs [`platform/backup/backup.sh`](platform/backup) daily at 03:30 (etcd snapshot, database dumps, volumes, `age`-encrypted Secrets); a weekly run adds MinIO and Neo4j. Backups live only on this SSD.
- **Platform bootstrap and operations:** `helm`, `kubectl`, `talosctl` scripts in [`platform/`](platform) install and upgrade Cilium, MetalLB, Traefik and local-path.
- **Automation toolbox:** `ansible-core`, `terraform`, `uv`/Python, `docker`, `gh` and `age`. The Nautobot Source-of-Truth automations in [`apps/nautobot`](apps/nautobot) run from here.
- **Its own small k3s** (single node, Flux-managed from the `cluster-pi5` repo) for personal tools: Horas, Vault, cert-manager, linkding, CloudNativePG, cloudflared.
- **AI assistant:** [Claude Code](https://claude.com/claude-code) runs on this host, with `kubectl`/`talosctl` access, to operate and document the lab.

Secrets such as `secrets.yaml`, `talosconfig`, `kubeconfig` and the `age` key live only on this host (mode 700, outside git).

---

## ☸️ Platform

| Layer | Technology |
|---|---|
| OS | **Talos Linux v1.14.8** (immutable, no SSH, API-managed) |
| Kubernetes | v1.36 (containerd) — kubeadm is no longer used |
| CNI / kube-proxy | **Cilium 1.20.5** replacing kube-proxy (KubePrism `localhost:7445`), NetworkPolicies |
| Load balancer | **MetalLB 0.16** (L2): pool `192.168.1.110-119` (auto), `192.168.1.101-109` (manual) |
| Ingress | **Traefik** (single ingress, 2 replicas on different nodes) — LB `192.168.1.110`, NodePorts `30922` (HTTP) / `30642` (HTTPS) |
| Storage | `local-path-provisioner` (default; volumes live on the node's disk) + a few static NFS PVs |
| Databases | **CloudNativePG** (`pg-main`, 3 instances), plus per-app StatefulSets |
| Public access | **Cloudflare Tunnel** (`cloudflared`, HTTP/2) → Traefik, on `*.jaconetops.net` |
| Management | `talosctl` / `kubectl` from the [Pi 5 hub](#-management--automation-hub--raspberry-pi-5); **Sidero Omni** for access from outside the LAN |
| Metrics | metrics-server |
| Backups | Daily systemd timer on the Pi 5 (etcd snapshot, DB dumps, volumes, encrypted Secrets) |

GitOps with FluxCD was used on the old cluster and **was retired**; the platform is bootstrapped with the scripts in
[`platform/`](platform) and apps are applied with `kustomize`.

### Architecture

```mermaid
flowchart LR
    User[Browser on LAN] -->|app.jaco.lab| DNS[Synology DNS<br/>app.jaco.lab → 192.168.1.241]
    DNS --> NP[NodePort 30922<br/>talos-01]
    Internet[Internet] --> CF[Cloudflare<br/>*.jaconetops.net]
    CF -->|outbound tunnel| CFD[cloudflared ×2]

    subgraph Talos["Talos cluster — 3 control-plane nodes, VIP 192.168.1.240"]
        NP --> TR[Traefik ×2<br/>LB 192.168.1.110]
        CFD --> TR
        TR --> APPS[Apps<br/>GitLab · Forgejo · NetBox · Nautobot<br/>Infrahub · Zabbix · Akvorado · …]
        APPS --> PG[(CloudNativePG<br/>pg-main)]
        APPS --> LP[(local-path<br/>volumes)]
        CIL[Cilium<br/>kube-proxy replacement] -.- TR
        MLB[MetalLB L2] -.- TR
    end

    PI[Raspberry Pi 5<br/>Ubuntu 26.04 · talosctl/kubectl] -->|API :50000 / :6443| Talos
    PI --> BK[(Backups on Pi 5 SSD)]
    OMNI[Sidero Omni] <-->|SideroLink WireGuard| Talos
```

---

## 📦 Repository layout

| Path | Contents |
|---|---|
| [`platform/talos`](platform/talos) | Talos machine-config patches (no secrets), Image Factory schematic, per-node template |
| [`platform/bootstrap`](platform/bootstrap) | Cilium install, then local-path + MetalLB + Traefik (`02-platform.sh`, `traefik-values.yaml`) |
| [`platform/backup`](platform/backup) | Automatic cluster backup (`backup.sh` + systemd timer) |
| [`apps/`](apps) | Applications: `finlog`, `travel-log`, `agente-ntt` (source + Kubernetes manifests) and `nautobot` |
| [`apps/nautobot/`](apps/nautobot) | Nautobot study project: lab manifests, NetBox → Nautobot migration scripts, Ansible/Python automation |
| [`docs/`](docs) | Migration notes (kubeadm → Talos) |
| `.github/workflows` | CI that builds and pushes the app images to GHCR |

Other workloads running in the cluster (GitLab, Forgejo, NetBox, Infrahub, Zabbix, Akvorado, Mealie, Homarr, DC Insight…)
use upstream charts or live in their own repositories; they are not defined here.

---

## 🚀 Rebuilding the platform (summary)

1. Generate the Talos configs from `platform/talos` and install the 3 nodes (`talosctl gen config`, `apply-config`, `bootstrap`).
2. `platform/bootstrap/01-cilium.sh` — CNI and kube-proxy replacement.
3. `platform/bootstrap/02-platform.sh` — local-path, MetalLB, Traefik.
4. Install CloudNativePG, metrics-server, `cloudflared` and the apps.
5. `platform/backup` — enable the daily backup timer on the management host.

Secrets (`secrets.yaml`, `talosconfig`, `kubeconfig`, `age` key, tokens) are **never** stored in this repository.

---

## 📚 Notes

- Internal DNS is the Synology DNS Server: each app has a record pointing at `talos-01`, so apps are reached on `http://<app>.jaco.lab:30922`. The LB address `192.168.1.110` serves the same ingress on port 80.
- `local-path` volumes are pinned to the node where they were created: apps with data run on a fixed node and are covered by the backup.
- Related repositories: `cluster-pi5` (the Pi 5's own k3s + docs) and `automation-jacosirael` (network/cloud automation).
