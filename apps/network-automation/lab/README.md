# Lab

containerlab topologies used to validate changes before they reach production.

- **cRPD:** lightweight control-plane only nodes for routing, underlay and EVPN logic checks.
- **vJunos (router and switch):** full virtual platforms for features that need a forwarding plane. They need an x86 host with KVM: the dedicated [ESXi server](../../../platform/esxi) runs a containerlab VM and EVE-NG with nested virtualization.
- **Firewall image:** for SRX policy and NAT validation.

Planned content: a spine-leaf topology with border and a simulated upstream, the matching device configurations, and a
script that deploys a topology, loads the rendered configuration and runs the checks.
