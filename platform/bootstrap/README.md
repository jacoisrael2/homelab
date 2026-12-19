# Platform bootstrap

Scripts and values used to bring up the cluster layers that Talos does not ship.

| File | Purpose |
|---|---|
| `01-cilium.sh` | Installs Cilium with kube-proxy replacement (the first thing a fresh cluster needs, since no CNI is installed by default) |
| `02-platform.sh` | Installs MetalLB (address pools), local-path provisioner, Traefik and the namespace Pod Security labels |
| `traefik-values.yaml` | Traefik Helm values: two replicas spread across nodes, NodePort entry points, MetalLB LoadBalancer |

Run them in order after `talosctl bootstrap`. See [`../talos`](../talos) for the machine configuration.
