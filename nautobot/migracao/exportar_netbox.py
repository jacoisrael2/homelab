#!/usr/bin/env python3
"""Exporta (somente leitura) o inventario do NetBox via API para JSON. Token via env NB_TOKEN."""
import os, json, sys, requests
BASE = os.environ.get("NB_URL", "http://192.168.1.241:30922")
HOST = os.environ.get("NB_HOST", "netbox.jaco.lab")
S = requests.Session()
S.headers.update({"Authorization": f"Bearer {os.environ['NB_TOKEN']}", "Accept": "application/json", "Host": HOST})
EP = """dcim/regions dcim/site-groups dcim/sites dcim/locations dcim/racks dcim/rack-roles dcim/manufacturers dcim/device-types
dcim/module-types dcim/device-roles dcim/platforms dcim/devices dcim/virtual-chassis dcim/interfaces dcim/cables dcim/front-ports dcim/rear-ports dcim/console-ports dcim/power-ports
ipam/vrfs ipam/route-targets ipam/rirs ipam/aggregates ipam/asns ipam/asn-ranges ipam/roles ipam/prefixes ipam/ip-ranges ipam/ip-addresses ipam/vlan-groups ipam/vlans ipam/services
circuits/providers circuits/circuit-types circuits/circuits circuits/circuit-terminations
virtualization/cluster-types virtualization/cluster-groups virtualization/clusters virtualization/virtual-machines virtualization/interfaces virtualization/virtual-disks
tenancy/tenant-groups tenancy/tenants tenancy/contact-groups tenancy/contacts tenancy/contact-roles
extras/tags extras/custom-fields extras/custom-field-choice-sets extras/config-contexts extras/config-templates""".split()
out = os.environ.get("NETBOX_EXPORT_DIR", os.path.expanduser("~/talos-prod/migracao-nautobot/export")); os.makedirs(out, exist_ok=True)
for ep in EP:
    url = f"{BASE}/api/{ep}/?limit=1000"; rows = []
    while url:
        r = S.get(url, timeout=120)
        if r.status_code == 404: rows = None; break
        r.raise_for_status(); d = r.json(); rows += d["results"]; url = d["next"]
        if url: url = url.replace("http://netbox.jaco.lab", BASE) if "netbox.jaco.lab" in url else url
    name = ep.replace("/", "_")
    if rows is None: print(f"{ep}: nao existe"); continue
    json.dump(rows, open(f"{out}/{name}.json", "w"))
    print(f"{ep}: {len(rows)}")
