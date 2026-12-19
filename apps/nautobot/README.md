# Nautobot: Source of Truth, migration and automation

A hands-on project to evaluate [Nautobot](https://nautobot.com) as the network Source of Truth (SoT), migrate an
existing NetBox inventory into it, and drive automation from it with Ansible and Python. It runs on the cluster
with its database on CloudNativePG.

The goal is to rehearse, on a lab, the same path a company would follow when moving from NetBox to Nautobot:
data model decisions, a repeatable migration, validation, and automation that consumes the SoT.

> Nothing sensitive lives here. Exported inventory data, tokens and passwords are excluded by `.gitignore`.

## Layout

| Folder | Contents |
|---|---|
| `k8s/` | Nautobot Helm values, Redis, Ingress, the `pg-main` CloudNativePG cluster, metrics-server |
| `migration/` | `export_netbox.py` (API to JSON), `migrate.py` (JSON to Nautobot, idempotent), `validate.py` |
| `automation/` | Ansible dynamic inventory and a read-only report playbook, plus a `pynautobot`/GraphQL example |

## Deploy

```bash
kubectl apply -f k8s/pg-main.yaml                  # PostgreSQL (3 instances, CloudNativePG)
# create the `nautobot` database/role and the Secrets nautobot-db, -redis, -django and -superuser (not versioned)
kubectl apply -f k8s/nautobot-redis.yaml
helm upgrade --install nautobot nautobot/nautobot --version 3.2.1 -n nautobot -f k8s/nautobot-values.yaml
kubectl apply -f k8s/nautobot-ingress.yaml
```

## NetBox to Nautobot migration

The official importer targets NetBox 3.x and Nautobot 2.x, so I wrote an API-based pipeline for NetBox 4.x and
Nautobot 3.x. The source inventory has about 340 devices, 3,100 interfaces, 190 VRFs, 500 prefixes and 2,400 IP addresses.

Key design decisions:

- **One Nautobot Namespace per VRF.** Nautobot enforces unique prefixes per Namespace, and 69 prefixes repeat across VRFs in the source.
- **Synthetic parent prefixes.** Nautobot requires a parent prefix for every IP, so addresses without one get a generated parent.
- **Custom fields and object references** are mapped to Nautobot custom fields; reference fields become text.
- **Idempotent writes** (get-or-create), so the migration can be re-run safely after a failure.
- **Out of scope:** change history, users, tokens, webhooks and scripts (scripts become Nautobot Jobs).

The pilot (two sites, 22 devices, 2,556 interfaces, 228 IPs, 95 prefixes, 3 VRFs) finished with zero errors, and
counts and sampled objects were checked against the source.

```bash
NB_TOKEN=<netbox token>     python3 migration/export_netbox.py            # read-only export to ./export
NT=<nautobot token>         python3 migration/migrate.py pilot            # or: full
NT=<nautobot token>         python3 migration/validate.py
```

`NETBOX_EXPORT_DIR` overrides the export folder (default `./export`, ignored by Git).

## Automation

```bash
cd automation && ./run.sh inventory|report|validation|version|python
```

`run.sh` opens a temporary port-forward and reads the API token from the cluster Secret, so nothing is written to disk.
It builds an Ansible inventory from Nautobot, reports devices with no primary IP, lists Junos devices whose
version differs from the target version, and runs the same kind of query through `pynautobot` and GraphQL.
Everything is read-only.

## Roadmap

- [ ] Finish the migration scope: VLANs, virtual machines and interfaces, cables, circuits, ASNs, config contexts
- [ ] Run the full migration in the lab and reconcile counts
- [ ] Custom image with Nautobot Apps (Data Validation Engine, Golden Config)
- [ ] Generate Junos configuration from the SoT with Jinja and review it with `--check`
- [ ] Terraform: read prefixes and VRFs from Nautobot to provision cloud resources
- [ ] Put the public endpoint behind SSO and rotate the initial admin password
