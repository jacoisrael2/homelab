# 🏠 My Homelab Platform

This repository documents my DevOps and Cloud Native homelab, where I build and operate a small Kubernetes platform to experiment with modern DevOps tools, platform engineering practices, and self-hosted services.

The goal is to simulate a Production-like environment where I can learn, test ideas, and work with technologies commonly used in real DevOps and Cloud platforms.

---

# 🎯 Objectives

This homelab helps me practice and explore:

- Kubernetes platform engineering
- GitOps workflows
- Cloud-native databases
- DevOps automation
- Observability and monitoring
- Self-hosted applications
- Infrastructure architecture

---

# 🖥️ Homelab Hardware

| Device | Specs | Role |
|------|------|------|
| Lenovo ThinkCentre | Intel i5 / 32GB RAM / 256GB SSD | Kubernetes Control Plane |
| HP EliteDesk 800 | Intel i5 / 16GB RAM / 256GB SSD | Kubernetes Worker |
| ThinkPad T470 (Pop!_OS) | Intel i5 / 8GB RAM | Management workstation + Worker |
| Synology DS212J | 2TB HDD | Persistent Storage |

The Synology NAS provides **persistent storage for Kubernetes using NFS and iSCSI CSI drivers**.

---

# ☸️ Kubernetes Platform

The core of this homelab is a **Kubernetes cluster bootstrapped with kubeadm**.

Main components used in the cluster:

| Component | Technology |
|---|---|
| Cluster bootstrap | kubeadm |
| Container runtime | containerd |
| Networking | Cilium |
| GitOps | FluxCD |
| Storage | NFS + iSCSI CSI |
| Ingress | Kubernetes Ingress |
| DNS automation | ExternalDNS |

This setup allows the cluster to run **stateful and cloud-native workloads**.

---

# Platform Architecture

```mermaid
graph TD

User[User / Browser]

Router[Home Router]

subgraph KubernetesCluster["Kubernetes Cluster"]

ControlPlane[Lenovo ThinkCentre\nControl Plane]

Worker1[HP EliteDesk\nWorker Node]

Worker2[ThinkPad T470\nPopOS Worker + Management]

end

NAS[Synology NAS\nNFS + iSCSI Storage]

GitOps[FluxCD]

Monitoring[Prometheus + Grafana]

Apps[Self Hosted Applications]

User --> Router
Router --> KubernetesCluster

KubernetesCluster --> NAS

KubernetesCluster --> GitOps
KubernetesCluster --> Monitoring
KubernetesCluster --> Apps
