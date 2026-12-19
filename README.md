# 🏠 Homelab

A **bare-metal Kubernetes cluster running Talos Linux**, built at home to learn and practice platform engineering,
cloud-native tooling and network automation on real hardware, in a production-like setup.

## 🎯 Objectives

- Kubernetes platform engineering on immutable infrastructure
- Cloud-native databases and stateful workloads
- Network automation with a Source of Truth (Nautobot, Ansible, Python)
- Observability, backups and day-2 operations
- Self-hosted applications

## 🖥️ Hardware

| Device | Specs | Role |
|---|---|---|
| Lenovo ThinkCentre | Intel i5 · 32 GB RAM · SSD | Talos node (control plane + workloads) |
| HP EliteDesk 800 | Intel i5 · 8 GB RAM · SSD | Talos node (control plane + workloads) |
| Lenovo ThinkPad T470 | Intel i5 · 8 GB RAM · SSD | Talos node (control plane + workloads) |
| Raspberry Pi 5 | 16 GB RAM · 256 GB SSD · Ubuntu Server | Management and automation hub |
| Synology NAS | 2 TB | Internal DNS and file storage |

## ☸️ Platform stack

| Layer | Technology |
|---|---|
| Operating system | [Talos Linux](https://www.talos.dev) (immutable, API-driven, no SSH) |
| Kubernetes | 3 schedulable control-plane nodes with a virtual IP |
| Networking (CNI) | Cilium (also replaces kube-proxy) |
| Load balancer | MetalLB |
| Ingress | Traefik |
| Public access | Cloudflare Tunnel |
| Storage | local-path provisioner |
| Databases | PostgreSQL via CloudNativePG |
| Fleet management | Sidero Omni |
| Network Source of Truth | Nautobot |

## 🧩 Topology

```mermaid
flowchart TB
    User[User / Browser]
    Internet[Internet] --> CF[Cloudflare Tunnel]

    subgraph LAN["Home network"]
        DNS[Synology NAS<br/>internal DNS + storage]
        Hub["Raspberry Pi 5<br/>management hub<br/>talosctl · kubectl · helm<br/>Ansible · Terraform · Python<br/>backups · Claude Code"]

        subgraph Cluster["Talos Linux Kubernetes cluster"]
            direction TB
            LB[MetalLB<br/>load balancer]
            Ingress[Traefik ingress]

            subgraph Nodes["3 nodes · control plane + workloads"]
                N1[talos-01<br/>ThinkCentre 32 GB]
                N2[talos-02<br/>EliteDesk 8 GB]
                N3[talos-03<br/>ThinkPad 8 GB]
            end

            subgraph Workloads["Workloads"]
                Apps[Applications<br/>finlog · travel-log · agente-ntt]
                Naut[Nautobot<br/>Source of Truth]
                PG[(PostgreSQL<br/>CloudNativePG · 3 instances)]
            end

            CNI[Cilium CNI]
        end
    end

    User --> DNS --> LB
    CF --> Ingress
    LB --> Ingress
    Ingress --> Apps
    Ingress --> Naut
    Apps --> PG
    Naut --> PG
    Workloads -.runs on.-> Nodes
    CNI -.networking.-> Nodes
    Hub -->|talosctl / kubectl| Cluster
    Hub -.->|Ansible / Python| Naut
```

## 🧠 The management hub

Talos has no SSH, so the cluster is operated from a **Raspberry Pi 5**. It runs the cluster tooling
(`talosctl`, `kubectl`, `helm`), the automation (Ansible, Terraform, Python), scheduled backups,
and [Claude Code](https://claude.com/claude-code) as an assistant to operate and document the lab.

## 📦 Repository layout

```text
homelab/
├── apps/                 # every application lives here
│   ├── finlog/           # personal finance app
│   ├── travel-log/       # travel journal app
│   ├── agente-ntt/       # study agent
│   └── nautobot/         # Nautobot study project (k8s, migration, automation)
├── platform/             # how the cluster is built and operated
│   ├── talos/            # Talos machine configuration
│   ├── bootstrap/        # Cilium, MetalLB, Traefik, platform setup
│   └── backup/           # scheduled cluster backups
├── docs/                 # notes on moving from kubeadm to Talos Linux
└── .github/workflows/    # CI that builds the app images
```

| Folder | What you'll find |
|---|---|
| [`apps/`](apps) | The applications and the Nautobot study project |
| [`platform/`](platform) | Talos configuration, networking and ingress setup, backups |
| [`docs/`](docs) | The migration from kubeadm to Talos Linux |
