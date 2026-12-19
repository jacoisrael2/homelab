# agente-ntt

A small collector and server pair deployed on the cluster as a hardened workload. The server receives data from
collectors on the LAN, stores it in SQLite, serves a web panel and can run optional AI-assisted analysis.
This folder holds the Kubernetes manifests; it is mostly an exercise in running a workload with a tight security posture.

## What it shows

- **Least privilege:** non-root user, read-only root filesystem, all capabilities dropped, `RuntimeDefault` seccomp profile, no service account token mounted.
- **Network isolation:** a `NetworkPolicy` allows ingress only from the home LAN on the server port, and egress only to cluster DNS and public HTTPS (private ranges are excluded).
- **Stateful design:** SQLite on a local-path PVC, so the Deployment uses the `Recreate` strategy and is pinned to one node.
- **Source IP preservation:** a `NodePort` Service with `externalTrafficPolicy: Local`, so the policy can filter by client address.
- **TLS and secrets:** the panel certificate and credentials are Kubernetes Secrets created out of band, never committed.
- **Backups:** a daily CronJob copies the database to a separate volume and keeps 14 days.

## Manifests

| File | Purpose |
|---|---|
| `namespace.yaml` | Namespace |
| `deployment.yaml` | Server Deployment with probes, resource limits and the security context above |
| `service.yaml` | NodePort Service for the collectors |
| `networkpolicy.yaml` | Ingress and egress restrictions |
| `pvc.yaml`, `pvc-backup.yaml` | Data and backup volumes |
| `cronjob-backup.yaml` | Daily database backup with 14-day retention |
| `kustomization.yaml` | Ties everything together |

```bash
kubectl apply -k k8s/
```
