# Homelab

A three-node Kubernetes cluster on Talos Linux that I run at home on old mini PCs. I use it to practice the
things I work with professionally (data center networking, automation, Kubernetes) on real hardware, and to
host a few of my own applications.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/topology-compact-dark.svg">
  <img alt="Homelab topology overview: Cloudflare Tunnel, Traefik, apps and PostgreSQL on a 3-node Talos Linux cluster" src="docs/img/topology-compact.svg">
</picture>

Full diagram and traffic flows: [docs/architecture.md](docs/architecture.md).

## What is running

- **Cluster:** Talos Linux on three nodes. All three are control-plane nodes that also run workloads, with a shared
  virtual IP for the API. There is no SSH; everything goes through `talosctl`.
- **Networking:** Cilium as the CNI (it replaces kube-proxy), MetalLB for load-balancer addresses and Traefik as the only ingress.
  Public access goes through a Cloudflare Tunnel, so no ports are open on the router.
- **Data:** PostgreSQL managed by CloudNativePG, with one primary and two replicas on separate nodes.
- **Delivery:** Flux CD syncs this repository to the cluster (the portfolio site is deployed that way). Argo CD is installed too.
  GitHub Actions builds the application images.
- **Secrets and backups:** secrets live in HashiCorp Vault and are never committed. A systemd timer takes etcd snapshots and
  encrypted exports of the Kubernetes objects every night.
- **Network automation:** a project in [`apps/network-automation`](apps/network-automation): Nautobot as a source of truth, a script-based NetBox to Nautobot migration I used to rehearse a
  real migration, and Ansible and Python that read from it.

## Hardware

| Device | Specs | Role |
|---|---|---|
| Lenovo ThinkCentre M900 | Intel i5, 32 GB RAM, SSD | Talos node |
| HP EliteDesk 800 | Intel i5, 8 GB RAM, SSD | Talos node |
| Lenovo ThinkPad T470 | Intel i5, 8 GB RAM, SSD | Talos node |
| Raspberry Pi 5 | 16 GB RAM, 256 GB SSD, Ubuntu Server | Management host: `talosctl`, `kubectl`, Ansible, Terraform, Vault, backups |
| Dedicated ESXi server | Xeon E5-2695 v4 (18 cores / 36 threads), 128 GB RAM, 1 TB NVMe + 700 GB iSCSI | Lab hypervisor: OpenStack, EVE-NG, containerlab, ACI simulator ([details](platform/esxi)) |
| Synology NAS | 2 TB | Internal DNS, file storage and iSCSI for the ESXi server |

Because Talos has no shell, the Raspberry Pi is where I run all cluster tooling from.

## Repository

| Folder | Contents |
|---|---|
| [`apps/`](apps) | Applications: `finlog`, `travel-log`, `wake-on-lan`, the portfolio site and the [network automation](apps/network-automation) project |
| [`clusters/`](clusters) | What is installed on the cluster itself: Flux CD, Argo CD and the Vault helper scripts |
| [`platform/`](platform) | How the cluster is built: Talos configuration, bootstrap scripts, backups, the ESXi lab server |
| [`docs/`](docs) | Architecture and the notes from moving the lab from kubeadm to Talos |
