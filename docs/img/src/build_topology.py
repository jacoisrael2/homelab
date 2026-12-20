#!/usr/bin/env python3
"""
Homelab topology diagram generator.

Builds four SVG files from one layout description:
  topology.svg               full diagram, light theme (1920x1200)
  topology-dark.svg          full diagram, dark theme  (1920x1200)
  topology-compact.svg       README header, light theme (1200x700)
  topology-compact-dark.svg  README header, dark theme  (1200x700)

Everything is plain SVG (no external fonts, images or scripts) so it renders
the same on GitHub, in browsers and in vector editors.

How to edit
-----------
* Colors live in THEMES (one tone per layer, one color per connection type).
* Coordinates are on an 8 px grid; every block below is commented with the
  zone it draws. Change a label, rerun:  python3 build_topology.py <outdir>
* The script measures every label with the Inter font (if PIL + Inter are
  installed) and prints a warning when a label does not fit its box.
"""
import os
import sys
from xml.sax.saxutils import escape

# --------------------------------------------------------------------------
# Themes
# --------------------------------------------------------------------------
THEMES = {
    "light": {
        "bg": "#F6F8FB", "text": "#0F172A", "muted": "#475569", "faint": "#5B6B80",
        "card": "#FFFFFF", "card_stroke": "#CBD5E1", "chip": "#F1F5F9", "chip_stroke": "#CBD5E1",
        # zones: (fill, stroke, label)
        "z_edge": ("#EEF1FB", "#5B6CC2", "#3F4FA8"),
        "z_lan": ("#EAF6F3", "#2F8F83", "#1F6F65"),
        "z_k8s": ("#EDF2F8", "#3B5B82", "#2C4A6E"),
        "z_plat": ("#E4EAF2", "#7B93B0", "#3B5B82"),
        "z_cicd": ("#FBF4E8", "#B7791F", "#8A5A12"),
        "z_legend": ("#FFFFFF", "#CBD5E1", "#334155"),
        # connection types
        "user": "#1D4ED8", "tunnel": "#C2410C", "mgmt": "#526176", "data": "#137535", "repl": "#9333EA",
        # accents
        "acc_db": "#15803D", "db_fill": "#ECF8EF", "acc_warn": "#B45309", "warn_fill": "#FEF3E2",
        "vip_fill": "#E3EAF4", "icon": "#334155",
    },
    "dark": {
        "bg": "#0B1220", "text": "#E5EAF2", "muted": "#A9B6C8", "faint": "#8EA0B6",
        "card": "#131C2E", "card_stroke": "#2E3B52", "chip": "#1A2539", "chip_stroke": "#34445E",
        "z_edge": ("#121A33", "#7B8CE0", "#A6B3F2"),
        "z_lan": ("#0F2226", "#3FB3A3", "#7FD6CA"),
        "z_k8s": ("#111B2C", "#5E82AD", "#A3BEDF"),
        "z_plat": ("#17233A", "#4E6A8E", "#A3BEDF"),
        "z_cicd": ("#231C10", "#D69E2E", "#F0C36B"),
        "z_legend": ("#131C2E", "#2E3B52", "#CBD5E1"),
        "user": "#60A5FA", "tunnel": "#FB8C3C", "mgmt": "#94A3B8", "data": "#4ADE80", "repl": "#C084FC",
        "acc_db": "#4ADE80", "db_fill": "#10261A", "acc_warn": "#F6AD55", "warn_fill": "#2A1E0E",
        "vip_fill": "#1A2740", "icon": "#C7D2E0",
    },
}

FONT = "Inter, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', 'SFMono-Regular', Menlo, Consolas, 'DejaVu Sans Mono', monospace"

# --------------------------------------------------------------------------
# Text measurement (only used for overflow warnings)
# --------------------------------------------------------------------------
try:
    from PIL import ImageFont
    _FONTS = {}

    def text_width(s, size, weight=400, mono=False):
        key = (size, weight, mono)
        if key not in _FONTS:
            if mono:
                path = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
            else:
                name = {400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold"}[weight]
                path = f"/usr/share/fonts/opentype/inter/Inter-{name}.otf"
            _FONTS[key] = ImageFont.truetype(path, size)
        return _FONTS[key].getlength(s)
except Exception:  # PIL or fonts missing: rough estimate
    def text_width(s, size, weight=400, mono=False):
        return len(s) * size * (0.62 if mono else 0.56)

WARNINGS = []

# --------------------------------------------------------------------------
# Icons: 24x24, stroke-only, drawn with currentColor
# --------------------------------------------------------------------------
ICONS = {
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.2 3.6-6.5 8-6.5s8 2.3 8 6.5"/>',
    "laptop": '<rect x="4" y="5" width="16" height="11" rx="1.5"/><path d="M2 19.5h20"/>',
    "cloud": '<path d="M7 19h10.5a4.5 4.5 0 0 0 .6-8.96A6.5 6.5 0 0 0 5.6 9.3 4.9 4.9 0 0 0 7 19z"/>',
    "router": '<rect x="2.5" y="13" width="19" height="7" rx="2"/><path d="M7 13V7M17 13V7M9.5 5.5a3.5 3.5 0 0 1 5 0"/><circle cx="6.5" cy="16.5" r=".6"/><circle cx="9.5" cy="16.5" r=".6"/>',
    "shield": '<path d="M12 3l7.5 3v5.5c0 4.6-3.1 7.9-7.5 9.5-4.4-1.6-7.5-4.9-7.5-9.5V6z"/><path d="M9 12l2 2 4-4"/>',
    "nas": '<rect x="5" y="2.5" width="14" height="19" rx="2"/><path d="M8.5 7h7M8.5 11h7M8.5 15h7"/><circle cx="15.5" cy="18.3" r=".7"/>',
    "server": '<rect x="3" y="4" width="18" height="7" rx="1.5"/><rect x="3" y="13" width="18" height="7" rx="1.5"/><path d="M11 7.5h6M11 16.5h6"/><circle cx="7" cy="7.5" r=".8"/><circle cx="7" cy="16.5" r=".8"/>',
    "board": '<rect x="2.5" y="5" width="19" height="14" rx="2"/><rect x="9" y="9" width="6" height="6" rx="1"/><path d="M5.5 2.5v2.5M8.5 2.5v2.5M11.5 2.5v2.5M14.5 2.5v2.5M17.5 2.5v2.5"/>',
    "db": '<ellipse cx="12" cy="5" rx="7" ry="2.6"/><path d="M5 5v14c0 1.4 3.1 2.6 7 2.6s7-1.2 7-2.6V5"/><path d="M5 12c0 1.4 3.1 2.6 7 2.6s7-1.2 7-2.6"/>',
    "git": '<circle cx="6" cy="5" r="2.2"/><circle cx="6" cy="19" r="2.2"/><circle cx="18" cy="7" r="2.2"/><path d="M6 7.2v9.6M18 9.2c0 4.5-6 4-11 8.3"/>',
    "play": '<circle cx="12" cy="12" r="9"/><path d="M10 8.3l5.5 3.7-5.5 3.7z"/>',
    "box": '<path d="M12 2.8l8.2 4.6v9.2L12 21.2l-8.2-4.6V7.4z"/><path d="M3.8 7.4L12 12l8.2-4.6M12 12v9.2"/>',
    "sync": '<path d="M4.5 12a7.5 7.5 0 0 1 13-5.1M19.5 12a7.5 7.5 0 0 1-13 5.1"/><path d="M17.8 3v4h-4M6.2 21v-4h4"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/><circle cx="12" cy="16" r="1"/>',
    "archive": '<rect x="3" y="4" width="18" height="5" rx="1"/><path d="M5 9v10.5h14V9M10 13h4"/>',
    "list": '<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1"/><circle cx="4.5" cy="12" r="1"/><circle cx="4.5" cy="18" r="1"/>',
    "hex": '<path d="M12 2.8l8.2 4.6v9.2L12 21.2l-8.2-4.6V7.4z"/><path d="M12 7.5l4 2.25v4.5L12 16.5l-4-2.25v-4.5z"/>',
    "lb": '<circle cx="12" cy="5" r="2.2"/><circle cx="5" cy="19" r="2.2"/><circle cx="12" cy="19" r="2.2"/><circle cx="19" cy="19" r="2.2"/><path d="M12 7.2v9.6M11 7l-5 10M13 7l5 10"/>',
    "ingress": '<path d="M2.5 12h11M10 8l4 4-4 4"/><rect x="15" y="4" width="6.5" height="16" rx="1.5"/>',
    "tunnel": '<path d="M3 19v-7a9 9 0 0 1 18 0v7M7.5 19v-7a4.5 4.5 0 0 1 9 0v7M3 19h18"/>',
    "app": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18"/><circle cx="6" cy="6.5" r=".6"/><circle cx="8.5" cy="6.5" r=".6"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 12.5l9 5 9-5M3 16.5l9 5 9-5"/>',
    "dns": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.8 3 2.8 15 0 18M12 3c-2.8 3-2.8 15 0 18"/>',
    "gauge": '<path d="M4 17a8 8 0 1 1 16 0"/><path d="M12 17l4-5"/>',
    "disk": '<rect x="3" y="6" width="18" height="12" rx="2"/><path d="M7 14h4"/><circle cx="17" cy="12" r="1"/>',
    "anchor": '<circle cx="12" cy="5" r="2"/><path d="M12 7v14M5 13a7 7 0 0 0 14 0M9 10h6"/>',
}


class SVG:
    def __init__(self, w, h, theme, title, desc):
        self.w, self.h, self.t = w, h, THEMES[theme]
        self.theme = theme
        self.parts = []
        self.title, self.desc = title, desc

    # ---------------------------------------------------------------- basics
    def raw(self, s):
        self.parts.append(s)

    def begin(self, node):
        """Open a group for one component; the interactive page uses data-node."""
        self.parts.append(f'<g data-node="{escape(node)}">')

    def end(self):
        self.parts.append('</g>')

    def comment(self, s):
        self.parts.append(f"\n  <!-- {'=' * 6} {s} {'=' * 6} -->")

    def text(self, x, y, s, cls="t", size=12, weight=400, anchor="start", color=None,
             maxw=None, mono=False, ls=None, upper=False, attrs=""):
        if upper:
            s = s.upper()
        w = text_width(s, size, weight, mono) + (ls or 0) * len(s)
        if maxw is not None and w > maxw:
            WARNINGS.append(f"[{self.theme}] text overflow: '{s}' needs {w:.0f}px, box {maxw:.0f}px")
        fill = color or self.t["text"]
        fam = MONO if mono else FONT
        extra = f' letter-spacing="{ls}"' if ls else ""
        self.parts.append(
            f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{extra}{attrs}>{escape(s)}</text>')
        return w

    def rect(self, x, y, w, h, fill, stroke, rx=8, sw=1, dash=None, extra=""):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
                          f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}{extra}/>')

    def icon(self, name, x, y, size=24, color=None, sw=1.6):
        c = color or self.t["icon"]
        self.parts.append(f'<use href="#i-{name}" x="{x}" y="{y}" width="{size}" height="{size}" '
                          f'style="color:{c}" stroke-width="{sw * 24 / size:.2f}"/>')

    # ---------------------------------------------------------------- blocks
    def zone(self, x, y, w, h, key, label, sub=None):
        fill, stroke, lab = self.t[key]
        self.rect(x, y, w, h, fill, stroke, rx=14, sw=1.5)
        lw = self.text(x + 18, y + 26, label, size=13, weight=700, color=lab, ls=1.2, upper=True)
        if sub:
            self.text(x + 18 + lw + 12, y + 26, sub, size=12, color=self.t["muted"])

    def card(self, x, y, w, h, icon, title, lines=(), accent=None, fill=None, title_size=14,
             line_size=11.5, mono_lines=(), icon_size=26, stroke=None, dash=None, sub=None, lines_x=None, node=None):
        t = self.t
        if node is not False:
            self.begin(node or title)
        self.rect(x, y, w, h, fill or t["card"], stroke or t["card_stroke"], rx=8, sw=1.2, dash=dash)
        if accent:
            self.rect(x + 0.6, y + 10, 3, h - 20, accent, "none", rx=1.5, sw=0)
        ix = x + 14
        tx = ix + icon_size + 10 if icon else x + 14
        if icon:
            self.icon(icon, ix, y + 13, icon_size, color=accent or t["icon"])
        maxw = x + w - 10 - tx
        self.text(tx, y + 26, title, size=title_size, weight=600, maxw=maxw)
        yy = y + 26 + 17
        if sub:
            self.text(tx, yy, sub, size=11.5, color=t["muted"], weight=500, maxw=maxw, mono=True)
            yy += 16
        lx = lines_x if lines_x is not None else tx
        if lines_x is not None:
            yy += 6
        for i, ln in enumerate(lines):
            mono = i in mono_lines
            self.text(lx, yy, ln, size=line_size, color=t["muted"], maxw=x + w - 10 - lx, mono=mono)
            yy += line_size + 5
        if node is not False:
            self.end()
        return yy

    def chip(self, x, y, w, h, s, fill=None, stroke=None, color=None, size=10.5, weight=500,
             mono=False, anchor="middle"):
        t = self.t
        self.rect(x, y, w, h, fill or t["chip"], stroke or t["chip_stroke"], rx=h / 2 if h < 26 else 6, sw=1)
        tx = x + w / 2 if anchor == "middle" else x + 9
        self.text(tx, y + h / 2 + size * 0.36, s, size=size, weight=weight, anchor=anchor,
                  color=color or t["text"], maxw=w - 10, mono=mono)

    # ---------------------------------------------------------------- lines
    def line(self, pts, kind, end=True, start=False, width=None, tag=True):
        t = self.t
        col = t[kind]
        sw = width or {"user": 2, "tunnel": 3, "mgmt": 1.6, "data": 2, "repl": 2}[kind]
        dash = {"mgmt": "7 5", "repl": "2 4", "dnsq": "4 4"}.get(kind)
        d = "M" + " L".join(f"{px} {py}" for px, py in pts)
        attrs = f'fill="none" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round"'
        if kind == "repl":
            attrs += ' stroke-linecap="round"'
        if dash:
            attrs += f' stroke-dasharray="{dash}"'
        if end:
            attrs += f' marker-end="url(#m-{kind})"'
        if start:
            attrs += f' marker-start="url(#m-{kind})"'
        tagged = f' data-kind="{kind}"' if tag else ''
        self.raw(f'<path{tagged} d="{d}" {attrs}/>')

    def line_label(self, x, y, s, kind, anchor="start", size=11, bg=None, weight=600):
        t = self.t
        w = text_width(s, size, weight)
        if bg:
            bx = x - 4 if anchor == "start" else (x - w / 2 - 4 if anchor == "middle" else x - w - 4)
            self.rect(round(bx, 1), y - size + 1, round(w + 8, 1), size + 5, bg, "none", rx=3, sw=0)
        self.text(x, y, s, size=size, weight=weight, anchor=anchor, color=t[kind], attrs=f' data-kind="{kind}"')

    # ---------------------------------------------------------------- output
    def render(self):
        t = self.t
        defs = ['<defs>']
        for name, body in ICONS.items():
            defs.append(f'<symbol id="i-{name}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                        f'stroke-linecap="round" stroke-linejoin="round">{body}</symbol>')
        for kind in ("user", "tunnel", "mgmt", "data", "repl"):
            defs.append(f'<marker id="m-{kind}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" '
                        f'markerHeight="7" markerUnits="userSpaceOnUse" orient="auto-start-reverse">'
                        f'<path d="M0 0.8L9.2 5L0 9.2z" fill="{t[kind]}"/></marker>')
        defs.append('</defs>')
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-labelledby="title desc">\n'
                f'  <title id="title">{escape(self.title)}</title>\n'
                f'  <desc id="desc">{escape(self.desc)}</desc>\n  ' + "\n  ".join(defs) + "\n"
                f'  <rect width="{self.w}" height="{self.h}" fill="{t["bg"]}"/>')
        return head + "\n  " + "\n  ".join(self.parts) + "\n</svg>\n"


def themed(theme):
    t = dict(THEMES[theme])
    t["bg_label"] = t["bg"]
    return t


# ==========================================================================
# FULL TOPOLOGY 1920 x 1200
# ==========================================================================
def build_full(theme):
    s = SVG(1920, 1200, theme, "Homelab - Talos Linux Kubernetes Platform",
            "Topology of a bare-metal homelab: Cloudflare Tunnel edge, home LAN with Synology NAS and "
            "a Raspberry Pi 5 management host, a 3-node Talos Linux Kubernetes cluster (Cilium, MetalLB, "
            "Traefik, CloudNativePG) and the CI/CD and automation toolchain.")
    s.t = themed(theme)
    t = s.t

    # ------------------------------------------------------------ header
    s.comment("HEADER")
    s.text(40, 54, "Homelab - Talos Linux Kubernetes Platform", size=30, weight=700)
    s.text(40, 80, "3 bare-metal nodes  ·  Talos Linux  ·  Kubernetes  ·  Cilium eBPF  ·  MetalLB  ·  "
           "Traefik  ·  Cloudflare Tunnel  ·  CloudNativePG  ·  GitOps  ·  VMware ESXi lab", size=14, color=t["muted"])

    # ------------------------------------------------------------ zones
    s.comment("ZONES")
    s.zone(40, 104, 1440, 136, "z_edge", "Internet / Edge")
    s.zone(40, 264, 1440, 888, "z_lan", "Home network", "LAN 192.168.1.0/24")
    s.zone(424, 312, 1040, 824, "z_k8s", "Talos Linux Kubernetes cluster")
    s.zone(1264, 352, 184, 352, "z_plat", "Platform")
    s.zone(1504, 104, 376, 776, "z_cicd", "CI/CD & automation")

    # ------------------------------------------------------------ edge zone
    s.comment("EDGE: users, Cloudflare, Sidero Omni")
    s.card(72, 144, 232, 76, "user", "Public users", ["Web browser, anywhere"], accent=t["user"],
           sub="*.example.com")
    s.card(792, 136, 300, 88, "cloud", "Cloudflare", ["DNS  ·  Tunnel  ·  Access",
                                                       "TLS at the edge, no inbound ports"],
           accent=t["tunnel"], sub="*.example.com")
    s.card(1176, 136, 280, 88, "cloud", "Sidero Omni (SaaS)", ["Remote Talos cluster management",
                                                               "Machine and config lifecycle"],
           accent=t["mgmt"])

    # ------------------------------------------------------------ LAN left column
    s.comment("LAN: router, clients, NAS, Raspberry Pi 5")
    s.card(64, 304, 336, 80, "router", "Home router / gateway", ["Default gateway"],
           accent=t["z_lan"][1], sub="192.168.1.1")
    s.chip(232, 340, 156, 22, "No inbound ports open", fill=t["warn_fill"], stroke=t["acc_warn"],
           color=t["acc_warn"], size=10.5, weight=600)
    s.card(64, 400, 336, 76, "laptop", "LAN clients", ["Browser via MetalLB .110 or NodePort"],
           accent=t["user"], sub="https://*.jaco.lab")
    s.card(64, 504, 336, 104, "nas", "Synology NAS", ["Internal DNS: zone jaco.lab",
                                                      "File storage over NFS"],
           accent=t["z_lan"][1], sub="192.168.1.11")

    # Raspberry Pi 5: management host
    px, py, pw, ph = 64, 640, 336, 264
    s.begin("Raspberry Pi 5")
    s.card(px, py, pw, ph, "board", "Raspberry Pi 5  ·  Management host",
           ["Ubuntu Server  ·  16 GB RAM  ·  256 GB SSD", "Outside the cluster"],
           accent=t["mgmt"], sub="192.168.1.230", node=False)
    s.text(px + 16, py + 104, "Tooling", size=10.5, weight=700, color=t["faint"], ls=0.8, upper=True)
    rows = [["talosctl", "kubectl", "helm", "Flux CLI"], ["Ansible", "Terraform", "Python"],
            ["pynautobot", "HashiCorp Vault (k3s)"]]
    for r, items in enumerate(rows):
        cx, cy = px + 16, py + 112 + r * 28
        for it in items:
            w = text_width(it, 11, 500, True) + 20
            s.chip(cx, cy, w, 22, it, mono=True, size=11)
            cx += w + 8
        if cx - 8 > px + pw - 16:
            WARNINGS.append(f"Pi chip row {r} overflow")
    s.text(px + 16, py + 220, "Scheduled backups (systemd timer)", size=10.5, weight=700, color=t["faint"],
           ls=0.8, upper=True, maxw=pw - 32)
    s.text(px + 16, py + 240, "etcd snapshot  ·  K8s objects (age)  ·  DB dumps", size=11.5, color=t["muted"],
           maxw=pw - 32)
    s.end()

    # ESXi lab server: virtualization host for network and cloud labs (outside the cluster)
    s.comment("LAN: ESXi lab server")
    ex, ey, ew, eh = 64, 920, 336, 200
    s.begin("ESXi lab server")
    s.card(ex, ey, ew, eh, "server", "ESXi lab server", ["Intel Xeon  ·  128 GB RAM",
                                                         "VMware ESXi  ·  network and cloud labs"],
           accent=t["z_lan"][1], node=False)
    s.text(ex + 16, ey + 86, "Virtual machines", size=10.5, weight=700, color=t["faint"], ls=0.8, upper=True)
    for i, (vm, desc) in enumerate([("OpenStack", "private cloud"), ("EVE-NG", "network emulation"),
                                    ("containerlab", "container network labs")]):
        yy = ey + 96 + i * 32
        s.rect(ex + 16, yy, ew - 32, 26, t["chip"], t["chip_stroke"], rx=6, sw=1)
        s.icon("box", ex + 24, yy + 5, 16, color=t["z_lan"][2])
        s.text(ex + 48, yy + 17.5, vm, size=11.5, weight=600, mono=True)
        s.text(ex + ew - 26, yy + 17.5, desc, size=11, color=t["muted"], anchor="end")
    s.end()

    # ------------------------------------------------------------ cluster: networking row
    s.comment("CLUSTER: networking row")
    ny = 360
    s.card(440, ny, 160, 92, "lb", "MetalLB", ["L2 pools:", "LAN .110 to .119", "prod .101 to .109"],
           accent=t["user"], line_size=11)
    s.card(632, ny, 210, 92, "ingress", "Traefik", ["Single ingress, 2 replicas", "LB 192.168.1.110",
                                                     "NodePort 30922 / 30642"],
           accent=t["user"], line_size=11)
    s.card(874, ny, 176, 92, "tunnel", "cloudflared", ["Cloudflare Tunnel", "2 replicas, HTTP/2",
                                                        "Outbound only"],
           accent=t["tunnel"], line_size=11)
    s.card(1082, ny, 166, 92, "hex", "Cilium", ["eBPF CNI", "No kube-proxy",
                                                 "KubePrism :7445"],
           accent=t["z_k8s"][1], line_size=11)

    # ------------------------------------------------------------ cluster: applications row
    s.comment("CLUSTER: applications row")
    ay, aw, ah = 496, 148, 104
    apps = [
        ("Nautobot", ["Network source of truth", "Django · Celery · Redis"]),
        ("finlog", ["FastAPI · React"]),
        ("travel-log", ["FastAPI · Next.js", "PostgreSQL"]),
        ("agente-ntt", ["Collector / server", "Restricted", "NetworkPolicy"]),
        ("Other apps", ["Other self-hosted", "applications"]),
    ]
    for i, (name, lines) in enumerate(apps):
        x = 440 + i * (aw + 17)
        s.card(x, ay, aw, ah, "app", name, lines, accent=t["z_k8s"][1], icon_size=22, title_size=13.5,
               line_size=11, lines_x=x + 14)
    app_cx = [440 + i * (aw + 17) + aw / 2 for i in range(5)]

    # ------------------------------------------------------------ cluster: data row
    s.comment("CLUSTER: PostgreSQL pg-main (CloudNativePG)")
    s.begin("pg-main")
    s.rect(440, 632, 808, 72, t["db_fill"], t["acc_db"], rx=8, sw=1.4)
    s.icon("db", 456, 646, 28, color=t["acc_db"])
    s.text(496, 662, "PostgreSQL  pg-main", size=14, weight=700)
    s.text(496, 680, "CloudNativePG  ·  1 primary + 2 replicas", size=11.5, color=t["muted"])
    s.text(496, 695, "Pod anti-affinity by hostname (one instance per node)", size=11, color=t["muted"])
    s.text(906, 662, "Services", size=10.5, weight=700, color=t["faint"], ls=0.8, upper=True)
    for i, (nm, d) in enumerate([("pg-main-rw", "read-write"), ("pg-main-ro", "read-only"),
                                 ("pg-main-r", "any instance")]):
        cx = 906 + i * 112
        s.chip(cx, 670, 104, 22, nm, mono=True, size=10.5, stroke=t["acc_db"])
    s.end()
    # Platform column cards
    s.comment("CLUSTER: platform services column")
    plat = [
        ("dns", "CoreDNS", "Cluster DNS"),
        ("gauge", "metrics-server", "Resource metrics"),
        ("sync", "Flux CD", "flux-system"),
        ("sync", "Argo CD", "argocd"),
        ("disk", "local-path", "Node-pinned volumes"),
        ("db", "CloudNativePG", "Postgres operator"),
    ]
    for i, (ic, nm, sub) in enumerate(plat):
        y = 384 + i * 52
        s.begin(nm)
        s.rect(1276, y, 160, 46, t["card"], t["card_stroke"], rx=6, sw=1)
        s.icon(ic, 1286, y + 12, 20, color=t["z_plat"][2])
        s.text(1314, y + 20, nm, size=12, weight=600, maxw=118)
        s.text(1314, y + 36, sub, size=10.5, color=t["muted"], maxw=118)
        s.end()
    flux_y = 384 + 2 * 52 + 23
    cnpg_y = 384 + 5 * 52 + 23

    # ------------------------------------------------------------ VIP bar + nodes + Talos API bar
    s.comment("CLUSTER: control-plane VIP")
    s.begin("vip")
    s.rect(440, 720, 808, 36, t["vip_fill"], t["z_k8s"][1], rx=6, sw=1.2, dash="5 3")
    s.icon("anchor", 452, 728, 20, color=t["z_k8s"][2])
    s.text(480, 743, "Control-plane VIP", size=12.5, weight=700, color=t["z_k8s"][2])
    s.text(602, 743, "192.168.1.240:6443", size=12.5, weight=600, mono=True)
    s.text(1236, 743, "kube-apiserver  ·  shared by the 3 nodes, one holder at a time", size=11,
           color=t["muted"], anchor="end")
    s.end()

    s.comment("CLUSTER: physical nodes (chassis)")
    nodes = [
        ("talos-01", "192.168.1.241", "Lenovo ThinkCentre M900", "Intel Core i5  ·  32 GB RAM", "primary"),
        ("talos-02", "192.168.1.242", "HP EliteDesk 800", "Intel Core i5  ·  8 GB RAM", "replica"),
        ("talos-03", "192.168.1.243", "Lenovo ThinkPad T470", "Intel Core i5  ·  8 GB RAM", "replica"),
    ]
    nw, ngap, ny0, nh = 256, 20, 772, 288
    pg_rows = {}
    for i, (name, ip, hw1, hw2, role) in enumerate(nodes):
        x = 440 + i * (nw + ngap)
        s.begin(name)
        s.rect(x, ny0, nw, nh, t["card"], t["z_k8s"][1], rx=8, sw=1.4)
        # chassis header strip
        s.rect(x + 1, ny0 + 1, nw - 2, 34, t["vip_fill"], "none", rx=7, sw=0)
        s.rect(x + 1, ny0 + 20, nw - 2, 15, t["vip_fill"], "none", rx=0, sw=0)
        s.icon("server", x + 10, ny0 + 7, 22, color=t["z_k8s"][2])
        s.text(x + 40, ny0 + 23, name, size=15, weight=700)
        s.text(x + nw - 12, ny0 + 23, ip, size=12, weight=600, mono=True, anchor="end")
        s.text(x + 14, ny0 + 56, hw1, size=12, weight=600, maxw=nw - 28)
        s.text(x + 14, ny0 + 73, hw2, size=11.5, color=t["muted"], maxw=nw - 28)
        # roles
        cx = x + 14
        for r in ("control plane", "etcd", "workloads"):
            w = text_width(r, 10.5, 600) + 18
            s.chip(cx, ny0 + 84, w, 20, r, size=10.5, weight=600, fill=t["vip_fill"],
                   stroke=t["z_k8s"][1], color=t["z_k8s"][2])
            cx += w + 6
        s.text(x + 14, ny0 + 124, "Key pods", size=10, weight=700, color=t["faint"], ls=0.8, upper=True)
        cw = (nw - 28 - 8) / 2
        for j, (a, b) in enumerate([("etcd", "kube-apiserver"), ("cilium-agent", "metallb-speaker")]):
            yy = ny0 + 132 + j * 28
            s.chip(x + 14, yy, cw, 22, a, mono=True, size=10.5)
            s.chip(x + 22 + cw, yy, cw, 22, b, mono=True, size=10.5)
        s.chip(x + 14, ny0 + 188, nw - 28, 22, "app pods (scheduled by Kubernetes)", size=10.5)
        # pg-main instance(s): talos-01 primary is tall, replicas sit on separate rows
        if role == "primary":
            y0, hgt = ny0 + 220, 54
        elif name == "talos-02":
            y0, hgt = ny0 + 220, 24
        else:
            y0, hgt = ny0 + 250, 24
        s.rect(x + 14, y0, nw - 28, hgt, t["db_fill"], t["acc_db"], rx=6, sw=1.2)
        s.icon("db", x + 22, y0 + (hgt - 16) / 2, 16, color=t["acc_db"])
        lbl = "pg-main  ·  primary" if role == "primary" else "pg-main  ·  replica  ·  local-path PV"
        s.text(x + 44, y0 + (17 if role == "primary" else 16), lbl, size=11.5 if role == "primary" else 11,
               weight=700 if role == "primary" else 600, color=t["text"], maxw=nw - 60)
        if role == "primary":
            s.text(x + 44, y0 + 33, "local-path PV (node-pinned)", size=11, color=t["muted"])
            s.text(x + 44, y0 + 48, "Served by pg-main-rw", size=11, color=t["muted"])
        pg_rows[name] = (x, y0, hgt)
        s.end()

    # replication lines: primary -> each replica (no crossings: two separate rows)
    s.comment("REPLICATION: primary -> replicas")
    x1 = 440 + nw - 14
    s.line([(x1, ny0 + 232), (440 + nw + ngap + 14, ny0 + 232)], "repl")
    s.line([(x1, ny0 + 262), (440 + 2 * (nw + ngap) + 14, ny0 + 262)], "repl")
    s.line_label(440 + nw + ngap + 128, ny0 + 258, "streaming replication", "repl", anchor="middle",
                 size=10.5, bg=t["card"])

    s.comment("CLUSTER: Talos API on every node")
    s.begin("talos-api")
    s.rect(440, 1076, 808, 32, t["vip_fill"], t["z_k8s"][1], rx=6, sw=1.2, dash="5 3")
    s.icon("shield", 452, 1082, 20, color=t["z_k8s"][2])
    s.text(480, 1097, "Talos API (apid)", size=12.5, weight=700, color=t["z_k8s"][2])
    s.text(590, 1097, ":50000", size=12.5, weight=600, mono=True)
    s.text(1236, 1097, "on every node  ·  immutable OS, API-only management, no SSH", size=11,
           color=t["muted"], anchor="end")
    s.end()

    # ------------------------------------------------------------ CI/CD lane
    s.comment("CI/CD & AUTOMATION lane")
    lx, lw = 1520, 328
    s.card(lx, 144, lw, 60, "git", "GitHub", ["Repository: homelab (manifests, IaC)"], accent=t["z_cicd"][1])
    s.card(lx, 232, lw, 60, "play", "GitHub Actions", ["Build and push container images"],
           accent=t["z_cicd"][1])
    s.card(lx, 320, lw, 60, "box", "GHCR", ["GitHub Container Registry"], accent=t["z_cicd"][1])
    s.line([(lx + 40, 204), (lx + 40, 232)], "mgmt")
    s.line([(lx + 40, 292), (lx + 40, 320)], "mgmt")
    # GitOps
    s.card(lx, 424, lw, 124, "sync", "GitOps", ["Flux CD: bootstrapped from the repo",
                                                 "Argo CD: installed",
                                                 "Apps today: kustomize / kubectl apply",
                                                 "Source of truth: Git"],
           accent=t["z_cicd"][1])
    # GitHub -> GitOps along the lane's right edge
    s.line([(lx + lw, 174), (lx + lw + 16, 174), (lx + lw + 16, 470), (lx + lw, 470)], "mgmt")
    s.card(lx, 572, lw, 76, "list", "Inventory", ["Ansible + Python (pynautobot / GraphQL)",
                                                   "Nautobot as dynamic inventory, read-only"],
           accent=t["z_cicd"][1])
    s.card(lx, 664, lw, 92, "archive", "Backups", ["etcd snapshot + Kubernetes objects",
                                                    "encrypted with age + database dumps",
                                                    "Scheduled on the Pi 5 (systemd timer)"],
           accent=t["z_cicd"][1])
    s.card(lx, 772, lw, 76, "lock", "Secrets", ["HashiCorp Vault on the Pi 5",
                                                 "Talos and application secrets"],
           accent=t["z_cicd"][1])

    # ------------------------------------------------------------ legend
    s.comment("LEGEND")
    s.zone(1504, 904, 376, 248, "z_legend", "Legend")
    items = [("user", "User traffic"), ("tunnel", "Public traffic via Cloudflare Tunnel"),
             ("mgmt", "Management / API"), ("data", "Data (database connections)"),
             ("repl", "Replication")]
    for i, (k, lab) in enumerate(items):
        y = 952 + i * 26
        s.line([(1524, y), (1584, y)], k, tag=False)
        s.text(1600, y + 4, lab, size=12, maxw=260)
    zy = 1094
    zx = 1524
    for key, lab in (("z_edge", "Edge"), ("z_lan", "LAN"), ("z_k8s", "Cluster"), ("z_cicd", "CI/CD")):
        f, st, _ = t[key]
        s.rect(zx, zy, 18, 14, f, st, rx=3, sw=1.4)
        w = s.text(zx + 24, zy + 11.5, lab, size=11.5, color=t["muted"])
        zx += 24 + w + 18
    s.text(1524, 1132, "Dashed outline: shared virtual endpoint", size=11, color=t["muted"])

    # ------------------------------------------------------------ connections
    s.comment("CONNECTIONS")
    # Public users -> Cloudflare (HTTPS)
    s.line([(304, 182), (792, 182)], "user")
    s.line_label(548, 174, "HTTPS  ·  *.example.com", "user", anchor="middle")
    # Cloudflare <-> cloudflared (tunnel is dialed outbound from the cluster)
    s.line([(962, 360), (962, 224)], "tunnel", start=True)
    s.line_label(950, 284, "Cloudflare Tunnel  ·  outbound-only connection  ·  HTTP/2", "tunnel", anchor="end")
    # cloudflared -> Traefik
    s.line([(874, 406), (842, 406)], "tunnel")
    # Router WAN uplink
    s.line([(368, 304), (368, 240)], "mgmt", end=False)
    s.text(358, 258, "WAN uplink", size=11, color=t["faint"], anchor="end")
    # LAN client -> MetalLB (blue)
    s.line([(400, 426), (440, 426)], "user")
    # MetalLB -> Traefik
    s.line([(600, 406), (632, 406)], "user")
    # LAN client -> NAS DNS lookup
    s.line([(232, 476), (232, 504)], "user")
    s.text(242, 494, "DNS lookup", size=11, weight=600, color=t["user"])
    # Traefik -> Services -> Pods bus
    bus_y = 474
    s.line([(737, 452), (737, bus_y)], "user", end=False)
    s.line([(app_cx[0], bus_y), (app_cx[-1], bus_y)], "user", end=False)
    for cxp in app_cx:
        s.line([(cxp, bus_y), (cxp, ay)], "user")
    s.line_label(1100, 470, "Services  →  Pods", "user", anchor="middle", size=10.5)
    # Apps -> pg-main (data)
    for cxp in app_cx[:3]:
        s.line([(cxp, ay + ah), (cxp, 632)], "data")
    s.line_label(app_cx[3] - 60, 622, "SQL via pg-main-rw / -ro", "data", anchor="start", size=10.5)
    # CNPG operator -> pg-main
    s.line([(1276, cnpg_y), (1248, cnpg_y)], "mgmt")
    # Pi -> VIP (kube-apiserver)
    s.line([(400, 738), (440, 738)], "mgmt")
    # Pi -> Talos API
    s.line([(400, 880), (416, 880), (416, 1092), (440, 1092)], "mgmt")
    # Pi -> Nautobot (read-only inventory), routed through the LAN/cluster gutter
    s.line([(400, 664), (412, 664), (412, 556), (440, 556)], "mgmt")
    # Omni -> cluster (SideroLink)
    s.line([(1316, 224), (1316, 312)], "mgmt")
    s.line_label(1306, 290, "SideroLink (WireGuard, outbound)", "mgmt", anchor="end")
    # GHCR -> cluster (image pulls)
    s.line([(1520, 336), (1464, 336)], "mgmt")
    s.text(1456, 330, "image pulls", size=10.5, weight=600, color=t["mgmt"], anchor="end")
    # GitOps -> Flux CD
    s.line([(1520, flux_y), (1436, flux_y)], "mgmt")

    # ------------------------------------------------------------ footer
    s.comment("FOOTER")
    s.text(40, 1182, "Bare-metal, production-style", size=13, weight=600, color=t["muted"])
    s.text(1880, 1182, "Private RFC 1918 addresses shown as labels  ·  public hostnames anonymized",
           size=12, color=t["faint"], anchor="end")
    return s.render()


# ==========================================================================
# COMPACT TOPOLOGY 1200 x 700
# ==========================================================================
def build_compact(theme):
    s = SVG(1200, 700, theme, "Homelab - Talos Linux Kubernetes Platform (overview)",
            "Overview: Internet users reach apps through Cloudflare Tunnel and Traefik on a 3-node Talos "
            "Linux Kubernetes cluster backed by PostgreSQL (CloudNativePG); a Raspberry Pi 5 manages it.")
    s.t = themed(theme)
    t = s.t
    s.comment("HEADER")
    s.text(32, 46, "Homelab - Talos Linux Kubernetes Platform", size=24, weight=700)
    s.text(32, 70, "Bare-metal, production-style  ·  3 nodes  ·  Cloudflare Tunnel  ·  Traefik  ·  "
           "CloudNativePG", size=13, color=t["muted"])

    s.comment("ZONES")
    s.zone(32, 96, 1136, 112, "z_edge", "Internet / Edge")
    s.zone(32, 228, 1136, 440, "z_lan", "Home network", "LAN 192.168.1.0/24")
    s.zone(320, 268, 832, 384, "z_k8s", "Talos Linux Kubernetes cluster")

    s.comment("EDGE")
    s.card(56, 128, 220, 64, "user", "Public users", [], accent=t["user"], sub="*.example.com")
    s.card(456, 128, 260, 64, "cloud", "Cloudflare", ["DNS  ·  Tunnel  ·  Access"], accent=t["tunnel"])

    s.comment("FLOW ROW: cloudflared -> Traefik -> apps -> PostgreSQL")
    fy = 312
    s.card(336, fy, 168, 84, "tunnel", "cloudflared", ["2 replicas, HTTP/2", "Outbound only"],
           accent=t["tunnel"], line_size=11)
    s.card(536, fy, 168, 84, "ingress", "Traefik", ["Ingress, 2 replicas", "LB 192.168.1.110"],
           accent=t["user"], line_size=11)
    s.card(736, fy, 184, 84, "app", "Apps", ["Nautobot  ·  finlog", "travel-log  ·  more"],
           accent=t["z_k8s"][1], line_size=11)
    s.begin("pg-main")
    s.rect(952, fy, 184, 84, t["db_fill"], t["acc_db"], rx=8, sw=1.4)
    s.icon("db", 966, fy + 13, 26, color=t["acc_db"])
    s.text(1002, fy + 26, "PostgreSQL", size=14, weight=600)
    s.text(1002, fy + 43, "pg-main", size=11.5, weight=500, mono=True, color=t["muted"])
    s.text(1002, fy + 59, "CloudNativePG", size=11, color=t["muted"])
    s.text(1002, fy + 75, "1 primary + 2 replicas", size=11, color=t["muted"])
    s.end()

    s.comment("NODES")
    nodes = [("talos-01", "192.168.1.241", "M900 · i5 · 32 GB", "pg primary"),
             ("talos-02", "192.168.1.242", "EliteDesk · i5 · 8 GB", "pg replica"),
             ("talos-03", "192.168.1.243", "T470 · i5 · 8 GB", "pg replica")]
    s.begin("vip")
    s.rect(336, 436, 800, 30, t["vip_fill"], t["z_k8s"][1], rx=6, sw=1.2, dash="5 3")
    s.text(350, 456, "Control-plane VIP", size=12, weight=700, color=t["z_k8s"][2])
    s.text(466, 456, "192.168.1.240:6443", size=12, weight=600, mono=True)
    s.text(1124, 456, "etcd x3  ·  all nodes run control plane + workloads", size=11, color=t["muted"],
           anchor="end")
    s.end()
    nw = 256
    for i, (nm, ip, hw, pg) in enumerate(nodes):
        x = 336 + i * (nw + 16)
        s.begin(nm)
        s.rect(x, 480, nw, 152, t["card"], t["z_k8s"][1], rx=8, sw=1.4)
        s.rect(x + 1, 481, nw - 2, 32, t["vip_fill"], "none", rx=7, sw=0)
        s.rect(x + 1, 500, nw - 2, 13, t["vip_fill"], "none", rx=0, sw=0)
        s.icon("server", x + 10, 486, 20, color=t["z_k8s"][2])
        s.text(x + 38, 502, nm, size=14, weight=700)
        s.text(x + nw - 12, 502, ip, size=11.5, weight=600, mono=True, anchor="end")
        s.text(x + 14, 534, hw, size=11.5, color=t["muted"])
        s.chip(x + 14, 546, (nw - 36) / 2, 22, "etcd", mono=True)
        s.chip(x + 22 + (nw - 36) / 2, 546, (nw - 36) / 2, 22, "cilium-agent", mono=True)
        s.chip(x + 14, 576, nw - 28, 22, "app pods", size=10.5)
        s.rect(x + 14, 604, nw - 28, 20, t["db_fill"], t["acc_db"], rx=10, sw=1.2)
        s.text(x + nw / 2, 618, "pg-main  ·  " + pg.split()[1], size=10.5, weight=700, anchor="middle")
        s.end()

    s.comment("PI 5: management host")
    s.begin("Raspberry Pi 5")
    s.card(48, 268, 248, 272, "board", "Raspberry Pi 5", ["Management host", "Ubuntu Server  ·  16 GB RAM"],
           accent=t["mgmt"], sub="192.168.1.230", line_size=11.5, node=False)
    cx, cy = 62, 358
    for it in ["talosctl", "kubectl", "helm", "Flux CLI", "Ansible", "Terraform", "Python", "Vault"]:
        w = text_width(it, 11, 500, True) + 20
        if cx + w > 282:
            cx, cy = 62, cy + 28
        s.chip(cx, cy, w, 22, it, mono=True, size=11)
        cx += w + 8
    s.text(282, 456, "kube-apiserver", size=11, weight=600, color=t["mgmt"], anchor="end")
    s.text(282, 471, "via VIP :6443", size=11, color=t["muted"], anchor="end")
    s.text(282, 506, "Talos API", size=11, weight=600, color=t["mgmt"], anchor="end")
    s.text(282, 521, ":50000 on each node", size=11, color=t["muted"], anchor="end")
    s.end()

    s.comment("ESXi lab server")
    s.card(48, 556, 248, 96, "server", "ESXi lab server", ["Intel Xeon  ·  128 GB RAM",
                                                           "VMs: OpenStack, EVE-NG,", "containerlab"],
           accent=t["z_lan"][1], line_size=11)

    s.comment("CONNECTIONS")
    s.line([(276, 160), (456, 160)], "user")
    s.line_label(366, 152, "HTTPS", "user", anchor="middle")
    s.line([(586, 312), (586, 192)], "tunnel", start=True)
    s.line_label(598, 252, "Cloudflare Tunnel (outbound-only)", "tunnel")
    s.line([(504, 354), (536, 354)], "tunnel")
    s.line([(704, 354), (736, 354)], "user")
    s.line([(920, 354), (952, 354)], "data")
    s.line([(296, 451), (336, 451)], "mgmt")
    s.line([(296, 512), (336, 512)], "mgmt")
    # legend strip
    lx = 664
    for k, lab in (("user", "User"), ("tunnel", "Tunnel"), ("data", "Data"), ("mgmt", "Management")):
        s.line([(lx, 686), (lx + 28, 686)], k, tag=False)
        w = s.text(lx + 36, 690, lab, size=11.5, color=t["muted"])
        lx += 36 + w + 22
    return s.render()


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    files = {
        "topology.svg": build_full("light"),
        "topology-dark.svg": build_full("dark"),
        "topology-compact.svg": build_compact("light"),
        "topology-compact-dark.svg": build_compact("dark"),
    }
    for name, svg in files.items():
        with open(os.path.join(out, name), "w", encoding="utf-8") as f:
            f.write(svg)
        print("wrote", name, len(svg), "bytes")
    for w in WARNINGS:
        print("WARNING", w)


if __name__ == "__main__":
    main()
