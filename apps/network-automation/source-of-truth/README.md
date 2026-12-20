# Source of truth

Authoritative inventory and intent for the network: sites, racks, devices, interfaces, VLANs, VRFs, prefixes, IP addresses
and tenants.

| Item | Purpose |
|---|---|
| [`nautobot/`](nautobot) | Nautobot on the Talos cluster, the NetBox to Nautobot migration pipeline and read-only automation examples |
| NetBox | Runs in the lab to mirror the production setup. Deployment manifests are in the cluster repository, not here |

Planned: a documented data model (which fields drive which template), and a small adapter layer that exports a neutral
data structure from either product for the rendering step.
