# Virtual machines

**Menu:** System > High Availability

## What it is

Both units of a cluster can be virtual machines. The cluster works the same
way as with appliances, but the virtual switches of the hypervisor (port
groups, bridges) must let the cluster's virtual MAC address through, the
heartbeat needs a network of its own, and the two virtual machines should
run on different hosts.

| Design | Protects against |
|---|---|
| [Two hosts](#two-hosts) (recommended) | Failure of a firewall virtual machine, of a host, of a host's network adapter or uplink |
| [One host](#one-host) | Failure or update of a firewall virtual machine only |

Installation on each hypervisor is described in
[Proxmox VE](../../getting-started/install/proxmox.md),
[Microsoft Hyper-V](../../getting-started/install/hyper-v.md),
[VMware ESXi](../../getting-started/install/vmware-esxi.md) and
[KVM / libvirt](../../getting-started/install/kvm.md).

## How it works

### The virtual machines

- Install each virtual machine from the image on its own. Do not clone an
  installed unit: the clone keeps the host ID of the original and does not
  join (*same host ID as this unit (cloned installation)*).
- Give both virtual machines the same network adapters in the same order,
  so that the port names match: for example `vtnet0` LAN, `vtnet1` WAN,
  `vtnet2` heartbeat. The heartbeat adapter must have the same name on both
  units.
- Give both the same Boundgate version.

### The virtual MAC address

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

### The heartbeat network

The heartbeat gets its own virtual switch (or bridge), used only by the two
heartbeat adapters:

- **One host**: an internal virtual switch without uplink.
- **Two hosts**: a virtual switch on each host with a dedicated physical
  adapter as uplink, connected host to host with a direct cable, or through
  a physical switch in a VLAN that carries nothing else.

Do not put the heartbeat on the same virtual switch as the data networks:
the heartbeat carries session synchronisation, which has no protection of
its own, and must not be reachable from other machines.

## Two hosts

![Cluster of two virtual machines on two hosts: each host has the firewall VM and the virtual switches WAN, HA and LAN; the HA switches are connected with a heartbeat cable](../../assets/diagrams/high-availability/vm-two-hosts.svg)

### Configuration example

| Item | Host 1 | Host 2 |
|---|---|---|
| Virtual machine | fw-a, Device Priority 200 | fw-b, Device Priority 100 |
| vSwitch WAN | uplink nic1 to the WAN switch; vtnet1 of fw-a | uplink nic1 to the WAN switch; vtnet1 of fw-b |
| vSwitch LAN | uplink nic2 to the LAN switch; vtnet0 of fw-a | uplink nic2 to the LAN switch; vtnet0 of fw-b |
| vSwitch HA | uplink nic3, direct cable to host 2; vtnet2 of fw-a | uplink nic3, direct cable to host 1; vtnet2 of fw-b |
| Security settings | MAC addresses allowed on all three (table above) | the same |

On both firewalls, **System > High Availability**:

| Field | Value |
|---|---|
| Heartbeat Interfaces | vtnet2 |
| Heartbeat Connection | Direct cables (load balance) when nic3 is a direct cable between the hosts; **Switch without LACP (failover in port order)** when the heartbeat runs through a physical switch |
| Monitor Interfaces | LAN, WAN |

Then follow [Set up a cluster](setup.md) from step 2.

### Placement

Keep the two virtual machines on different hosts at all times. If the
hypervisor moves virtual machines automatically, add a rule that keeps them
apart (an anti-affinity rule), for example:

- VMware vSphere DRS: a VM/Host rule of the type *Separate Virtual Machines*
  with fw-a and fw-b;
- Microsoft failover clustering: the same anti-affinity class name on both
  virtual machines;
- Proxmox VE: a High Availability rule that keeps the two virtual machines
  on different nodes.

### Result

- Host 1 fails or loses power: fw-b stops receiving advertisements from fw-a
  and takes over after about three seconds.
- The LAN uplink nic2 of host 1 fails: the virtual adapter of fw-a keeps
  its link (the virtual switch is still up), so a monitored interface does
  not react. Add a **Remote Link Monitor** target, for example a core switch
  or the ISP gateway, to cover uplink failures of a host.

### Why it works

The virtual adapter of a virtual machine stays up when the physical uplink
of its host fails, so link loss is only seen for failures inside the virtual
machine. A remote link monitor tests the whole path through the host's
uplink and reacts when that path breaks.

## One host

![Cluster of two virtual machines on one host: fw-a and fw-b share the virtual switches WAN and LAN and are connected by the internal virtual switch HA](../../assets/diagrams/high-availability/vm-one-host.svg)

### Configuration example

| Virtual switch | Uplink | Adapters |
|---|---|---|
| vSwitch WAN | nic1 to the internet connection | vtnet1 of fw-a and fw-b |
| vSwitch LAN | nic2 to the LAN switch | vtnet0 of fw-a and fw-b |
| vSwitch HA | none (internal) | vtnet2 of fw-a and fw-b |

**Heartbeat Connection**: *Direct cables (load balance)*. The internal
virtual switch never loses a link, so a monitored interface reacts only when
an adapter of a virtual machine is disconnected.

### Result

A failed or stopped virtual machine, or one being updated, is replaced by
the other within seconds. A failure of the host stops both.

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

- [High Availability overview](index.md)
- [Set up a cluster](setup.md)
- [Topologies](topologies.md)
- [Install Boundgate](../../getting-started/install/index.md)
