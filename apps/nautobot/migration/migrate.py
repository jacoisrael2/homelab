#!/usr/bin/env python3
"""NetBox (exported JSON) -> Nautobot 3.x migration through the REST API. Idempotent (get-or-create).
Usage: NT=<nautobot token> python3 migrate.py pilot|full
The Nautobot token is read from the NT environment variable; no secrets are written to disk."""
import os, sys, json, re, time, ipaddress, collections as C
import requests

BASE = os.environ.get("NAUTOBOT_URL", "http://192.168.1.241:30922")
HOST = os.environ.get("NAUTOBOT_HOST", "nautobot.jaco.lab")
EXP = os.environ.get("NETBOX_EXPORT_DIR", "./export")
MODO = sys.argv[1] if len(sys.argv) > 1 else "pilot"

S = requests.Session()
S.headers.update({"Authorization": f"Token {os.environ['NT']}", "Accept": "application/json",
                  "Content-Type": "application/json", "Host": HOST})
ERROS = C.Counter(); AMOSTRA = {}; SINTETICOS = set()


def L(n):
    return json.load(open(f"{EXP}/{n}.json"))


def api(method, path, **kw):
    url = path if path.startswith("http") else f"{BASE}/api/{path.lstrip('/')}"
    for t in range(4):
        try:
            r = S.request(method, url, timeout=120, **kw)
            break
        except requests.RequestException as e:
            time.sleep(2 * (t + 1)); r = None
    return r


def lista(path, **params):
    out = []; url = f"{BASE}/api/{path}/"; params = dict(params, limit=1000, depth=0)
    while url:
        r = api("GET", url, params=params); params = None
        if r is None or r.status_code != 200:
            return out
        d = r.json(); out += d["results"]; url = d.get("next")
        if url: url = url.replace("http://nautobot.jaco.lab", BASE).replace("https://nautobot.jaco.lab", BASE)
    return out


def falha(tag, payload, r):
    ERROS[tag] += 1
    if tag not in AMOSTRA or len([k for k in AMOSTRA if k == tag]) < 1:
        AMOSTRA[tag] = (str(payload)[:300], (r.status_code if r is not None else 'sem resposta'), (r.text[:400] if r is not None else ''))


def ensure(path, lookup, payload, tag=None):
    """Retorna id existente (por filtro) ou cria. None em caso de erro."""
    tag = tag or path
    r = api("GET", f"{path}/", params=dict(lookup, depth=0, limit=2))
    if r is not None and r.status_code == 200 and r.json()["count"] >= 1:
        return r.json()["results"][0]["id"]
    r = api("POST", f"{path}/", data=json.dumps(payload))
    for _ in range(6):  # content type nao suportado pelo modelo: remove e tenta de novo
        if r is not None and r.status_code == 400 and "content_types" in r.text and "Invalid content type" in r.text:
            ruins = set(re.findall(r"Invalid content type: ([\w.]+)", r.text))
            payload = dict(payload, content_types=[c for c in payload["content_types"] if c not in ruins])
            print(f"   ({path}: content type(s) nao suportado(s) removido(s): {', '.join(sorted(ruins))})")
            r = api("POST", f"{path}/", data=json.dumps(payload))
        else: break
    if r is not None and r.status_code in (200, 201):
        return r.json()["id"]
    falha(tag, payload, r); return None


# ---------- mapeamentos ----------
STATUS = {"active": "Active", "offline": "Offline", "failed": "Failed", "staged": "Staged", "planned": "Planned",
          "decommissioning": "Decommissioning", "inventory": "Inventory", "reserved": "Reserved",
          "deprecated": "Deprecated", "container": "Container", "available": "Available", "provisioning": "Provisioning"}
CT_NB2NA = {"dcim.site": "dcim.location", "dcim.location": "dcim.location", "dcim.region": "dcim.location"}


def ct(x):
    return CT_NB2NA.get(x, x)


_VALID = None


def vc(lst):
    """Filtra content types para os que existem no Nautobot (evita 400 'Invalid content type')."""
    global _VALID
    if _VALID is None:
        _VALID = {f"{c['app_label']}.{c['model']}" for c in lista("extras/content-types")}
    bons = [c for c in lst if c in _VALID]
    ruins = sorted(set(lst) - set(bons))
    if ruins: print("   (content types inexistentes no Nautobot, ignorados:", ", ".join(ruins), ")")
    return bons


def sname(v):
    return STATUS.get(v, v.capitalize())


def val(x):
    return x["value"] if isinstance(x, dict) and "value" in x else x


# ---------- 0. base: tipos de localizacao, status, roles ----------
def role(nome, cts, desc="", color=None):
    ex = lista("extras/roles", name=nome)
    if ex:
        cur = set(ex[0]["content_types"]); novo = sorted(cur | set(vc(cts)))
        if novo != sorted(cur):
            r = api("PATCH", f"extras/roles/{ex[0]['id']}/", data=json.dumps({"content_types": novo}))
            if r is None or r.status_code != 200: falha("role-patch", nome, r)
        return ex[0]["id"]
    p = {"name": nome, "content_types": vc(cts), "description": desc}
    if color: p["color"] = color
    return ensure("extras/roles", {"name": nome}, p, "role")


def base():
    print("== base: status/roles/location types")
    CTS_STATUS = ["dcim.device", "dcim.interface", "dcim.rack", "dcim.location", "ipam.prefix", "ipam.ipaddress", "ipam.vlan",
                  "ipam.vrf", "virtualization.virtualmachine", "virtualization.vminterface", "circuits.circuit", "dcim.cable"]
    usados = set()
    for f in ("dcim_devices", "dcim_sites", "dcim_racks", "ipam_prefixes", "ipam_ip-addresses", "ipam_vlans",
              "virtualization_virtual-machines", "circuits_circuits", "dcim_interfaces", "virtualization_interfaces"):
        for x in L(f):
            if x.get("status"): usados.add(sname(val(x["status"])))
    existentes = {s["name"]: s for s in lista("extras/statuses")}
    for nome in sorted(usados | {"Active", "Offline"}):
        if nome in existentes:
            cur = set(existentes[nome]["content_types"]); falta = [c for c in CTS_STATUS if c not in cur]
            if falta:
                r = api("PATCH", f"extras/statuses/{existentes[nome]['id']}/", data=json.dumps({"content_types": sorted(cur | set(CTS_STATUS))}))
                if r is None or r.status_code != 200: falha("status-patch", nome, r)
        else:
            ensure("extras/statuses", {"name": nome}, {"name": nome, "content_types": vc(CTS_STATUS)}, "status")
    # roles de device/VM
    for rl in L("dcim_device-roles"):
        role(rl["name"], ["dcim.device", "virtualization.virtualmachine"], rl.get("description", ""), rl.get("color") or "9e9e9e")
    for rl in L("ipam_roles"):
        role(rl["name"], ["ipam.prefix", "ipam.vlan"], rl.get("description", ""))
    for rl in L("dcim_rack-roles"):
        role(rl["name"], ["dcim.rack"])
    # location types
    reg = ensure("dcim/location-types", {"name": "Region"}, {"name": "Region", "nestable": True, "content_types": []}, "loctype")
    site = ensure("dcim/location-types", {"name": "Site"}, {"name": "Site", "parent": reg, "content_types": [
        "dcim.device", "dcim.rack", "dcim.rackgroup", "ipam.prefix", "ipam.vlan", "ipam.vlangroup", "virtualization.cluster",
        "circuits.circuittermination"]}, "loctype")
    room = ensure("dcim/location-types", {"name": "Room"}, {"name": "Room", "parent": site, "nestable": True, "content_types": [
        "dcim.device", "dcim.rack", "dcim.rackgroup", "ipam.prefix", "ipam.vlan"]}, "loctype")
    return {"Region": reg, "Site": site, "Room": room}


# ---------- 1. custom fields e tags ----------
def custom_fields():
    print("== custom fields e tags")
    ctlist = lambda cf: vc(sorted({ct(x) for x in cf["object_types"]}))
    choicesets = {c["id"]: c for c in L("extras_custom-field-choice-sets")}
    TIPO = {"text": "text", "longtext": "text", "integer": "integer", "decimal": "integer", "boolean": "boolean", "date": "date",
            "datetime": "text", "url": "url", "json": "json", "select": "select", "multiselect": "multi-select",
            "object": "text", "multiobject": "text"}
    existentes_cf = {c["key"]: c["id"] for c in lista("extras/custom-fields")}
    for cf in L("extras_custom-fields"):
        t = val(cf["type"]); key = cf["name"]
        payload = {"key": key, "label": cf.get("label") or key, "type": TIPO.get(t, "text"), "content_types": ctlist(cf),
                   "required": False, "description": cf.get("description", "")}
        if t in ("object", "multiobject"): payload["description"] = (payload["description"] + f" [NetBox tipo {t}: migrado como texto]").strip()
        cid = existentes_cf.get(key) or ensure("extras/custom-fields", {"key": key}, payload, "custom-field")
        if cid and t in ("select", "multiselect") and cf.get("choice_set"):
            cs = choicesets.get(cf["choice_set"]["id"], {})
            for i, ch in enumerate(cs.get("extra_choices", [])):
                v = ch[0] if isinstance(ch, list) else ch
                ensure("extras/custom-field-choices", {"custom_field": key, "value": v}, {"custom_field": cid, "value": v, "weight": 100 + i}, "cf-choice")
    ctall = ["dcim.device", "dcim.interface", "dcim.rack", "dcim.location", "dcim.platform", "dcim.devicetype", "ipam.prefix",
             "ipam.ipaddress", "ipam.vlan", "ipam.vrf", "tenancy.tenant", "virtualization.virtualmachine", "virtualization.vminterface",
             "virtualization.cluster", "circuits.circuit", "circuits.provider"]
    for tg in L("extras_tags"):
        ensure("extras/tags", {"name": tg["name"]}, {"name": tg["name"], "color": (tg.get("color") or "9e9e9e"), "content_types": vc(ctall),
               "description": tg.get("description", "")}, "tag")


def cfdata(obj):
    """custom_fields do NetBox -> Nautobot (descarta nulos; objetos viram texto)."""
    out = {}
    for k, v in (obj.get("custom_fields") or {}).items():
        if v in (None, "", []): continue
        if isinstance(v, dict): v = v.get("name") or v.get("display") or str(v.get("id"))
        if isinstance(v, list): v = ", ".join(str(i.get("name") or i.get("display") or i) if isinstance(i, dict) else str(i) for i in v)
        out[k] = v
    return out


def tags(obj):
    return [{"name": t["name"]} for t in obj.get("tags", [])]


# ---------- 2. tenancy, dcim base ----------
def tenancy():
    print("== tenants")
    ids = {}
    grupos = L("tenancy_tenant-groups"); bynb = {g["id"]: g for g in grupos}
    feitos = {}
    def fazer(g):
        if g["id"] in feitos: return feitos[g["id"]]
        pai = fazer(bynb[g["parent"]["id"]]) if g.get("parent") else None
        p = {"name": g["name"], "description": g.get("description", "")}
        if pai: p["parent"] = pai
        feitos[g["id"]] = ensure("tenancy/tenant-groups", {"name": g["name"]}, p, "tenant-group"); return feitos[g["id"]]
    for g in grupos: fazer(g)
    for t in L("tenancy_tenants"):
        p = {"name": t["name"], "description": t.get("description", ""), "comments": t.get("comments", ""), "custom_fields": cfdata(t), "tags": tags(t)}
        if t.get("group"): p["tenant_group"] = feitos.get(t["group"]["id"])
        ids[t["id"]] = ensure("tenancy/tenants", {"name": t["name"]}, p, "tenant")
    return ids


def dcim_base():
    print("== fabricantes, platforms, device types")
    man = {m["id"]: ensure("dcim/manufacturers", {"name": m["name"]}, {"name": m["name"], "description": m.get("description", "")}, "manufacturer") for m in L("dcim_manufacturers")}
    plat = {}
    for p in L("dcim_platforms"):
        pl = {"name": p["name"], "description": p.get("description", "")}
        if p.get("manufacturer"): pl["manufacturer"] = man.get(p["manufacturer"]["id"])
        plat[p["id"]] = ensure("dcim/platforms", {"name": p["name"]}, pl, "platform")
    dts = {}
    for d in L("dcim_device-types"):
        pl = {"manufacturer": man[d["manufacturer"]["id"]], "model": d["model"], "u_height": d.get("u_height") or 1,
              "is_full_depth": d.get("is_full_depth", True), "part_number": d.get("part_number") or "", "comments": d.get("comments", "")}
        dts[d["id"]] = ensure("dcim/device-types", {"model": d["model"], "manufacturer": d["manufacturer"]["name"]}, pl, "device-type")
    return man, plat, dts


def locais(tipos, tenant):
    print("== regioes, sites, locations, racks")
    reg = {}
    regs = L("dcim_regions"); byid = {r["id"]: r for r in regs}
    def fr(r):
        if r["id"] in reg: return reg[r["id"]]
        p = {"name": r["name"], "location_type": tipos["Region"], "status": "Active", "description": r.get("description", "")}
        if r.get("parent"): p["parent"] = fr(byid[r["parent"]["id"]])
        reg[r["id"]] = ensure("dcim/locations", {"name": r["name"], "location_type": "Region"}, p, "location-region"); return reg[r["id"]]
    for r in regs: fr(r)
    sem_regiao = ensure("dcim/locations", {"name": "Sem regiao", "location_type": "Region"},
                        {"name": "Sem regiao", "location_type": tipos["Region"], "status": "Active",
                         "description": "Criada na migracao: sites sem regiao no NetBox"}, "location-region")
    site = {}
    for s in L("dcim_sites"):
        p = {"name": s["name"], "location_type": tipos["Site"], "status": sname(val(s["status"])), "description": s.get("description", ""),
             "physical_address": s.get("physical_address", ""), "latitude": s.get("latitude"), "longitude": s.get("longitude"),
             "custom_fields": cfdata(s), "tags": tags(s)}
        p["parent"] = reg.get(s["region"]["id"]) if s.get("region") else sem_regiao
        if s.get("tenant"): p["tenant"] = tenant.get(s["tenant"]["id"])
        site[s["id"]] = ensure("dcim/locations", {"name": s["name"], "location_type": "Site"}, p, "location-site")
    loc = {}
    for l in L("dcim_locations"):
        p = {"name": l["name"], "location_type": tipos["Room"], "status": sname(val(l["status"])), "parent": site.get(l["site"]["id"]), "description": l.get("description", "")}
        loc[l["id"]] = ensure("dcim/locations", {"name": l["name"], "location_type": "Room"}, p, "location-room")
    racks = {}
    for r in L("dcim_racks"):
        base_loc = loc.get(r["location"]["id"]) if r.get("location") else site.get(r["site"]["id"])
        p = {"name": r["name"], "location": base_loc, "status": sname(val(r["status"])), "u_height": r.get("u_height") or 42,
             "facility_id": r.get("facility_id"), "comments": r.get("comments", ""), "custom_fields": cfdata(r), "tags": tags(r)}
        if r.get("tenant"): p["tenant"] = tenant.get(r["tenant"]["id"])
        racks[r["id"]] = ensure("dcim/racks", {"name": r["name"], "location": base_loc}, p, "rack")
    return site, loc, racks


# ---------- 3. IPAM ----------
def vrfs_e_prefixos(escopo_vrfs, escopo_prefixos, tenant, site):
    print(f"== VRFs/namespaces ({len(escopo_vrfs)}) e prefixos ({len(escopo_prefixos)})")
    ns = {None: ensure("ipam/namespaces", {"name": "Global"}, {"name": "Global"}, "namespace")}
    vrf = {}
    for v in escopo_vrfs:
        ns[v["id"]] = ensure("ipam/namespaces", {"name": v["name"]}, {"name": v["name"], "description": f"VRF {v['name']} (NetBox)"}, "namespace")
        p = {"name": v["name"], "namespace": ns[v["id"]], "rd": v.get("rd"), "description": v.get("description", ""), "custom_fields": cfdata(v), "tags": tags(v)}
        if v.get("tenant"): p["tenant"] = tenant.get(v["tenant"]["id"])
        vrf[v["id"]] = ensure("ipam/vrfs", {"name": v["name"], "namespace": v["name"]}, p, "vrf")
    pid = {}
    for x in sorted(escopo_prefixos, key=lambda x: int(x["prefix"].split("/")[1])):  # pais antes dos filhos
        nsid = ns.get(x["vrf"]["id"] if x.get("vrf") else None)
        p = {"prefix": x["prefix"], "namespace": nsid, "status": sname(val(x["status"])), "type": "network", "description": x.get("description", ""),
             "custom_fields": cfdata(x), "tags": tags(x)}
        if x.get("role"): p["role"] = {"name": x["role"]["name"]}
        if x.get("tenant"): p["tenant"] = tenant.get(x["tenant"]["id"])
        if x.get("scope") and x.get("scope_type") == "dcim.site": p["location"] = site.get(x["scope_id"])
        pid[x["id"]] = ensure("ipam/prefixes", {"prefix": x["prefix"], "namespace": nsid}, p, "prefix")
        if x.get("vrf") and pid[x["id"]]:
            ensure("ipam/vrf-prefix-assignments", {"vrf": x["vrf"]["name"], "prefix": pid[x["id"]]}, {"vrf": vrf[x["vrf"]["id"]], "prefix": pid[x["id"]]}, "vrf-prefix")
    return ns, vrf, pid


# ---------- 4. devices e interfaces ----------
def devices(dev_nb, tenant, plat, dts, site, loc, racks):
    print(f"== devices ({len(dev_nb)})")
    ids = {}
    vcs = {}
    usados_vc = {d["virtual_chassis"]["id"] for d in dev_nb if d.get("virtual_chassis")}
    for v in L("dcim_virtual-chassis"):
        if v["id"] in usados_vc:
            vcs[v["id"]] = ensure("dcim/virtual-chassis", {"name": v["name"]}, {"name": v["name"], "domain": v.get("domain") or ""}, "virtual-chassis")
    for d in dev_nb:
        l = loc.get(d["location"]["id"]) if d.get("location") else site.get(d["site"]["id"])
        p = {"name": d["name"], "device_type": dts[d["device_type"]["id"]], "role": {"name": d["role"]["name"]}, "location": l,
             "status": sname(val(d["status"])), "serial": d.get("serial") or "", "asset_tag": d.get("asset_tag"), "comments": d.get("comments", ""),
             "custom_fields": cfdata(d), "tags": tags(d)}
        if d.get("platform"): p["platform"] = plat.get(d["platform"]["id"])
        if d.get("tenant"): p["tenant"] = tenant.get(d["tenant"]["id"])
        if d.get("virtual_chassis"):
            p["virtual_chassis"] = vcs.get(d["virtual_chassis"]["id"]); p["vc_position"] = d.get("vc_position"); p["vc_priority"] = d.get("vc_priority")
        if d.get("rack"): p["rack"] = racks.get(d["rack"]["id"])
        if d.get("rack") and d.get("position") is not None: p["position"] = int(d["position"]); p["face"] = val(d["face"]) if d.get("face") else "front"
        ids[d["id"]] = ensure("dcim/devices", {"name": d["name"], "location": l}, p, "device")
        if d.get("virtual_chassis") and ids[d["id"]]:  # garante VC mesmo em device ja existente
            r = api("PATCH", f"dcim/devices/{ids[d['id']]}/", data=json.dumps({"virtual_chassis": vcs.get(d["virtual_chassis"]["id"]),
                    "vc_position": d.get("vc_position"), "vc_priority": d.get("vc_priority")}))
            if r is None or r.status_code != 200: falha("device-vc", d["name"], r)
    for v in L("dcim_virtual-chassis"):  # master do VC
        if v["id"] in vcs and v.get("master") and ids.get(v["master"]["id"]):
            r = api("PATCH", f"dcim/virtual-chassis/{vcs[v['id']]}/", data=json.dumps({"master": ids[v["master"]["id"]]}))
            if r is None or r.status_code != 200: falha("vc-master", v["name"], r)
    return ids


def interfaces(dev_nb, devid, ifs_nb):
    print(f"== interfaces ({len(ifs_nb)})")
    pernb = {}; por_dev = C.defaultdict(list)
    for i in ifs_nb: por_dev[i["device"]["id"]].append(i)
    for d in dev_nb:
        nid = devid.get(d["id"])
        if not nid: continue
        existentes = {x["name"]: x["id"] for x in lista("dcim/interfaces", device=nid)}
        for i in por_dev[d["id"]]:
            if i["name"] in existentes: pernb[i["id"]] = existentes[i["name"]]; continue
            p = {"device": nid, "name": i["name"], "type": val(i["type"]), "status": "Active" if i.get("enabled", True) else "Offline",
                 "enabled": i.get("enabled", True), "description": i.get("description", ""), "mtu": i.get("mtu"),
                 "custom_fields": cfdata(i), "tags": tags(i)}
            mac = i.get("mac_address") or (i.get("primary_mac_address") or {}).get("mac_address")
            if mac: p["mac_address"] = mac
            if i.get("mode"): p["mode"] = val(i["mode"])
            r = api("POST", "dcim/interfaces/", data=json.dumps(p))
            if r is not None and r.status_code in (200, 201): pernb[i["id"]] = r.json()["id"]
            else: falha("interface", p, r)
    # LAGs (segunda passada)
    for i in ifs_nb:
        if i.get("lag") and i["id"] in pernb and i["lag"]["id"] in pernb:
            r = api("PATCH", f"dcim/interfaces/{pernb[i['id']]}/", data=json.dumps({"lag": pernb[i["lag"]["id"]]}))
            if r is None or r.status_code != 200: falha("interface-lag", i["name"], r)
    return pernb


def ensure_ip(addr, nsid, payload):
    r = api("GET", "ipam/ip-addresses/", params={"address": addr, "namespace": nsid, "depth": 0, "limit": 1})
    if r is not None and r.status_code == 200 and r.json()["count"] >= 1:
        return r.json()["results"][0]["id"]
    r = api("POST", "ipam/ip-addresses/", data=json.dumps(payload))
    if r is not None and r.status_code == 400 and "No suitable parent Prefix" in r.text:
        net = str(ipaddress.ip_interface(addr).network)
        ensure("ipam/prefixes", {"prefix": net, "namespace": nsid},
               {"prefix": net, "namespace": nsid, "status": "Active", "type": "network",
                "description": "Criado na migracao: IP sem prefixo pai no NetBox"}, "prefix-sintetico")
        SINTETICOS.add((net, nsid))
        r = api("POST", "ipam/ip-addresses/", data=json.dumps(payload))
    if r is not None and r.status_code in (200, 201): return r.json()["id"]
    falha("ip", payload, r); return None


def ips(ips_nb, ns, ifmap, devid, dev_by_nbid):
    print(f"== IPs ({len(ips_nb)})")
    ipid = {}
    for x in ips_nb:
        nsid = ns.get(x["vrf"]["id"] if x.get("vrf") else None)
        p = {"address": x["address"], "namespace": nsid, "status": sname(val(x["status"])), "type": "host", "dns_name": x.get("dns_name", ""),
             "description": x.get("description", ""), "custom_fields": cfdata(x), "tags": tags(x)}
        if x.get("role"): p["role"] = {"name": x["role"]["name"]} if isinstance(x["role"], dict) and x["role"].get("name") else None
        ipid[x["id"]] = ensure_ip(x["address"], nsid, p)
        ao = x.get("assigned_object")
        if ipid[x["id"]] and ao and x.get("assigned_object_type") == "dcim.interface" and ao["id"] in ifmap:
            ensure("ipam/ip-address-to-interface", {"ip_address": ipid[x["id"]], "interface": ifmap[ao["id"]]},
                   {"ip_address": ipid[x["id"]], "interface": ifmap[ao["id"]]}, "ip-interface")
    # IP primario dos devices
    for d in dev_by_nbid.values():
        upd = {}
        for k in ("primary_ip4", "primary_ip6"):
            if d.get(k) and d[k]["id"] in ipid and ipid[d[k]["id"]]: upd[k] = ipid[d[k]["id"]]
        if upd and devid.get(d["id"]):
            r = api("PATCH", f"dcim/devices/{devid[d['id']]}/", data=json.dumps(upd))
            if r is None or r.status_code != 200: falha("primary-ip", d["name"], r)
    return ipid


# ---------- main ----------
def main():
    t0 = time.time()
    dev_all = L("dcim_devices")
    if MODO in ("pilot", "piloto"):
        sites_ok = {"SP1", "PA1"}
        dev_nb = [d for d in dev_all if d["site"]["name"] in sites_ok]
        ids_dev = {d["id"] for d in dev_nb}
        ifs_nb = [i for i in L("dcim_interfaces") if i["device"]["id"] in ids_dev]
        # VRFs-piloto: as que contem prefixos duplicados (prova do desenho namespace-por-VRF)
        todos_pref = L("ipam_prefixes")
        cont = C.Counter(p["prefix"] for p in todos_pref)
        vrfs_piloto_ids = {p["vrf"]["id"] for p in todos_pref if p.get("vrf") and cont[p["prefix"]] > 1 and p["prefix"] in ("10.100.100.0/24", "10.190.1.0/24")}
        vrfs_nb = [v for v in L("ipam_vrfs") if v["id"] in vrfs_piloto_ids]
        pref_nb = [p for p in todos_pref if (not p.get("vrf")) or p["vrf"]["id"] in vrfs_piloto_ids]
        ips_nb = [i for i in L("ipam_ip-addresses") if ((not i.get("vrf")) and i.get("assigned_object") and i.get("assigned_object_type") == "dcim.interface"
                  and i["assigned_object"].get("device", {}).get("id") in ids_dev) or (i.get("vrf") and i["vrf"]["id"] in vrfs_piloto_ids)]
        ifs_ips = ifs_nb
    else:
        dev_nb = dev_all; ifs_nb = L("dcim_interfaces"); vrfs_nb = L("ipam_vrfs"); pref_nb = L("ipam_prefixes"); ips_nb = L("ipam_ip-addresses")
    print(f"MODO={MODO}: devices={len(dev_nb)} interfaces={len(ifs_nb)} vrfs={len(vrfs_nb)} prefixos={len(pref_nb)} ips={len(ips_nb)}")
    tipos = base(); custom_fields(); tenant = tenancy(); man, plat, dts = dcim_base()
    site, loc, racks = locais(tipos, tenant)
    ns, vrf, pid = vrfs_e_prefixos(vrfs_nb, pref_nb, tenant, site)
    devid = devices(dev_nb, tenant, plat, dts, site, loc, racks)
    ifmap = interfaces(dev_nb, devid, ifs_nb)
    ips(ips_nb, ns, ifmap, devid, {d["id"]: d for d in dev_nb})
    print(f"\nconcluido em {time.time()-t0:.0f}s")
    print("ERROS:", dict(ERROS)); print("prefixos sinteticos criados (IP sem pai no NetBox):", len(SINTETICOS))
    for k, v in AMOSTRA.items(): print(f"  [{k}] http {v[1]}\n     payload: {v[0]}\n     resp: {v[2]}")


if __name__ == "__main__":
    main()
