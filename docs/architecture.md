# Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/topology-dark.svg">
  <img alt="Homelab topology: a 3-node Talos Linux cluster behind Traefik and a Cloudflare Tunnel, with a Raspberry Pi 5 for management and an ESXi lab server" src="img/topology.svg">
</picture>

[High-resolution PNG](img/topology.png). There is also an interactive version, [`img/topology.html`](img/topology.html),
which works offline if you download it (GitHub only shows its source).

## How traffic flows

- **From the internet:** the Cloudflare Tunnel runs inside the cluster (`cloudflared`, two replicas) and only makes outbound
  connections, so the router has no inbound ports open. Requests go from Cloudflare to Traefik, then to the Service and its pods.
- **From the LAN:** names in the internal `jaco.lab` zone are answered by the Synology NAS and point at MetalLB or a node.
  Traffic enters Traefik the same way.
- **Data:** the applications use PostgreSQL managed by CloudNativePG (one primary and two replicas, one per node).
- **Management:** the cluster is operated from a Raspberry Pi 5 outside it, through the Talos API (port 50000) and the
  Kubernetes API on the shared virtual IP. Sidero Omni reaches the nodes over an outbound WireGuard tunnel.
- **Labs:** an ESXi server (Intel Xeon, 128 GB RAM) on the same LAN, outside the cluster, runs the OpenStack, EVE-NG
  and containerlab VMs used for network and cloud labs.

## Line colors in the diagram

| Color | Meaning |
|---|---|
| Blue | User traffic |
| Red | Public traffic through the Cloudflare Tunnel |
| Dashed gray | Management and API |
| Green | Database connections |
| Purple, dotted | PostgreSQL replication |
