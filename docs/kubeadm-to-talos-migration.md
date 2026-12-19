# Migrating the homelab from kubeadm to Talos Linux

The lab started as a three-node **kubeadm** cluster on Ubuntu Server (one control plane, two workers, Flux CD,
NFS and iSCSI CSI drivers on the Synology NAS). In December 2026 I rebuilt it as a three-node **Talos Linux**
cluster, installed directly on the same SSDs, and restored the workloads from backups.

This page records what changed and what I learned along the way.

## Approach

1. Assess the existing cluster: certificates, workloads, storage, ingress, public access.
2. Take backups first: etcd snapshot, every Kubernetes object, database dumps and application volumes.
3. Renew the expiring cluster certificates before touching anything else.
4. Install Talos node by node on the existing disks, bootstrap etcd, then add Cilium, MetalLB and Traefik.
5. Restore the workloads and bring public access (Cloudflare Tunnel) back.
6. Add scheduled backups and remote management (Omni) once the cluster was stable.

## What changed

| Area | Before (kubeadm) | After (Talos) |
|---|---|---|
| Operating system and access | Ubuntu with SSH | Talos, API only (`talosctl`), no SSH |
| Topology | 1 control plane, 2 workers | 3 control planes that also run workloads, 3-member etcd, shared virtual IP |
| CNI and kube-proxy | Cilium with kube-proxy | Cilium replacing kube-proxy |
| Ingress | ingress-nginx and Traefik | Traefik only, 2 replicas, MetalLB address |
| Storage | Synology NFS and iSCSI CSI | `local-path` volumes pinned to nodes, a few static NFS volumes, CloudNativePG for new databases |
| GitOps | Flux CD for applications | Applications applied with kustomize; Flux CD and Argo CD reinstalled for later use |
| Public access | Cloudflare Tunnel to ingress-nginx | Cloudflare Tunnel to Traefik (HTTP/2 transport) |
| Management | `kubectl` on the control-plane host | Raspberry Pi 5 management host, plus Sidero Omni |
| Backups | Ad hoc | Daily scheduled job on the management host |

## Lessons learned

- **Pod Security labels matter.** Components such as MetalLB and local-path need `pod-security.kubernetes.io/enforce=privileged` on their namespaces.
- **Local volumes are node-local.** Pods with data are pinned to a node, so losing a node means restoring from backup. This is a deliberate trade-off for a lab.
- **Port changes break baked-in URLs.** The ingress NodePorts changed, and any frontend that embedded the old port at build time had to be rebuilt.
- **Cilium and the API server.** An `ipBlock` rule does not match the kube-apiserver; use a `CiliumNetworkPolicy` with `toEntities: [kube-apiserver]`.
- **QUIC was blocked on this network.** `cloudflared` runs with the HTTP/2 transport instead.
- **Spread critical replicas.** CoreDNS and Traefik use anti-affinity across nodes, and CPU requests were tuned from measured usage (metrics-server) instead of guesses.
- **Keep secrets out of Git.** Talos secrets, kubeconfig files and the backup encryption key live outside the repository (and in Vault).
