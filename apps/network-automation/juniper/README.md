# Juniper (QFX and MX)

Template-driven configuration and validation for a spine-leaf data center fabric (EVPN-VXLAN) and MX edge routers.

Planned content:

- `templates/`: Jinja2 templates for underlay, overlay, tenants (VRF, VLAN, VNI) and edge routing
- `render/`: Python that reads the source of truth and produces per-device configuration
- `ansible/`: playbooks using `junipernetworks.junos` for diff, load, commit confirmed and verification
- `checks/`: post-change checks (BGP, EVPN, interface state, expected routes)

Everything runs first against the topologies in [`../lab`](../lab).
