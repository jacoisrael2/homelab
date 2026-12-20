/*
 * Interactive homelab topology viewer.
 *
 * Plain React 18 (no JSX, no build step): `h` is React.createElement.
 * Data comes from window.TOPOLOGY, injected by build_interactive.py:
 *   TOPOLOGY.svgs.full.light / .full.dark / .compact.light / .compact.dark
 *       inline SVG markup produced by build_topology.py. Every component is a
 *       <g data-node="..."> and every connection has data-kind="user|tunnel|mgmt|data|repl".
 *   TOPOLOGY.nodes   details shown in the side panel, keyed by data-node.
 *
 * Interactions: drag to pan, wheel or +/- to zoom, 0 to fit, click a component
 * for details, Esc to close, filter connection types, search components.
 */
(function () {
  "use strict";
  const h = React.createElement;
  const { useState, useEffect, useRef, useCallback, useMemo } = React;
  const DATA = window.TOPOLOGY;

  const KINDS = [
    { id: "user", label: "User traffic" },
    { id: "tunnel", label: "Cloudflare Tunnel" },
    { id: "mgmt", label: "Management / API" },
    { id: "data", label: "Data" },
    { id: "repl", label: "Replication" },
    { id: "lab", label: "Lab trunk" },
  ];
  const VIEWS = DATA.views;  // [{id, label, w, h, file}]
  const viewById = (id) => VIEWS.find((v) => v.id === id) || VIEWS[0];
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

  function initialTheme() {
    const saved = localStorage.getItem("topology-theme");
    if (saved === "light" || saved === "dark") return saved;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  // ------------------------------------------------------------------ Canvas
  function Canvas({ svg, size, hidden, selected, query, onSelect, view, apiRef }) {
    const vp = useRef(null);
    const [tf, setTf] = useState({ x: 0, y: 0, k: 1 });
    const drag = useRef(null);

    const fit = useCallback(() => {
      const el = vp.current;
      if (!el) return;
      const r = el.getBoundingClientRect();
      const k = Math.min(r.width / size[0], r.height / size[1]) * 0.97;
      setTf({ k, x: (r.width - size[0] * k) / 2, y: (r.height - size[1] * k) / 2 });
    }, [size]);

    const zoomAt = useCallback((factor, cx, cy) => {
      setTf((t) => {
        const r = vp.current.getBoundingClientRect();
        if (cx === undefined) { cx = r.width / 2; cy = r.height / 2; }
        const k = clamp(t.k * factor, 0.2, 6);
        const f = k / t.k;
        return { k, x: cx - (cx - t.x) * f, y: cy - (cy - t.y) * f };
      });
    }, []);

    // expose zoom controls to the toolbar
    useEffect(() => { apiRef.current = { fit, zoomIn: () => zoomAt(1.25), zoomOut: () => zoomAt(0.8) }; },
      [fit, zoomAt, apiRef]);
    useEffect(() => { fit(); }, [fit, view]);
    useEffect(() => {
      const onResize = () => fit();
      window.addEventListener("resize", onResize);
      return () => window.removeEventListener("resize", onResize);
    }, [fit]);

    // wheel zoom around the cursor (non-passive so the page does not scroll)
    useEffect(() => {
      const el = vp.current;
      const onWheel = (e) => {
        e.preventDefault();
        const r = el.getBoundingClientRect();
        zoomAt(Math.exp(-e.deltaY * 0.0015), e.clientX - r.left, e.clientY - r.top);
      };
      el.addEventListener("wheel", onWheel, { passive: false });
      return () => el.removeEventListener("wheel", onWheel);
    }, [zoomAt]);

    // reflect selection and search on the SVG groups
    useEffect(() => {
      const root = vp.current;
      const q = query.trim().toLowerCase();
      root.querySelectorAll("[data-node]").forEach((g) => {
        const id = g.getAttribute("data-node");
        const info = DATA.nodes[id] || {};
        const hay = (id + " " + (info.title || "") + " " + (info.summary || "") + " " +
          (info.facts || []).join(" ")).toLowerCase();
        g.classList.toggle("sel", id === selected);
        g.classList.toggle("match", q !== "" && hay.includes(q));
        g.setAttribute("role", "button");
        g.setAttribute("tabindex", "0");
        g.setAttribute("aria-label", info.title || id);
      });
    }, [svg, selected, query]);

    const onPointerDown = (e) => {
      if (e.button !== 0) return;
      drag.current = { sx: e.clientX, sy: e.clientY, x: tf.x, y: tf.y, moved: false, target: e.target };
      vp.current.setPointerCapture(e.pointerId);
    };
    const onPointerMove = (e) => {
      const d = drag.current;
      if (!d) return;
      const dx = e.clientX - d.sx, dy = e.clientY - d.sy;
      if (Math.abs(dx) + Math.abs(dy) > 4) d.moved = true;
      if (d.moved) setTf((t) => ({ ...t, x: d.x + dx, y: d.y + dy }));
    };
    const onPointerUp = () => {
      const d = drag.current;
      drag.current = null;
      if (d && !d.moved) {
        const g = d.target.closest && d.target.closest("[data-node]");
        onSelect(g ? g.getAttribute("data-node") : null);
      }
    };
    const onKeyDown = (e) => {
      if (e.key === "Enter" || e.key === " ") {
        const g = e.target.closest && e.target.closest("[data-node]");
        if (g) { e.preventDefault(); onSelect(g.getAttribute("data-node")); }
      }
    };

    const cls = ["viewport", query.trim() ? "searching" : ""]
      .concat(KINDS.filter((k) => hidden.has(k.id)).map((k) => "hide-" + k.id)).join(" ");
    return h("div", {
      ref: vp, className: cls, onPointerDown, onPointerMove, onPointerUp, onPointerCancel: onPointerUp, onKeyDown,
    },
      h("div", {
        className: "stage",
        style: { width: size[0], height: size[1], transform: `translate(${tf.x}px, ${tf.y}px) scale(${tf.k})` },
        dangerouslySetInnerHTML: { __html: svg },
      }),
      h("div", { className: "zoom-readout" }, Math.round(tf.k * 100) + "%"));
  }

  // ------------------------------------------------------------------ Panel
  function Panel({ id, onSelect, onClose }) {
    if (!id) {
      return h("aside", { className: "panel" },
        h("h2", null, "Explore the topology"),
        h("p", null, "Click any component to see what it does, how it is configured and what it connects to."),
        h("ul", { className: "hints" },
          h("li", null, h("b", null, "Drag"), " to pan, ", h("b", null, "scroll"), " or ", h("kbd", null, "+"), " ", h("kbd", null, "-"), " to zoom, ", h("kbd", null, "0"), " to fit."),
          h("li", null, "Toggle connection types to follow one flow at a time."),
          h("li", null, "Search highlights matching components (try ", h("i", null, "postgres"), " or ", h("i", null, "192.168.1.110"), ").")),
        h("h3", null, "Request paths"),
        h("ol", { className: "paths" },
          h("li", null, "Public: browser → Cloudflare → tunnel → cloudflared → Traefik → Service → Pod"),
          h("li", null, "LAN: browser → Synology DNS (*.jaco.lab) → MetalLB .110 or NodePort → Traefik → Service → Pod"),
          h("li", null, "Admin: Pi 5 → VIP :6443 (Kubernetes) and :50000 on each node (Talos)")),
        h("h3", null, "Views"),
        h("p", null, "Full topology, a README overview, the network automation workflow and the ESXi lab server."));
    }
    const n = DATA.nodes[id] || { title: id, summary: "" };
    return h("aside", { className: "panel" },
      h("button", { className: "close", onClick: onClose, "aria-label": "Close details" }, "×"),
      h("div", { className: "layer" }, n.layer || ""),
      h("h2", null, n.title || id),
      n.summary && h("p", null, n.summary),
      n.facts && n.facts.length > 0 && h("ul", { className: "facts" }, n.facts.map((f, i) => h("li", { key: i }, f))),
      n.links && n.links.length > 0 && h("div", null,
        h("h3", null, "Connected to"),
        h("div", { className: "links" }, n.links.map((l) =>
          h("button", { key: l, className: "link", onClick: () => onSelect(l) },
            (DATA.nodes[l] && DATA.nodes[l].title) || l)))));
  }

  // ------------------------------------------------------------------ App
  function App() {
    const [theme, setTheme] = useState(initialTheme);
    const [view, setView] = useState("full");
    const [hidden, setHidden] = useState(() => new Set());
    const [selected, setSelected] = useState(null);
    const [query, setQuery] = useState("");
    const api = useRef({});

    useEffect(() => {
      document.documentElement.dataset.theme = theme;
      localStorage.setItem("topology-theme", theme);
    }, [theme]);

    useEffect(() => {
      const onKey = (e) => {
        if (e.target.tagName === "INPUT") return;
        if (e.key === "Escape") setSelected(null);
        if (e.key === "+" || e.key === "=") api.current.zoomIn();
        if (e.key === "-") api.current.zoomOut();
        if (e.key === "0") api.current.fit();
      };
      window.addEventListener("keydown", onKey);
      return () => window.removeEventListener("keydown", onKey);
    }, []);

    const svg = DATA.svgs[view][theme];
    const meta = viewById(view);
    const toggleKind = (id) => setHidden((s) => {
      const n = new Set(s);
      n.has(id) ? n.delete(id) : n.add(id);
      return n;
    });
    const download = () => {
      const url = URL.createObjectURL(new Blob([svg], { type: "image/svg+xml" }));
      const a = document.createElement("a");
      a.href = url;
      a.download = `${meta.file}${theme === "dark" ? "-dark" : ""}.svg`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    };
    const matches = useMemo(() => {
      const q = query.trim().toLowerCase();
      if (!q) return 0;
      return Object.entries(DATA.nodes).filter(([id, n]) =>
        (id + " " + n.title + " " + n.summary + " " + (n.facts || []).join(" ")).toLowerCase().includes(q)).length;
    }, [query]);

    return h("div", { className: "app" },
      h("header", { className: "bar" },
        h("div", { className: "brand" }, h("strong", null, "Homelab"), h("span", null, "Talos Linux Kubernetes Platform")),
        h("div", { className: "seg", role: "group", "aria-label": "View" },
          VIEWS.map((v) => h("button", {
            key: v.id, className: view === v.id ? "on" : "", "aria-pressed": view === v.id,
            onClick: () => { setView(v.id); setSelected(null); },
          }, v.label))),
        h("div", { className: "filters", role: "group", "aria-label": "Connection types" },
          KINDS.map((k) => h("button", {
            key: k.id, className: "kind " + (hidden.has(k.id) ? "off" : ""), "aria-pressed": !hidden.has(k.id),
            onClick: () => toggleKind(k.id), title: (hidden.has(k.id) ? "Show " : "Hide ") + k.label,
          }, h("span", { className: "sw sw-" + k.id }), k.label))),
        h("div", { className: "search" },
          h("input", {
            type: "search", placeholder: "Search components", value: query,
            onChange: (e) => setQuery(e.target.value), "aria-label": "Search components",
          }),
          query.trim() && h("span", { className: "count" }, matches)),
        h("div", { className: "tools" },
          h("button", { onClick: () => api.current.zoomOut(), "aria-label": "Zoom out" }, "−"),
          h("button", { onClick: () => api.current.fit(), "aria-label": "Fit to screen" }, "Fit"),
          h("button", { onClick: () => api.current.zoomIn(), "aria-label": "Zoom in" }, "+"),
          h("button", { onClick: download, "aria-label": "Download SVG" }, "SVG ↓"),
          h("button", {
            onClick: () => setTheme(theme === "dark" ? "light" : "dark"),
            "aria-label": "Switch to " + (theme === "dark" ? "light" : "dark") + " theme",
          }, theme === "dark" ? "Light" : "Dark"))),
      h("main", { className: "body" },
        h(Canvas, { svg, size: [meta.w, meta.h], hidden, selected, query, onSelect: setSelected, view, apiRef: api }),
        h(Panel, { id: selected, onSelect: setSelected, onClose: () => setSelected(null) })),
      h("footer", { className: "foot" }, "Bare-metal, production-style  ·  private RFC 1918 addresses shown as labels"));
  }

  ReactDOM.createRoot(document.getElementById("root")).render(h(App));
})();
