# Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/topology-dark.svg">
  <img alt="Homelab topology: a 3-node Talos Linux cluster behind Traefik and a Cloudflare Tunnel, with a Raspberry Pi 5 for management" src="img/topology.svg">
</picture>

[High-resolution PNG](img/topology.png). There is also an interactive version, [`img/topology.html`](img/topology.html),
which works offline if you download it (GitHub only shows its source). It includes all four views.

## Network automation workflow

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/network-automation-workflow-dark.svg">
  <img alt="Network automation workflow: source of truth, render, lab validation, deploy, verify" src="img/network-automation-workflow.svg">
</picture>

The project behind this diagram is in [`apps/network-automation`](../apps/network-automation). Filled blocks run in the
lab today; dashed blocks are planned.

## Lab hypervisor

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/esxi-lab-dark.svg">
  <img alt="ESXi lab server: hardware, datastores, virtual switches and lab VMs" src="img/esxi-lab.svg">
</picture>

Details of the server and its virtual networks: [`platform/esxi`](../platform/esxi).

## How traffic flows

- **From the internet:** the Cloudflare Tunnel runs inside the cluster (`cloudflared`, two replicas) and only makes outbound
  connections, so the router has no inbound ports open. Requests go from Cloudflare to Traefik, then to the Service and its pods.
- **From the LAN:** names in the internal `jaco.lab` zone are answered by the Synology NAS and point at MetalLB or a node.
  Traffic enters Traefik the same way.
- **Data:** the applications use PostgreSQL managed by CloudNativePG (one primary and two replicas, one per node).
- **Management:** the cluster is operated from a Raspberry Pi 5 outside it, through the Talos API (port 50000) and the
  Kubernetes API on the shared virtual IP. Sidero Omni reaches the nodes over an outbound WireGuard tunnel.

## Line colors in the diagram

| Color | Meaning |
|---|---|
| Blue | User traffic |
| Red | Public traffic through the Cloudflare Tunnel |
| Dashed gray | Management and API |
| Green | Database connections |
| Purple, dotted | PostgreSQL replication |
