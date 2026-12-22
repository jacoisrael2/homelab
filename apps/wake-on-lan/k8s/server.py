"""Tiny Wake-on-LAN gateway.

GET /        status page (TCP reachability of the target) with a power-on button
POST /wake   sends a magic packet (same-origin only) and redirects to the status page
GET /status  JSON, for monitors
"""
import json, os, socket, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MAC = os.environ["WOL_MAC"].replace("-", ":").lower()
HOST = os.environ["WOL_HOST"]
BCAST = os.environ.get("WOL_BROADCAST", "255.255.255.255")
CHECK_PORT = int(os.environ.get("WOL_CHECK_PORT", "443"))
NAME = os.environ.get("WOL_NAME", "Server")
COOLDOWN = 15
ALLOWED_HOSTS = {h.strip() for h in os.environ.get("WOL_ALLOWED_HOSTS", "wol.jaco.lab").split(",")}
last_sent = 0.0


def is_up():
    try:
        with socket.create_connection((HOST, CHECK_PORT), timeout=1.0):
            return True
    except OSError:
        return False


def default_iface():
    with open("/proc/net/route") as f:
        for line in f.readlines()[1:]:
            parts = line.split()
            if parts[1] == "00000000":
                return parts[0]
    return None


def send_raw(raw, packet):
    """Magic packet as a bare Ethernet frame (EtherType 0x0842), as NAS tools send it.
    Some NICs only wake on this form. Sent to broadcast and to the target MAC."""
    iface = os.environ.get("WOL_IFACE") or default_iface()
    if not iface:
        return
    with open(f"/sys/class/net/{iface}/address") as f:
        src = bytes.fromhex(f.read().strip().replace(":", ""))
    with socket.socket(socket.AF_PACKET, socket.SOCK_RAW) as s:
        s.bind((iface, 0))
        for dst in (b"\xff" * 6, raw):
            s.send(dst + src + b"\x08\x42" + packet)


def send_magic():
    raw = bytes.fromhex(MAC.replace(":", ""))
    packet = b"\xff" * 6 + raw * 16
    try:
        send_raw(raw, packet)
    except OSError as e:
        print("raw frame failed:", e, flush=True)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        for port in (9, 7):
            s.sendto(packet, (BCAST, port))


PAGE = """<!doctype html><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>{name}</title>{refresh}
<style>body{{font:16px system-ui;background:#0f172a;color:#e2e8f0;display:grid;place-items:center;height:100vh;margin:0}}
.c{{text-align:center}}.d{{width:14px;height:14px;border-radius:50%;display:inline-block;background:{color};margin-right:8px}}
.b{{display:inline-block;margin-top:18px;padding:12px 28px;border-radius:8px;background:#2563eb;color:#fff;border:0;font:inherit;font-weight:600;cursor:pointer}}
small{{display:block;margin-top:14px;opacity:.7}}</style>
<div class=c><h2>{name}</h2><p><span class=d></span>{state}</p>{action}<small>{note}</small></div>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def reply(self, code, body, ctype="text/html; charset=utf-8", extra=None):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        global last_sent
        host = (self.headers.get("Host") or "").split(":")[0]
        origin = self.headers.get("Origin")
        site = self.headers.get("Sec-Fetch-Site", "same-origin")
        if host not in ALLOWED_HOSTS or site not in ("same-origin", "none") or (
                origin and origin.split("://", 1)[-1] != self.headers.get("Host")):
            return self.reply(403, "forbidden", "text/plain")
        if self.path.split("?")[0] != "/wake":
            return self.reply(404, "not found", "text/plain")
        if not is_up() and time.time() - last_sent > COOLDOWN:
            send_magic()
            last_sent = time.time()
        return self.reply(303, "", extra={"Location": "/?sent=1"})

    def do_GET(self):
        global last_sent
        path = self.path.split("?")[0]
        if path == "/healthz":
            return self.reply(200, "ok", "text/plain")
        if path == "/status":
            return self.reply(200, json.dumps({"up": is_up()}), "application/json")
        if path == "/":
            up = is_up()
            sent = "sent=1" in self.path and time.time() - last_sent < 300
            if up:
                args = ("online", "#22c55e", "", "", "")
            elif sent:
                args = ("starting, this takes a few minutes", "#f59e0b", "", "Magic packet sent",
                        '<meta http-equiv=refresh content=10>')
            else:
                args = ("offline", "#ef4444", '<form method=post action=/wake><button class=b>Power on</button></form>', "", "")
            state, color, action, note, refresh = args
            return self.reply(200, PAGE.format(name=NAME, state=state, color=color,
                                               action=action, note=note, refresh=refresh))
        self.reply(404, "not found", "text/plain")


ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", "8765"))), H).serve_forever()
