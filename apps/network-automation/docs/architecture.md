# Architecture

## Building blocks

| Block | Tooling | Role |
|---|---|---|
| Source of truth | NetBox in production, Nautobot in the study lab | Authoritative inventory and intent |
| Rendering | Jinja2 and Python | Turns data into device configuration |
| Lab validation | containerlab with cRPD and vJunos | Proves a change before production |
| Deployment | Ansible (`junipernetworks.junos`), PyEZ | Applies configuration with diff and commit confirmed |
| Cloud networking | Terraform and Ansible against OpenStack Neutron | Creates networks, subnets and security groups from the same data |
| Metrics | Zabbix and Grafana | Device and service health |
| Logs | Loki | Syslog and automation logs |
| Flows | Akvorado | Traffic visibility from NetFlow and IPFIX |

## Change lifecycle

1. A change starts as a pull request that edits data (source of truth export) or templates.
2. CI lints the templates, renders the configuration for the affected devices and shows the diff.
3. CI deploys the same intent to a containerlab topology and runs checks: BGP and EVPN state, reachability, expected routes.
4. After review and merge, the deployment job pushes to the devices with a commit confirmed timer.
5. Post-deployment checks confirm the result; if they fail, the commit is not confirmed and Junos rolls back by itself.
6. Zabbix, Grafana, Loki and Akvorado show the effect on the running network.

## Where things run

- The Kubernetes platform (Talos Linux) hosts NetBox, Nautobot, Zabbix, Grafana and Akvorado. See the top-level `platform/` and `clusters/` folders.
- containerlab runs on an x86 host with KVM, because vJunos images need hardware virtualization.
- The management host (Raspberry Pi 5) runs the automation tooling against the cluster and the lab.

## Conventions

- Documentation address ranges only (RFC 5737, `2001:db8::/32`) and private ASNs (64512 to 65534) in anything committed here.
- No credentials, tokens or real hostnames in the repository. Secrets come from Vault or the environment.
- Idempotent scripts and read-only checks by default; anything that changes a device is explicit.
