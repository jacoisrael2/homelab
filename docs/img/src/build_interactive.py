#!/usr/bin/env python3
"""
Builds topology.html: a single self-contained interactive page (React 18, no CDN,
works offline and from GitHub Pages).

Inputs (all next to this script):
  build_topology.py      generates the SVG markup (light/dark, full/compact)
  topology-app.js        the React viewer (plain JS, no build step)
  vendor/react.production.min.js, vendor/react-dom.production.min.js  (React 18.3.1, MIT)

Usage:  python3 build_interactive.py <outdir>      -> <outdir>/topology.html
Component details shown in the side panel are in NODES below.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_topology as bt  # noqa: E402

# --------------------------------------------------------------------------
# Side-panel content, keyed by the data-node id used in the SVG.
# Keep it factual: everything here is public.
# --------------------------------------------------------------------------
NODES = {
    # Edge
    "Public users": dict(layer="Internet / Edge", title="Public users",
        summary="Anyone on the internet reaching published apps through Cloudflare.",
        facts=["Public hostnames: *.example.com (anonymized)", "HTTPS terminates at the Cloudflare edge",
               "No direct path into the home network"],
        links=["Cloudflare"]),
    "Cloudflare": dict(layer="Internet / Edge", title="Cloudflare (DNS, Tunnel, Access)",
        summary="Public DNS, TLS edge and access control. Traffic reaches the cluster only through the tunnel that the cluster itself opens.",
        facts=["Cloudflare Tunnel: outbound-only connections from cloudflared", "Transport: HTTP/2",
               "Cloudflare Access in front of published apps", "No inbound ports open on the home router"],
        links=["Public users", "cloudflared"]),
    "Sidero Omni (SaaS)": dict(layer="Internet / Edge", title="Sidero Omni (SaaS)",
        summary="Hosted management plane for the Talos cluster.",
        facts=["Connected through SideroLink (WireGuard), dialed outbound from the nodes",
               "Machine and configuration lifecycle"],
        links=["talos-01", "talos-02", "talos-03"]),
    # LAN
    "Home router / gateway": dict(layer="Home network", title="Home router / gateway",
        summary="Default gateway of the flat LAN 192.168.1.0/24.",
        facts=["192.168.1.1", "No inbound port forwarding: public traffic arrives through the tunnel",
               "Outbound only: Cloudflare Tunnel and SideroLink"],
        links=["Cloudflare", "Sidero Omni (SaaS)"]),
    "LAN clients": dict(layer="Home network", title="LAN clients",
        summary="Browsers and laptops on the home network reach apps by internal hostnames.",
        facts=["Hostnames: *.jaco.lab, resolved by the Synology NAS",
               "Entry: MetalLB address 192.168.1.110 or Traefik NodePorts 30922 / 30642"],
        links=["Synology NAS", "MetalLB", "Traefik"]),
    "Synology NAS": dict(layer="Home network", title="Synology NAS",
        summary="Internal DNS and file storage for the LAN.",
        facts=["192.168.1.11", "Authoritative for the internal zone jaco.lab", "File storage over NFS"],
        links=["LAN clients"]),
    "Raspberry Pi 5": dict(layer="Home network", title="Raspberry Pi 5 - management host",
        summary="Out-of-cluster admin box: every change to the cluster starts here.",
        facts=["192.168.1.230 · Ubuntu Server · 16 GB RAM · 256 GB SSD",
               "talosctl, kubectl, helm, Flux CLI", "Ansible, Terraform, Python (pynautobot / GraphQL)",
               "HashiCorp Vault on a single-node k3s",
               "Scheduled backups (systemd timer): etcd snapshot, Kubernetes objects encrypted with age, database dumps",
               "Talos API :50000 on each node, Kubernetes API through the VIP :6443"],
        links=["vip", "talos-api", "Nautobot", "Backups", "Secrets", "Inventory"]),
    "ESXi lab server": dict(layer="Home network", title="ESXi lab server",
        summary="Virtualization host for network and cloud labs, separate from the Kubernetes cluster.",
        facts=["Intel Xeon · 128 GB RAM", "VMware ESXi hypervisor",
               "VMs: OpenStack (private cloud), EVE-NG (network emulation), containerlab (container network labs)"],
        links=[]),
    # Networking
    "MetalLB": dict(layer="Cluster networking", title="MetalLB",
        summary="Gives LoadBalancer Services real LAN addresses (L2 mode, ARP).",
        facts=["Pool lan: 192.168.1.110 to .119", "Pool production: 192.168.1.101 to .109",
               "Traefik LoadBalancer: 192.168.1.110", "Speaker runs on every node"],
        links=["LAN clients", "Traefik"]),
    "Traefik": dict(layer="Cluster networking", title="Traefik",
        summary="The single ingress controller for every app, public or internal.",
        facts=["2 replicas on different nodes", "LoadBalancer 192.168.1.110",
               "NodePorts 30922 / 30642", "Receives tunnel traffic from cloudflared"],
        links=["MetalLB", "cloudflared", "Nautobot", "finlog", "travel-log", "agente-ntt", "Other apps"]),
    "cloudflared": dict(layer="Cluster networking", title="cloudflared",
        summary="Cloudflare Tunnel connector running inside the cluster.",
        facts=["2 replicas", "Transport: HTTP/2", "Outbound-only: no open inbound ports",
               "Forwards public requests to Traefik"],
        links=["Cloudflare", "Traefik"]),
    "Cilium": dict(layer="Cluster networking", title="Cilium",
        summary="eBPF-based CNI; also does Service load balancing, so there is no kube-proxy.",
        facts=["kube-proxy replacement", "Reaches the API server through KubePrism on localhost:7445",
               "Agent on every node"],
        links=["talos-01", "talos-02", "talos-03"]),
    # Apps
    "Nautobot": dict(layer="Applications", title="Nautobot",
        summary="Network source of truth.",
        facts=["Django + Celery + Redis", "Database: pg-main",
               "Read by Ansible and Python as a read-only dynamic inventory (GraphQL)"],
        links=["Traefik", "pg-main", "Inventory"]),
    "finlog": dict(layer="Applications", title="finlog", summary="Self-hosted web app.",
        facts=["FastAPI backend", "React frontend", "Database: pg-main"], links=["Traefik", "pg-main"]),
    "travel-log": dict(layer="Applications", title="travel-log", summary="Self-hosted web app.",
        facts=["FastAPI backend", "Next.js frontend", "PostgreSQL"], links=["Traefik", "pg-main"]),
    "agente-ntt": dict(layer="Applications", title="agente-ntt", summary="Collector / server workload.",
        facts=["Locked down by a restrictive NetworkPolicy"], links=["Traefik"]),
    "Other apps": dict(layer="Applications", title="Other self-hosted apps",
        summary="Additional self-hosted applications behind the same ingress.", facts=[], links=["Traefik"]),
    "Apps": dict(layer="Applications", title="Applications",
        summary="Nautobot, finlog, travel-log, agente-ntt and other self-hosted apps, all behind Traefik.",
        facts=["Nautobot: network source of truth (Django, Celery, Redis)", "finlog: FastAPI + React",
               "travel-log: FastAPI + Next.js + PostgreSQL", "agente-ntt: collector / server, restricted NetworkPolicy"],
        links=["Traefik", "pg-main"]),
    # Data
    "pg-main": dict(layer="Data", title="PostgreSQL pg-main (CloudNativePG)",
        summary="Shared PostgreSQL cluster managed by the CloudNativePG operator.",
        facts=["1 primary on talos-01, replicas on talos-02 and talos-03",
               "Pod anti-affinity by hostname: one instance per node", "Streaming replication between nodes",
               "Services: pg-main-rw (read-write), pg-main-ro (read-only), pg-main-r (any instance)",
               "Volumes: local-path, pinned to each node's disk"],
        links=["CloudNativePG", "Nautobot", "finlog", "travel-log", "talos-01", "talos-02", "talos-03"]),
    # Platform
    "CoreDNS": dict(layer="Platform", title="CoreDNS", summary="Cluster DNS, spread across nodes.", facts=[], links=[]),
    "metrics-server": dict(layer="Platform", title="metrics-server", summary="Resource metrics API (kubectl top, autoscaling).", facts=[], links=[]),
    "Flux CD": dict(layer="Platform", title="Flux CD", summary="GitOps controller bootstrapped from the homelab repository.",
        facts=["Namespace flux-system"], links=["GitOps", "GitHub"]),
    "Argo CD": dict(layer="Platform", title="Argo CD", summary="GitOps tool, installed.", facts=["Namespace argocd"], links=["GitOps"]),
    "local-path": dict(layer="Platform", title="local-path-provisioner",
        summary="Dynamic volumes on the node's local disk.",
        facts=["A volume is bound to the node that holds it"], links=["pg-main"]),
    "CloudNativePG": dict(layer="Platform", title="CloudNativePG operator",
        summary="Runs PostgreSQL clusters: failover, replicas and services.", facts=[], links=["pg-main"]),
    # Control plane and nodes
    "vip": dict(layer="Control plane", title="Control-plane VIP 192.168.1.240:6443",
        summary="Kubernetes API address shared by the three nodes; one node holds it at a time and another takes over if it fails.",
        facts=["kube-apiserver on port 6443", "Used by kubectl, helm and the Flux CLI on the Pi 5"],
        links=["Raspberry Pi 5", "talos-01", "talos-02", "talos-03"]),
    "talos-api": dict(layer="Control plane", title="Talos API (apid) :50000",
        summary="Talos Linux is immutable and API-managed: no SSH, no shell, everything through this API.",
        facts=["Port 50000 on every node", "Driven by talosctl from the Pi 5 and by Sidero Omni"],
        links=["Raspberry Pi 5", "Sidero Omni (SaaS)"]),
    "talos-01": dict(layer="Physical node", title="talos-01",
        summary="Control plane + workloads.",
        facts=["Lenovo ThinkCentre M900", "Intel Core i5 · 32 GB RAM", "192.168.1.241",
               "etcd member, kube-apiserver, cilium-agent, MetalLB speaker", "pg-main primary (local-path volume)"],
        links=["talos-02", "talos-03", "pg-main", "vip"]),
    "talos-02": dict(layer="Physical node", title="talos-02",
        summary="Control plane + workloads.",
        facts=["HP EliteDesk 800", "Intel Core i5 · 8 GB RAM", "192.168.1.242",
               "etcd member, kube-apiserver, cilium-agent, MetalLB speaker", "pg-main replica (local-path volume)"],
        links=["talos-01", "talos-03", "pg-main", "vip"]),
    "talos-03": dict(layer="Physical node", title="talos-03",
        summary="Control plane + workloads.",
        facts=["Lenovo ThinkPad T470", "Intel Core i5 · 8 GB RAM", "192.168.1.243",
               "etcd member, kube-apiserver, cilium-agent, MetalLB speaker", "pg-main replica (local-path volume)"],
        links=["talos-01", "talos-02", "pg-main", "vip"]),
    # CI/CD
    "GitHub": dict(layer="CI/CD & automation", title="GitHub repository",
        summary="The homelab repository: manifests, infrastructure as code and docs.",
        facts=["Source for Flux CD (GitOps)", "Triggers GitHub Actions builds"], links=["GitHub Actions", "GitOps", "Flux CD"]),
    "GitHub Actions": dict(layer="CI/CD & automation", title="GitHub Actions",
        summary="Builds container images and pushes them to GHCR.", facts=[], links=["GitHub", "GHCR"]),
    "GHCR": dict(layer="CI/CD & automation", title="GitHub Container Registry",
        summary="Container images pulled by the cluster nodes.", facts=[], links=["GitHub Actions"]),
    "GitOps": dict(layer="CI/CD & automation", title="GitOps",
        summary="Git is the source of truth for the cluster.",
        facts=["Flux CD bootstrapped from the repository", "Argo CD installed",
               "Apps deployed today with kustomize / kubectl apply"],
        links=["GitHub", "Flux CD", "Argo CD"]),
    "Inventory": dict(layer="CI/CD & automation", title="Dynamic inventory",
        summary="Ansible and Python read Nautobot as the inventory, read-only.",
        facts=["pynautobot and GraphQL", "Runs on the Pi 5"], links=["Nautobot", "Raspberry Pi 5"]),
    "Backups": dict(layer="CI/CD & automation", title="Backups",
        summary="Scheduled on the Pi 5 with a systemd timer.",
        facts=["etcd snapshot", "Kubernetes objects encrypted with age", "Database dumps"],
        links=["Raspberry Pi 5"]),
    "Secrets": dict(layer="CI/CD & automation", title="Secrets",
        summary="HashiCorp Vault on the Pi 5 holds Talos and application secrets.", facts=[],
        links=["Raspberry Pi 5"]),
}

CSS = r"""
:root{--bg:#eef1f5;--panel:#fff;--text:#0f172a;--muted:#475569;--line:#d5dce5;--accent:#2563eb;--btn:#f6f8fb;
--user:#1D4ED8;--tunnel:#C2410C;--mgmt:#526176;--data:#137535;--repl:#9333EA;--hl:#f59e0b}
[data-theme=dark]{--bg:#070d18;--panel:#111a2b;--text:#e5eaf2;--muted:#a9b6c8;--line:#2a3850;--accent:#60a5fa;--btn:#18233a;
--user:#60A5FA;--tunnel:#FB8C3C;--mgmt:#94A3B8;--data:#4ADE80;--repl:#C084FC;--hl:#fbbf24}
*{box-sizing:border-box}html,body,#root{height:100%;margin:0}
body{background:var(--bg);color:var(--text);font:14px/1.45 Inter,'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif}
.app{display:flex;flex-direction:column;height:100%}
.bar{display:flex;flex-wrap:wrap;gap:10px 14px;align-items:center;padding:10px 16px;background:var(--panel);border-bottom:1px solid var(--line)}
.brand{display:flex;flex-direction:column;line-height:1.15;margin-right:6px}.brand span{color:var(--muted);font-size:12px}
button{font:inherit;font-size:13px;color:var(--text);background:var(--btn);border:1px solid var(--line);border-radius:7px;padding:5px 10px;cursor:pointer}
button:hover{border-color:var(--accent)}button:focus-visible,input:focus-visible,[data-node]:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.seg{display:flex}.seg button{border-radius:0}.seg button:first-child{border-radius:7px 0 0 7px}.seg button:last-child{border-radius:0 7px 7px 0;border-left:0}
.seg button.on{background:var(--accent);border-color:var(--accent);color:#fff}
[data-theme=dark] .seg button.on{color:#0b1220}
.filters{display:flex;flex-wrap:wrap;gap:6px}.kind{display:flex;align-items:center;gap:6px;font-size:12px}
.kind.off{opacity:.45;text-decoration:line-through}
.sw{display:inline-block;width:18px;height:0;border-top:3px solid}
.sw-user{border-color:var(--user)}.sw-tunnel{border-color:var(--tunnel)}.sw-mgmt{border-color:var(--mgmt);border-top-style:dashed}
.sw-data{border-color:var(--data)}.sw-repl{border-color:var(--repl);border-top-style:dotted}
.search{position:relative;margin-left:auto}.search input{font:inherit;font-size:13px;width:200px;padding:5px 30px 5px 10px;border-radius:7px;border:1px solid var(--line);background:var(--btn);color:var(--text)}
.search .count{position:absolute;right:9px;top:6px;font-size:12px;color:var(--muted)}
.tools{display:flex;gap:6px}
.body{flex:1;display:flex;min-height:0}
.viewport{flex:1;position:relative;overflow:hidden;cursor:grab;touch-action:none;user-select:none}
.viewport:active{cursor:grabbing}
.stage{position:absolute;left:0;top:0;transform-origin:0 0;box-shadow:0 2px 14px rgba(0,0,0,.18);border-radius:6px;overflow:hidden}
.stage svg{display:block}
.zoom-readout{position:absolute;left:12px;bottom:10px;font-size:12px;color:var(--muted);background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:2px 7px}
[data-node]{cursor:pointer}
[data-node]>rect:first-of-type{transition:stroke-width .12s}
[data-node]:hover>rect:first-of-type{stroke:var(--accent);stroke-width:2.5px}
[data-node].sel>rect:first-of-type{stroke:var(--hl);stroke-width:3.5px}
.searching [data-node]{opacity:.28;transition:opacity .15s}.searching [data-node].match{opacity:1}.searching [data-node].sel{opacity:1}
.searching [data-node].match>rect:first-of-type{stroke:var(--hl);stroke-width:3px}
.hide-user [data-kind=user],.hide-tunnel [data-kind=tunnel],.hide-mgmt [data-kind=mgmt],.hide-data [data-kind=data],.hide-repl [data-kind=repl]{display:none}
.panel{position:relative;width:340px;flex:none;overflow:auto;padding:18px 20px;background:var(--panel);border-left:1px solid var(--line)}
.panel h2{font-size:19px;margin:2px 0 8px}.panel h3{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:18px 0 8px}
.panel p{margin:0 0 10px;color:var(--text)}.panel .layer{font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:var(--accent);font-weight:700}
.facts,.hints,.paths{padding-left:18px;margin:6px 0}.facts li,.hints li,.paths li{margin:5px 0;color:var(--muted)}
.links{display:flex;flex-wrap:wrap;gap:6px}.link{font-size:12px}
.close{position:absolute;right:12px;top:10px;font-size:18px;line-height:1;padding:2px 8px}
kbd{font:12px ui-monospace,Menlo,Consolas,monospace;border:1px solid var(--line);border-radius:4px;padding:0 4px;background:var(--btn)}
.foot{padding:6px 16px;font-size:12px;color:var(--muted);background:var(--panel);border-top:1px solid var(--line)}
@media (max-width:900px){.body{flex-direction:column}.panel{width:auto;height:38%;border-left:0;border-top:1px solid var(--line)}.search{margin-left:0}}
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Homelab - Talos Linux Kubernetes Platform (interactive topology)</title>
<meta name="description" content="Interactive topology of a bare-metal Talos Linux Kubernetes homelab.">
<style>{css}</style>
</head>
<body>
<noscript>This page needs JavaScript. Static diagrams: topology.svg and topology-dark.svg.</noscript>
<div id="root"></div>
<!-- React 18.3.1 and ReactDOM 18.3.1, production builds, MIT License (c) Meta Platforms, Inc. -->
<script>{react}</script>
<script>{reactdom}</script>
<!-- Diagram markup (generated by build_topology.py) and component details -->
<script>window.TOPOLOGY = {data};</script>
<!-- Viewer (source: topology-app.js) -->
<script>{app}</script>
</body>
</html>
"""


def read(p):
    with open(os.path.join(HERE, p), encoding="utf-8") as f:
        return f.read()


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    svgs = {
        "full": {"light": bt.build_full("light"), "dark": bt.build_full("dark")},
        "compact": {"light": bt.build_compact("light"), "dark": bt.build_compact("dark")},
    }
    data = json.dumps({"svgs": svgs, "nodes": NODES}, ensure_ascii=False).replace("</", "<\\/")
    html = TEMPLATE.format(css=CSS.strip(), react=read("vendor/react.production.min.js"),
                           reactdom=read("vendor/react-dom.production.min.js"), data=data,
                           app=read("topology-app.js"))
    path = os.path.join(out, "topology.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", path, len(html), "bytes")


if __name__ == "__main__":
    main()
