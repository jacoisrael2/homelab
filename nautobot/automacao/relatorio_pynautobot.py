#!/usr/bin/env python3
"""Exemplo Python (somente leitura): consulta o Nautobot com pynautobot. Token em NAUTOBOT_TOKEN."""
import os, collections as C, pynautobot
nb = pynautobot.api(os.environ.get("NAUTOBOT_URL", "http://127.0.0.1:8080"), token=os.environ["NAUTOBOT_TOKEN"])
devs = list(nb.dcim.devices.filter(location=["SP1", "PA1"]))
print(f"{len(devs)} devices (SP1+PA1) | Nautobot {nb.version}")
print("por role:", dict(C.Counter(d.role.name for d in devs)))
sem_ip = [d.name for d in devs if str(d.status.name) == "Active" and not d.primary_ip4]
print("ativos sem IP primario:", sem_ip or "nenhum")
d = devs[0]; ifs = list(nb.dcim.interfaces.filter(device=d.name))
print(f"\n{d.name} ({d.device_type.model}) - {len(ifs)} interfaces; com IP:")
for i in ifs:
    ips = list(nb.ipam.ip_addresses.filter(interfaces=i.id))
    if ips: print("  ", i.name, [str(x.address) for x in ips])
# GraphQL: uma chamada traz o grafo inteiro
q = '{ devices(location: ["SP1"]) { name role { name } interfaces { name ip_addresses { address } } } }'
r = nb.graphql.query(query=q); print("\nGraphQL devices SP1:", len(r.json["data"]["devices"]))
