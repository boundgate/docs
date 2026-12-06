# Virtual machines on two hosts

**Menu:** System > High Availability

## What it is

Both units are virtual machines, each on its own hypervisor host, with a heartbeat network of its own between the hosts. It protects against the failure of a firewall virtual machine, of a host, and of a host's network adapter or uplink. The virtual switches must meet the [virtual machine requirements](virtual-machines.md).

![Cluster of two virtual machines on two hosts: each host has the firewall VM and the virtual switches WAN, HA and LAN; the HA switches are connected with a heartbeat cable](../../../assets/diagrams/high-availability/vm-two-hosts.svg)

## Configuration example

| Item | Host 1 | Host 2 |
|---|---|---|
| Virtual machine | fw-a, Device Priority 200 | fw-b, Device Priority 100 |
| vSwitch WAN | uplink nic1 to the WAN switch; vtnet1 of fw-a | uplink nic1 to the WAN switch; vtnet1 of fw-b |
| vSwitch LAN | uplink nic2 to the LAN switch; vtnet0 of fw-a | uplink nic2 to the LAN switch; vtnet0 of fw-b |
| vSwitch HA | uplink nic3, direct cable to host 2; vtnet2 of fw-a | uplink nic3, direct cable to host 1; vtnet2 of fw-b |
| Security settings | MAC addresses allowed on all three (see [Virtual machine requirements](virtual-machines.md#the-virtual-mac-address)) | the same |

On both firewalls, **System > High Availability**:

| Field | Value |
|---|---|
| Heartbeat Interfaces | vtnet2 |
| Heartbeat Connection | The default, load balance. With one heartbeat adapter there is nothing to choose: the setting only applies to two or more ports. Never choose LACP for virtual network adapters. To make the path between the hosts redundant, team two physical adapters on the hosts' HA virtual switch instead of adding a second adapter to the virtual machines. |
| Monitor Interfaces | LAN, WAN |

Then follow [Set up a cluster](../setup.md) from step 2.

## Placement

Keep the two virtual machines on different hosts at all times. If the
hypervisor moves virtual machines automatically, add a rule that keeps them
apart (an anti-affinity rule), for example:

- VMware vSphere DRS: a VM/Host rule of the type *Separate Virtual Machines*
  with fw-a and fw-b;
- Microsoft failover clustering: the same anti-affinity class name on both
  virtual machines;
- Proxmox VE: a High Availability rule that keeps the two virtual machines
  on different nodes.

## Result

- Host 1 fails or loses power: fw-b stops receiving advertisements from fw-a
  and takes over after about three seconds.
- The LAN uplink nic2 of host 1 fails: the virtual adapter of fw-a keeps
  its link (the virtual switch is still up), so a monitored interface does
  not react. Add a **Remote Link Monitor** target, for example a core switch
  or the ISP gateway, to cover uplink failures of a host.

## Why it works

The virtual adapter of a virtual machine stays up when the physical uplink
of its host fails, so link loss is only seen for failures inside the virtual
machine. A remote link monitor tests the whole path through the host's
uplink and reacts when that path breaks.

## Related guides

- [Topologies overview](index.md)
- [Virtual machine requirements](virtual-machines.md)
- [Virtual machines on one host](vm-one-host.md)
- [Set up a cluster](../setup.md)
- [Monitoring and failover](../monitoring.md)
