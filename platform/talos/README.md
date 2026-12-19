# Talos machine configuration

Secret-free building blocks for the `talos-prod` cluster: three control-plane nodes that also run workloads.

| File | Purpose |
|---|---|
| `schematic.yaml` | Image Factory schematic (`intel-ucode` and `util-linux-tools` extensions) |
| `comum.yaml` | Cluster-wide patch: default CNI removed, kube-proxy disabled (Cilium replaces it), pod and service CIDRs, DNS resolvers, `local-path` user volume |
| `controlplane-patch.yaml` | Allows control-plane nodes to schedule workloads (removes the NoSchedule taint) |
| `node-template.yaml` | Per-node hostname, static IP, virtual IP and unattended install |

```sh
talosctl gen secrets -o secrets.yaml                       # keep out of Git
talosctl gen config talos-prod https://<vip>:6443 --with-secrets secrets.yaml \
  --talos-version v1.14 --kubernetes-version 1.36.<patch> \
  --config-patch @comum.yaml --config-patch-control-plane @controlplane-patch.yaml
talosctl machineconfig patch controlplane.yaml --patch @<node>.yaml -o <node>-final.yaml
talosctl validate -c <node>-final.yaml -m metal
talosctl apply-config --insecure -n <node-dhcp-ip> -f <node>-final.yaml
talosctl bootstrap -n <first-node-ip>                      # once, on a single node
talosctl kubeconfig ./kubeconfig
```

`secrets.yaml`, `talosconfig`, `kubeconfig` and the generated machine configs contain cluster CAs and keys.
They are never committed; they are stored in Vault.
