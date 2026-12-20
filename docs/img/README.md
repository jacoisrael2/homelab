# Diagrams

| File | Use |
|---|---|
| `topology-compact.svg`, `topology-compact-dark.svg` | Overview shown at the top of the main README (1200x700) |
| `topology.svg`, `topology-dark.svg` | Full topology: edge, home LAN (NAS, management host, ESXi lab server), Talos cluster, CI/CD (1920x1200) |
| `topology.png` | 2x export of the light full topology |
| `network-automation-workflow.svg`, `network-automation-workflow-dark.svg` | Network automation workflow: source of truth, render, lab validation, deploy, verify, with targets and CI pipeline; each block marked running in lab or planned (1920x900) |
| `esxi-lab.svg`, `esxi-lab-dark.svg` | Lab hypervisor (ESXi): hardware, datastores, vSwitch0 and the isolated vSwitch-Lab-JuniperOS, lab VMs (1600x900) |
| `topology.html` | Interactive viewer in a single offline file with all four views: pan, zoom, light/dark, filters, search, click a component for details |
| `src/` | Python generators for the SVGs and the viewer, plus the React build the viewer embeds (MIT) |

To regenerate after a change:

```bash
cd docs/img/src
python3 build_topology.py ..       # all SVGs
python3 build_interactive.py ..    # topology.html
```

Labels, colors and coordinates live in `build_topology.py` (one function per diagram). Component details shown in
the viewer's side panel live in `build_interactive.py`. Public hostnames in the diagrams are placeholders
(`*.example.com`); only the internal `jaco.lab` zone and private RFC 1918 addresses appear as written.

Status in the automation workflow: a filled block is running in the lab, a dashed block is planned, and a plain block
has no status marked.
