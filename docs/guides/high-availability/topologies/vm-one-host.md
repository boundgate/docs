# Virtual machines on one host

**Menu:** System > High Availability

## What it is

Both units are virtual machines on the same hypervisor host, connected by an internal heartbeat switch. It protects against the failure or update of a firewall virtual machine only: a failure of the host stops both. The virtual switches must meet the [virtual machine requirements](virtual-machines.md).

![Cluster of two virtual machines on one host: fw-a and fw-b share the virtual switches WAN and LAN and are connected by the internal virtual switch HA](../../../assets/diagrams/high-availability/vm-one-host.svg)

## Configuration example

| Virtual switch | Uplink | Adapters |
|---|---|---|
| vSwitch WAN | nic1 to the internet connection | vtnet1 of fw-a and fw-b |
| vSwitch LAN | nic2 to the LAN switch | vtnet0 of fw-a and fw-b |
| vSwitch HA | none (internal) | vtnet2 of fw-a and fw-b |

**Heartbeat Connection**: the default, load balance. With one heartbeat adapter there is nothing to choose; never choose LACP for virtual network adapters. The internal
virtual switch never loses a link, so a monitored interface reacts only when
an adapter of a virtual machine is disconnected.

## Result

A failed or stopped virtual machine, or one being updated, is replaced by
the other within seconds. A failure of the host stops both.

## Related guides

- [Topologies overview](index.md)
- [Virtual machine requirements](virtual-machines.md)
- [Virtual machines on two hosts](vm-two-hosts.md)
- [Set up a cluster](../setup.md)
- [Monitoring and failover](../monitoring.md)
