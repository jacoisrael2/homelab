# 🏠 Homelab

A small **bare-metal Kubernetes cluster running Talos Linux**, built at home to learn and practice platform engineering,
cloud-native tooling and network automation on real hardware.

## ✨ Highlights

- **Immutable infrastructure:** three mini PCs run [Talos Linux](https://www.talos.dev), managed entirely through an API (no SSH).
- **Production-style networking:** Cilium, MetalLB and Traefik, with public access through a Cloudflare Tunnel.
- **Cloud-native databases:** PostgreSQL managed by CloudNativePG.
- **Source of Truth for the network:** Nautobot, automated with Ansible and Python.
- **Self-hosted apps:** a few personal and study applications running on the cluster.

## 🖥️ Hardware

| Device | Role |
|---|---|
| 3 × mini PCs (Lenovo ThinkCentre, HP EliteDesk, Lenovo ThinkPad) | Kubernetes nodes running Talos Linux |
| Raspberry Pi 5 (16 GB, 256 GB SSD, Ubuntu Server) | Management and automation hub |
| Synology NAS | Internal DNS and file storage |

## 🧩 How it fits together

```mermaid
flowchart LR
    User[You] --> Ingress
    Internet[Internet] --> CF[Cloudflare Tunnel] --> Ingress

    subgraph Cluster["Talos Linux cluster"]
        Ingress[Traefik] --> Apps[Applications] --> DB[(PostgreSQL)]
    end

    Hub[Raspberry Pi 5<br/>management hub] -->|talosctl / kubectl| Cluster
```

## 🧠 The management hub

Talos has no SSH, so the cluster is operated from a **Raspberry Pi 5**. It runs the cluster tooling
(`talosctl`, `kubectl`, `helm`), the automation (Ansible, Terraform, Python), scheduled backups,
and [Claude Code](https://claude.com/claude-code) as an assistant to operate and document the lab.

## 📦 What's in this repository

| Folder | What you'll find |
|---|---|
| [`apps/`](apps) | The applications: `finlog`, `travel-log`, `agente-ntt` and the `nautobot` study project |
| [`platform/`](platform) | How the cluster is built: Talos configuration, networking and ingress setup, backups |
| [`docs/`](docs) | Notes on moving the lab from kubeadm to Talos Linux |
