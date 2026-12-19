#!/usr/bin/env python3
"""Valida o piloto: compara NetBox (JSON exportado) x Nautobot (API). Token em env NT."""
import os, json, requests, collections as C
B = os.environ.get("NAUTOBOT_URL", "http://192.168.1.241:30922"); E = os.environ.get("NETBOX_EXPORT_DIR", os.path.expanduser("~/talos-prod/migracao-nautobot/export"))
S = requests.Session(); S.headers.update({"Authorization": f"Token {os.environ['NT']}", "Host": "nautobot.jaco.lab", "Accept": "application/json"})
L = lambda n: json.load(open(f"{E}/{n}.json"))
def cnt(p, **q): return S.get(f"{B}/api/{p}/", params=dict(q, limit=1, depth=0)).json()["count"]
def todos(p, **q):
    out=[]; u=f"{B}/api/{p}/"; q=dict(q, limit=1000, depth=1)
    while u:
        d=S.get(u, params=q).json(); q=None; out+=d["results"]; u=d.get("next"); u=u and u.replace("http://nautobot.jaco.lab", B)
    return out
dev = [d for d in L("dcim_devices") if d["site"]["name"] in ("SP1", "PA1")]; ids = {d["id"] for d in dev}
ifs = [i for i in L("dcim_interfaces") if i["device"]["id"] in ids]
print(f"{'item':38}{'NetBox':>9}{'Nautobot':>10}")
def linha(n, a, b): print(f"{n:38}{a:>9}{b:>10}  {'OK' if a==b else '<<< DIFERENTE'}")
linha("devices (SP1+PA1)", len(dev), sum(cnt("dcim/devices", location=l["id"]) for l in todos("dcim/locations") if l["name"] in ("SP1","PA1") or (l.get("parent") and l["parent"].get("name") in ("SP1","PA1"))) )
linha("interfaces dos devices piloto", len(ifs), sum(cnt("dcim/interfaces", device=d["name"]) for d in dev))
linha("tenants", len(L("tenancy_tenants")), cnt("tenancy/tenants"))
linha("tenant groups", len(L("tenancy_tenant-groups")), cnt("tenancy/tenant-groups"))
linha("fabricantes", len(L("dcim_manufacturers")), cnt("dcim/manufacturers"))
linha("platforms", len(L("dcim_platforms")), cnt("dcim/platforms"))
linha("device types", len(L("dcim_device-types")), cnt("dcim/device-types"))
linha("racks", len(L("dcim_racks")), cnt("dcim/racks"))
linha("custom fields", len(L("extras_custom-fields")), cnt("extras/custom-fields"))
linha("tags", len(L("extras_tags")), cnt("extras/tags"))
linha("virtual chassis (usados)", len({d["virtual_chassis"]["id"] for d in dev if d.get("virtual_chassis")}), cnt("dcim/virtual-chassis"))
# IPs globais do piloto
ipg = [i for i in L("ipam_ip-addresses") if not i.get("vrf") and i.get("assigned_object_type")=="dcim.interface" and i["assigned_object"].get("device",{}).get("id") in ids]
print("IPs de interface (sem VRF) piloto:", len(ipg), "| IPs no Nautobot (todos):", cnt("ipam/ip-addresses"), "| prefixos:", cnt("ipam/prefixes"), "| namespaces:", cnt("ipam/namespaces"), "| VRFs:", cnt("ipam/vrfs"))
# prova overlap: prefixo duplicado em namespaces diferentes
ps = todos("ipam/prefixes", prefix="10.100.100.0/24")
print("prefixo 10.100.100.0/24 existe em", len(ps), "namespaces:", sorted(p["namespace"]["name"] for p in ps))
# amostra de campos: 3 devices
import random; random.seed(1)
for d in random.sample(dev, 3):
    r = S.get(f"{B}/api/dcim/devices/", params={"name": d["name"], "depth": 1}).json()["results"][0]
    ok = [("serial", d["serial"]==r["serial"]), ("status", d["status"]["label"].lower()==r["status"]["name"].lower()), ("role", d["role"]["name"]==r["role"]["name"]),
          ("type", d["device_type"]["model"]==r["device_type"]["model"]), ("tenant", (d["tenant"] or {}).get("name")==(r["tenant"] or {}).get("name")),
          ("primary_ip4", (d["primary_ip4"] or {}).get("address")==(r["primary_ip4"] or {}).get("address")),
          ("custom_fields", all(str(r["custom_fields"].get(k))==str(v) for k,v in d["custom_fields"].items() if v not in (None,"",[]) and not isinstance(v,(dict,list))))]
    print("amostra", d["name"], {k:("ok" if v else "DIF") for k,v in ok})
