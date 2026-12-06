# Topologies

**Menu:** System > High Availability

## What it is

A cluster is only as available as the network around it. Each topology
below is a complete, named design: how the two units, the heartbeat, the
switches and the internet connections are cabled, how High Availability is
configured for it, and what happens when something fails. Start with the
matrix: find the row that matches what you have and use the recommended
topology.

## Which topology to use

| What you have | Recommended topology | Heartbeat Connection |
|---|---|---|
| Both units in one rack, one internet connection, one LAN switch | [Same rack](same-rack.md) | Direct cables (load balance) |
| Units in different racks or rooms, a switch stack | [Switched](switched.md) | Switch with LACP |
| Units in different racks or rooms, switches without stacking or LACP | [Switched](switched.md) | Switch without LACP (failover in port order) |
| Two internet connections, each on its own switch or VLAN | [Two ISPs](two-isps.md) | Direct cables (load balance), or Switch with LACP through switches |
| Two core switches with MLAG (or a stack), one internet connection on each | [MLAG core with two ISPs](mlag-core.md) | Direct cables (load balance), or Switch with LACP through switches |
| Two hypervisor hosts | [Virtual machines on two hosts](vm-two-hosts.md) | Default (one heartbeat adapter: nothing to choose, never LACP) |
| One hypervisor host | [Virtual machines on one host](vm-one-host.md) | Default (one heartbeat adapter: nothing to choose, never LACP) |

When two rows apply, for example two ISPs and a switch stack, use the
topology further down the list: it covers the ones above it.

## What each topology protects against

| Failure | Same rack | Switched | Two ISPs | MLAG core | VMs on two hosts | VMs on one host |
|---|---|---|---|---|---|---|
| A firewall unit or virtual machine | Failover | Failover | Failover | Failover | Failover | Failover |
| A data cable or port | Failover | Failover | Failover | No interruption (LACP) | Failover (remote link monitor) | — |
| A heartbeat cable or port | No interruption | No interruption | No interruption | No interruption | No interruption with two heartbeat links | — |
| A switch | Outage | Failover | Outage of that connection | No interruption (LACP) | Outage | Outage |
| An internet connection | Outage | Outage | SD-WAN moves traffic | SD-WAN moves traffic | Outage | Outage |
| A hypervisor host | — | — | — | — | Failover | Outage |

*Failover*: the other unit takes over, sessions continue. *No interruption*:
the active unit stays active. *Outage*: the design has no second path for
this failure.

## Rules for every topology

- Every network the cluster serves reaches **both** units, in the same
  port (or VLAN) on each.
- The **heartbeat** runs on ports of its own, directly or through an isolated
  network that carries nothing else.
- Each interface the cluster serves has a **static** cluster address.
- A failure of a link or switch on the primary's side should be visible as a
  **link loss** on a monitored interface, or as a lost answer of a remote
  link monitor, so that the cluster can react to it.

The virtual machine designs also need the
[virtual machine requirements](virtual-machines.md): virtual switches that
let the cluster's virtual MAC address through, and a heartbeat network of
their own.

## Topologies

| Topology | Description |
|---|---|
| [Same rack](same-rack.md) | Two units side by side with two direct heartbeat cables |
| [Switched](switched.md) | Units connected through a switch stack, heartbeat in an isolated VLAN |
| [Two ISPs](two-isps.md) | Two internet connections on separate switches, with link monitoring and SD-WAN |
| [MLAG core with two ISPs](mlag-core.md) | One LACP aggregate per unit to an MLAG switch pair carrying the LAN and both ISPs |
| [Virtual machines on two hosts](vm-two-hosts.md) | One firewall virtual machine per hypervisor host |
| [Virtual machines on one host](vm-one-host.md) | Both firewall virtual machines on one host |

DHCP behaves the same in every topology: see
[DHCP on a cluster](../dhcp.md).

## Related guides

- [High Availability overview](../index.md)
- [Set up a cluster](../setup.md)
- [Virtual machine requirements](virtual-machines.md)
- [Monitoring and failover](../monitoring.md)
