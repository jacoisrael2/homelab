# Homelab

A bare-metal Kubernetes platform on **Talos Linux**, built and operated at home to practice the same
engineering patterns used in production environments: immutable infrastructure, GitOps tooling,
cloud-native databases, secrets management, backups and network automation.

Everything here is something I run and maintain, not a tutorial copy. The repository holds the
configuration, the applications and the notes behind it.

## What this demonstrates

| Area | In practice |
|---|---|
| Immutable infrastructure | Talos Linux on three nodes: no SSH, no package manager, configuration through an API |
| High availability | Three control-plane nodes with a shared virtual IP and a 3-member etcd; critical services spread across nodes |
| Networking | Cilium (eBPF, replaces kube-proxy), MetalLB for LoadBalancer IPs, Traefik ingress, Cloudflare Tunnel for public access |
| Data | PostgreSQL managed by CloudNativePG: three instances, one per node, with anti-affinity |
| GitOps tooling | Flux CD bootstrapped from this repository; Argo CD installed with Helm |
| Secrets | HashiCorp Vault as the store for platform and application secrets; nothing sensitive is committed |
| Backups and recovery | Scheduled etcd snapshots and encrypted Kubernetes object exports, with retention and free-space guards |
| CI/CD | GitHub Actions builds container images and publishes them to GHCR |
| Network automation | Nautobot as Source of Truth, a NetBox to Nautobot migration pipeline, Ansible and Python automation |
| Fleet management | Sidero Omni attached to the cluster for remote access and lifecycle operations |

## Hardware

| Device | Specs | Role |
|---|---|---|
| Lenovo ThinkCentre | Intel i5, 32 GB RAM, SSD | Talos node (control plane and workloads) |
| HP EliteDesk 800 | Intel i5, 8 GB RAM, SSD | Talos node (control plane and workloads) |
| Lenovo ThinkPad T470 | Intel i5, 8 GB RAM, SSD | Talos node (control plane and workloads) |
| Raspberry Pi 5 | 16 GB RAM, 256 GB SSD, Ubuntu Server | Management host: cluster tooling, automation, backups, Vault |
| Synology NAS | 2 TB | Internal DNS and file storage |

## Topology

```mermaid
flowchart TB
    User[User]
    Internet[Internet] --> CF[Cloudflare Tunnel]

    subgraph LAN["Home network"]
        DNS[Synology NAS<br/>internal DNS]
        Hub["Raspberry Pi 5<br/>talosctl, kubectl, helm<br/>Ansible, Terraform, Python<br/>Vault, backups"]

        subgraph Cluster["Talos Linux Kubernetes cluster"]
            direction TB
            LB[MetalLB]
            Ingress[Traefik ingress]

            subgraph Nodes["3 nodes, control plane and workloads"]
                N1[talos-01]
                N2[talos-02]
                N3[talos-03]
            end

            subgraph Workloads["Workloads"]
                Apps[Applications]
                Naut[Nautobot]
                PG[(PostgreSQL<br/>CloudNativePG)]
            end

            CNI[Cilium]
            GitOps[Flux CD and Argo CD]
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
    Hub -->|talosctl, kubectl| Cluster
    Hub -.->|Ansible, Python| Naut
```

## Repository layout

```text
homelab/
├── apps/                 # applications
│   ├── finlog/           # personal finance app (FastAPI, React)
│   ├── travel-log/       # trip and budget tracker (FastAPI, Next.js)
│   ├── agente-ntt/       # collector/server agent with a restricted network policy
│   └── nautobot/         # Nautobot as Source of Truth, NetBox migration, automation
├── clusters/             # infrastructure installed on the cluster (Flux CD, Argo CD, Vault tooling)
├── platform/             # how the cluster is built: Talos config, bootstrap, backups
├── docs/                 # design notes and lessons learned
└── .github/workflows/    # CI pipelines that build the application images
```

| Folder | Contents |
|---|---|
| [`apps/`](apps) | Applications and the Nautobot project |
| [`clusters/`](clusters) | Cluster-level components and how they were installed |
| [`platform/`](platform) | Talos machine configuration, networking and ingress bootstrap, backups |
| [`docs/`](docs) | The migration from kubeadm to Talos Linux, with lessons learned |

## Management host

Talos has no SSH, so the cluster is operated from a Raspberry Pi 5 that runs `talosctl`, `kubectl` and `helm`,
the automation tooling (Ansible, Terraform, Python), the scheduled backups and the Vault instance.
