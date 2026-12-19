# Talos machine configuration

Secret-free pieces used to build the `talos-prod` cluster (3 control-plane nodes that also run workloads).

| File | Purpose |
|---|---|
| `schematic.yaml` | Image Factory schematic (extensions `intel-ucode`, `util-linux-tools`) |
| `comum.yaml` | Cluster-wide patch: Flannel removed, kube-proxy disabled (Cilium replaces it), pod/service CIDRs, resolvers (Synology DNS + gateway), `local-path` user volume |
| `controlplane-patch.yaml` | Lets control-plane nodes schedule workloads (removes the NoSchedule taint) |
| `node-template.yaml` | Per-node hostname, static IP, VIP and unattended install |

```sh
talosctl gen secrets -o secrets.yaml                       # keep OUT of git (chmod 700 the folder)
talosctl gen config talos-prod https://192.168.1.240:6443 --with-secrets secrets.yaml \
  --talos-version v1.14 --kubernetes-version 1.36.<patch> \
  --config-patch @comum.yaml --config-patch-control-plane @controlplane-patch.yaml
talosctl machineconfig patch controlplane.yaml --patch @talos-01.yaml -o node-01.yaml
talosctl validate -c node-01.yaml -m metal
talosctl apply-config --insecure -n <node-dhcp-ip> -f node-01.yaml
talosctl bootstrap -n 192.168.1.241                        # once, on one node only
talosctl kubeconfig ./kubeconfig
```

`secrets.yaml`, `talosconfig`, `kubeconfig` and the generated `controlplane.yaml`/`node-*.yaml` contain cluster CAs and keys:
**never commit them.**
