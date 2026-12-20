# Topology diagrams

| File | Use |
|---|---|
| `topology-compact.svg`, `topology-compact-dark.svg` | Overview shown at the top of the main README (1200x700) |
| `topology.svg`, `topology-dark.svg` | Full topology (1920x1200) |
| `topology.png` | 2x export of the light full topology |
| `topology.html` | Interactive viewer in a single offline file: pan, zoom, filters, click a component for details |
| `src/` | Python generators for the SVGs and the viewer, plus the React build the viewer embeds (MIT) |

To regenerate after a change:

```bash
cd docs/img/src
python3 build_topology.py ..
python3 build_interactive.py ..
```

Labels, colors and coordinates live in `build_topology.py`. Public hostnames in the diagrams are placeholders
(`*.example.com`); only the internal `jaco.lab` zone and private RFC 1918 addresses appear as written.
