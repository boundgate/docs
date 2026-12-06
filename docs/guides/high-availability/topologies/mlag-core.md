# MLAG core with two ISPs

**Menu:** System > High Availability

## What it is

Two core switches form one logical switch with multi-chassis link aggregation (MLAG, or a switch stack). Each unit connects to both switches with one LACP aggregate that carries the LAN and both internet connections as VLANs; one ISP connects to each switch. This topology survives the loss of a cable, a switch or an ISP without a failover.

![Cluster with LACP to an MLAG switch pair: each unit has an aggregate of port1 to switch 1 and port2 to switch 2 carrying the LAN and both WAN VLANs; ISP-A connects to switch 1, ISP-B to switch 2](../../../assets/diagrams/high-availability/mlag-dual-isp.svg)

## How it works

Two switches form one logical switch with multi-chassis link aggregation
(MLAG, or a switch stack). Each unit connects to **both** switches with one
aggregate interface, and everything the cluster serves runs as VLANs on that
aggregate:

- **agg1** on each unit: port1 to switch 1 and port2 to switch 2, LACP.
- VLAN 10 on agg1: LAN. VLAN 101: WAN1 (ISP-A). VLAN 102: WAN2 (ISP-B).
- ISP-A's equipment connects to switch 1 as an access port in VLAN 101,
  ISP-B's to switch 2 in VLAN 102. The peer link carries all three VLANs,
  so both units reach both ISPs through either switch.
- The heartbeat stays on ports of its own: direct cables between port7 and
  port8 when the units are in the same rack, or an isolated heartbeat VLAN
  on separate ports as in [Switched](switched.md).
- Each WAN VLAN interface has a static cluster address from its provider,
  and [SD-WAN](../../sd-wan.md) uses both connections.

## Configuration example

On both units (create them in the same order, with the same names):

| Interface | Type | Settings |
|---|---|---|
| agg1 | Aggregate | Members port1, port2; Protocol LACP |
| lan | VLAN | Interface agg1, VLAN ID 10, 192.0.2.1/25 |
| wan1 | VLAN | Interface agg1, VLAN ID 101, 203.0.113.2/24, gateway 203.0.113.1 |
| wan2 | VLAN | Interface agg1, VLAN ID 102, 198.51.100.2/24, gateway 198.51.100.1 |

High Availability:

| Field | Value |
|---|---|
| Heartbeat Interfaces | port7, port8 |
| Heartbeat Connection | Direct cables (load balance), or Switch with LACP through the switches |
| Monitor Interfaces | agg1 (the aggregate; its VLANs lan, wan1 and wan2 follow it) |
| Remote Link Monitor | empty: SD-WAN handles a failed ISP |

On the switches: one MLAG aggregate per unit (switch 1 port 1 + switch 2
port 1 for *fw-a*, switch 1 port 2 + switch 2 port 2 for *fw-b*), as a trunk
with VLANs 10, 101 and 102. The ISP ports are access ports in VLAN 101 or
102 with spanning tree set to edge (no topology change when the provider's
equipment restarts).

## Result

| Failure | What happens |
|---|---|
| One cable or port of an aggregate | LACP removes it; the unit keeps all its networks on the other member. No failover. |
| Switch 1 | Both units lose port1 and keep running on port2 through switch 2. ISP-A is gone for both units, so SD-WAN moves traffic to ISP-B. No failover. |
| ISP-A (line or provider equipment) | SD-WAN detects it with its health check and moves traffic to ISP-B. No failover. |
| Both cables of the primary's aggregate | agg1 loses its link, the primary hands over to the secondary. |
| The primary unit | The secondary takes over all cluster addresses within seconds. |

## Why it works

Every unit reaches every network through both switches, so the loss of a
switch, a cable or a port is handled by the aggregate, not by the cluster:
the active unit stays active, and sessions are not moved. A monitored
aggregate loses its link only when all of its members are down, which is
exactly the case in which the other unit can do better.

An ISP connected to one switch fails together with that switch. That loss
is the same on both units, so a failover would not help: the other unit
would see the same missing ISP. SD-WAN moves the traffic to the remaining
connection instead. For the same reason the remote link monitor is left
empty here; a gateway that is unreachable from both units would only cause
a failover that changes nothing.

The aggregate needs the two switches to act as one LACP partner (MLAG or a
stack). Two independent switches cannot form one aggregate with a unit; use
[Switched](switched.md) with one port per
switch instead.

Both WAN interfaces need static addresses: an internet connection that gets
its address by DHCP or PPPoE cannot be shared by a cluster.

## Related guides

- [Topologies overview](index.md)
- [Switched](switched.md)
- [Two ISPs](two-isps.md)
- [SD-WAN](../../sd-wan.md)
- [Set up a cluster](../setup.md)
- [Monitoring and failover](../monitoring.md)
