#!/usr/bin/env python3
"""Read-only example: query Nautobot with pynautobot and GraphQL. Token in NAUTOBOT_TOKEN."""
import os, collections as C, pynautobot
nb = pynautobot.api(os.environ.get("NAUTOBOT_URL", "http://127.0.0.1:8080"), token=os.environ["NAUTOBOT_TOKEN"])
devs = list(nb.dcim.devices.filter(location=["SP1", "PA1"]))
print(f"{len(devs)} devices (SP1+PA1) | Nautobot {nb.version}")
print("by role:", dict(C.Counter(d.role.name for d in devs)))
no_ip = [d.name for d in devs if str(d.status.name) == "Active" and not d.primary_ip4]
print("active devices without a primary IP:", no_ip or "none")
d = devs[0]; ifs = list(nb.dcim.interfaces.filter(device=d.name))
print(f"\n{d.name} ({d.device_type.model}) - {len(ifs)} interfaces; with IPs:")
for i in ifs:
    ips = list(nb.ipam.ip_addresses.filter(interfaces=i.id))
    if ips: print("  ", i.name, [str(x.address) for x in ips])
# GraphQL: a single call returns the whole graph
q = '{ devices(location: ["SP1"]) { name role { name } interfaces { name ip_addresses { address } } } }'
r = nb.graphql.query(query=q); print("\nGraphQL devices SP1:", len(r.json["data"]["devices"]))
