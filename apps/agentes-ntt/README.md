# agentes-ntt

Isolated namespace for AI agents that read ticket, mail and TAC case data. Agents start read-only; any outbound
action goes through a human approval queue.

| File | Purpose |
|---|---|
| `namespace.yaml` | Namespace with Pod Security `restricted` in warn/audit mode and `prune: disabled` |
| `resourcequota.yaml`, `limitrange.yaml` | Hard ceiling and per-container defaults |
| `serviceaccount.yaml` | Dedicated ServiceAccount, API token not mounted |
| `networkpolicy.yaml` | Default deny, ingress and egress |
| `cilium-egress.yaml` | Egress to cluster DNS and `api.anthropic.com:443` only |

Any PVC created here must carry `kustomize.toolkit.fluxcd.io/prune: disabled`.
Secrets are created out of band and are never committed.
