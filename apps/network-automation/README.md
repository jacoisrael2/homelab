# Network automation

A reference implementation of network automation for a cloud provider data center, built and tested in my homelab
before it goes to production. The production environment runs Juniper QFX, MX and SRX equipment, OpenStack with
Neutron, NetBox on Kubernetes, and observability with Zabbix, Grafana, Loki and Akvorado.

The idea is simple: the homelab is where I study and validate each piece, and what works here is adapted for the
real environment. Everything in this folder is generic and sanitized (see [decision 0001](docs/decisions/0001-public-reference-private-production.md)).

## The workflow

```text
 Source of truth ──> render configs ──> validate in a lab ──> deploy with a safe rollback ──> verify and observe
 (NetBox / Nautobot)  (Jinja, Python)    (containerlab)         (Ansible, commit confirmed)     (Zabbix, Grafana, Loki, Akvorado)
```

1. **Intent lives in the source of truth.** Devices, interfaces, VLANs, VRFs, prefixes and tenants are data, not config files.
2. **Configuration is rendered** from that data with templates, so the same input always gives the same output.
3. **Every change is validated in a lab first,** using containerlab with Junos images, before anything touches a real device.
4. **Deployment is automated and reversible:** diff first, commit confirmed on Junos, then verify.
5. **Observability closes the loop:** metrics, logs and flows show whether the network behaves as intended.

More detail in [docs/architecture.md](docs/architecture.md).

## Components

| Folder | Scope | Status |
|---|---|---|
| [`source-of-truth/`](source-of-truth) | NetBox (production) and Nautobot (study), data model, NetBox to Nautobot migration | Nautobot pilot done, NetBox running in the lab |
| [`juniper/`](juniper) | QFX and MX: templates, Ansible, PyEZ, validation | To be ported from private lab work |
| [`firewall/`](firewall) | SRX security policy as code | To be ported |
| [`openstack/`](openstack) | Neutron networks, subnets and security groups from the source of truth | To be ported |
| [`observability/`](observability) | Zabbix templates, Grafana dashboards, Loki | Zabbix and Grafana running in the lab; Loki planned |
| [`flows/`](flows) | Flow collection and analysis with Akvorado | Running in the lab |
| [`lab/`](lab) | containerlab topologies used to validate changes | To be ported |
| [`pipelines/`](pipelines) | CI that renders, lints and validates every change | Planned |

## Roadmap

1. Source of truth with real data shape (done for the pilot) and a documented data model.
2. Template-driven Junos configuration for a spine-leaf fabric, validated in containerlab.
3. Pipeline: lint, render, diff, validate in the lab on every pull request.
4. SRX policy as code with the same review and validation flow.
5. Neutron provisioning driven by the source of truth, with drift detection.
6. Dashboards and alerts that reflect the source of truth (expected versus actual).
