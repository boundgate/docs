# Virtual machine requirements

**Menu:** System > High Availability

## What it is

Both units of a cluster can be virtual machines. The cluster works the same
way as with appliances, but the virtual switches of the hypervisor (port
groups, bridges) must let the cluster's virtual MAC address through, the
heartbeat needs a network of its own, and the two virtual machines should
run on different hosts.


Two designs use these requirements: [Virtual machines on two hosts](vm-two-hosts.md) (recommended) and [Virtual machines on one host](vm-one-host.md).

Installation on each hypervisor is described in
[Proxmox VE](../../../getting-started/install/proxmox.md),
[Microsoft Hyper-V](../../../getting-started/install/hyper-v.md),
[VMware ESXi](../../../getting-started/install/vmware-esxi.md) and
[KVM / libvirt](../../../getting-started/install/kvm.md).

## The virtual machines

- Install each virtual machine from the image on its own. Do not clone an
  installed unit: the clone keeps the host ID of the original and does not
  join (*same host ID as this unit (cloned installation)*).
- Give both virtual machines the same network adapters in the same order,
  so that the port names match: for example `vtnet0` LAN, `vtnet1` WAN,
  `vtnet2` heartbeat. The heartbeat adapter must have the same name on both
  units.
- Give both the same Boundgate version.

## The virtual MAC address

The primary sends and receives the traffic of the cluster addresses with the
virtual MAC address `00:00:5e:00:01:<group ID>`, not with the MAC address the
hypervisor assigned to the adapter. The heartbeat also uses it. A virtual
switch that only forwards frames for the assigned MAC address drops this
traffic: the secondary then never sees the primary, or clients cannot reach
the cluster address.

Allow other MAC addresses on **every virtual switch or port group the
firewall adapters connect to**, including the heartbeat network:

| Hypervisor | Setting |
|---|---|
| VMware ESXi (standard switch) | Port group > **Edit settings > Security**: **Promiscuous mode**, **MAC address changes** and **Forged transmits** set to **Accept**. |
| VMware ESXi (distributed switch) | The same three settings on the distributed port group, or MAC learning on the port group with **Forged transmits** set to **Accept**. |
| Microsoft Hyper-V | Each network adapter of the virtual machine > **Advanced Features** > **Enable MAC address spoofing**. In PowerShell: `Set-VMNetworkAdapter -VMName fw-a -MacAddressSpoofing On`. |
| Proxmox VE | Linux bridges forward the virtual MAC address without changes. If the Proxmox VE firewall is enabled on the network devices of the virtual machine, turn off **MAC filter** in the firewall options of the virtual machine. |
| KVM / libvirt | Connect the adapters to a Linux bridge or Open vSwitch bridge, not with macvtap. Do not apply a network filter that blocks MAC spoofing (such as `clean-traffic`) to the adapters. |

## The heartbeat network

The heartbeat gets its own virtual switch (or bridge), used only by the two
heartbeat adapters:

- **One host**: an internal virtual switch without uplink.
- **Two hosts**: a virtual switch on each host with a dedicated physical
  adapter as uplink, connected host to host with a direct cable, or through
  a physical switch in a VLAN that carries nothing else.

Do not put the heartbeat on the same virtual switch as the data networks:
the heartbeat carries session synchronisation, which has no protection of
its own, and must not be reachable from other machines.

## Live migration and snapshots

- Move the **secondary** when a firewall virtual machine must be migrated.
  A live migration of the primary pauses it briefly; a pause of more than
  about three seconds makes the secondary take over. To move the primary,
  first use **Fail over to another unit** on **System > High Availability**,
  migrate it, then **Undo failover**.
- Restoring a snapshot of a unit takes that unit back to an older
  configuration. When it is secondary, it receives the current
  configuration from the primary again. Restore a snapshot of the primary
  only when you want the cluster to return to that configuration.

## Related guides

- [Topologies overview](index.md)
- [Virtual machines on two hosts](vm-two-hosts.md)
- [Virtual machines on one host](vm-one-host.md)
- [Install Boundgate](../../../getting-started/install/index.md)
- [Set up a cluster](../setup.md)
- [Monitoring and failover](../monitoring.md)
