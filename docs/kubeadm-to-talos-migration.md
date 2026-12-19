# Migration notes: kubeadm (Ubuntu) → Talos Linux

The homelab started as a 3-node **kubeadm** cluster on Ubuntu Server (1 control plane + 2 workers, FluxCD, NFS/iSCSI CSI on the Synology).
In December 2026 it was rebuilt as a **3-node Talos Linux** cluster directly on the same SSDs (no Ubuntu left on the nodes),
with the workloads restored from backups. This page records what changed and what was learned.

## What changed

| Area | Before (kubeadm) | Now (Talos) |
|---|---|---|
| OS / access | Ubuntu, SSH | Talos v1.14.8, **no SSH**, API only (`talosctl`, port 50000) |
| Topology | 1 control plane + 2 workers | 3 control planes that also run workloads, etcd with 3 members, VIP `192.168.1.240` |
| CNI / kube-proxy | Cilium + kube-proxy | Cilium 1.20.5 **replacing** kube-proxy (KubePrism on `localhost:7445`) |
| Ingress | ingress-nginx (+ Traefik for some apps) | **Traefik only** (2 replicas, MetalLB `192.168.1.110`, NodePorts 30922/30642) |
| Storage | Synology NFS + iSCSI CSI | `local-path` (volumes pinned to the node), a few static NFS PVs; CloudNativePG for new PostgreSQL |
| GitOps | FluxCD in this repo | Retired. Platform = scripts in `platform/`; apps applied with kustomize |
| Public access | Cloudflare Tunnel → ingress-nginx | Cloudflare Tunnel (`http2` transport) → Traefik (a `ingress-nginx` ExternalName Service keeps the old tunnel routes working) |
| Management | kubectl on the master | Raspberry Pi 5 (talosctl/kubectl/backups) + Sidero Omni for remote access |
| Backups | ad hoc | Daily systemd timer on the Pi 5 (see `platform/backup`) |

## Lessons

- **Namespaces need `pod-security.kubernetes.io/enforce=privileged`** for MetalLB, local-path, GitLab/Forgejo runners and similar.
- **Local volumes are node-local**: pods with data are pinned to a node; a node loss means restoring from backup.
- **NodePorts changed** (Traefik web/websecure `30350/31104` → `30922/30642`). Anything with the old port baked in must be rebuilt.
- **Cilium + `ipBlock` does not match the kube-apiserver**: use a `CiliumNetworkPolicy` with `toEntities: [kube-apiserver]`.
- **QUIC/UDP to Cloudflare was blocked** on this network: `cloudflared` runs with `TUNNEL_TRANSPORT_PROTOCOL=http2`.
- **Spread critical replicas** (CoreDNS, Traefik) across nodes with anti-affinity; reserve CPU requests by measuring with metrics-server, not by guessing.
- **Keep secrets out of git**: `secrets.yaml`, `talosconfig`, `kubeconfig` and the `age` key live outside the repo.
