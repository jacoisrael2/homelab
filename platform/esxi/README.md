# Lab hypervisor (VMware ESXi)

The Kubernetes cluster runs on three small physical machines, but most of the lab does not fit on them. The heavier
workloads (OpenStack, network emulation, a data center fabric simulator) run as virtual machines on one dedicated server
with VMware ESXi. This is where the network automation project gets its test environment.

## Hardware

| Component | Details |
|---|---|
| Motherboard | Huananzhi (X99 class) |
| CPU | Intel Xeon E5-2695 v4, 18 cores / 36 threads, 2.1 GHz, one socket |
| Memory | 128 GB |
| Local storage | 1 TB NVMe (Kingston SNV2S1000G), VMFS datastore |
| Network storage | 700 GB iSCSI LUN from the Synology NAS, VMFS datastore |
| Network | One Intel I225-V 1 GbE port |
| Hypervisor | VMware ESXi 8.0 Update 3 (build 24677879) |

Nested virtualization is enabled on the VMs that need it (EVE-NG and the containerlab host), because vJunos and other
network images require KVM.

## Virtual networking

| Switch | Uplink | MTU | Port groups | Use |
|---|---|---|---|---|
| `vSwitch0` | physical NIC | 1500 | Management Network, VM Network | Management and access to the home LAN |
| `vSwitch-Lab-JuniperOS` | none | 9000 | `Lab-Trunk` (VLAN 4095, all VLANs) | Isolated lab fabric: VLAN trunks between emulated devices, jumbo frames |

The lab switch has no uplink on purpose: emulated routers and switches can run any routing or VLAN design without touching the home network.

## Virtual machines

| Group | VMs | Purpose |
|---|---|---|
| Network emulation | EVE-NG, containerlab host | Virtual Junos and firewall images, spine-leaf and edge topologies |
| OpenStack | all-in-one VM, controller and two compute nodes, an Atmosphere all-in-one, a Rocky template | Cloud platform used to test Neutron automation |
| Data center fabric | Cisco ACI simulator | Fabric behaviour and API practice |
| Kubernetes experiments | Talos control plane and two workers | Earlier Talos trials before the physical cluster |

About 326 GB of memory is allocated across all VMs against 128 GB of physical RAM, so the lab is run by scenario: only the VMs needed
for the current exercise are powered on. That also keeps the power bill down.

## Access

Administration is over SSH with a key. Credentials are never stored in this repository.

## Related

- The lab topologies and how they are used: [`apps/network-automation/lab`](../../apps/network-automation/lab)
- The OpenStack work: [`apps/network-automation/openstack`](../../apps/network-automation/openstack)
