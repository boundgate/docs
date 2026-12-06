# Topologies

**Menu:** System > High Availability

## What it is

A cluster is only as available as the network around it. This page shows
how to connect the two units in common designs: with direct heartbeat
cables, through switches or a switch stack, with two internet connections,
with an MLAG switch pair carrying both ISPs, and how DHCP behaves on a cluster. Virtual machines have their own page:
[Virtual machines](virtual-machines.md).

All designs follow the same rules:

- Every network the cluster serves reaches **both** units, in the same
  port (or VLAN) on each.
- The **heartbeat** runs on ports of its own, directly or through an isolated
  network that carries nothing else.
- Each interface the cluster serves has a **static** cluster address.
- A failure of a link or switch on the primary's side should be visible as a
  **link loss** on a monitored interface, or as a lost answer of a remote
  link monitor, so that the cluster can react to it.

| Topology | Heartbeat Connection | Typical use |
|---|---|---|
| [Direct heartbeat cables](#direct-heartbeat-cables) | Direct cables (load balance) | Both units in the same rack |
| [Switch stack](#switches-and-switch-stacks) | Switch with LACP | Units in different racks or rooms, redundant switches |
| [Switch without LACP](#switches-and-switch-stacks) | Switch without LACP (failover in port order) | Switches that do not support LACP |
| [Two internet connections](#two-internet-connections) | any | Two ISPs, with or without SD-WAN |
| [Switch pair with MLAG and two ISPs](#switch-pair-with-mlag-and-two-isps) | Direct cables (load balance) or Switch with LACP | Redundant core switches, one ISP on each switch, LACP to every unit |

## Direct heartbeat cables

![Two units with direct heartbeat cables: port7 and port8 of fw-a connect to port7 and port8 of fw-b](../../assets/diagrams/high-availability/direct-heartbeat.svg)

### How it works

port7 and port8 of *fw-a* connect to port7 and port8 of *fw-b* with two
cables. With **Heartbeat Connection** *Direct cables (load balance)* the
two ports form one heartbeat link that spreads its traffic over both
cables. When a cable fails, both units see the link loss at the same time
and continue on the other cable; the status line shows the failed port as
disconnected.

The data ports of both units connect to the same switches: port2 to the WAN
switch, port1 to the LAN switch.

### Configuration example

| Field (both units) | Value |
|---|---|
| Heartbeat Interfaces | port7, port8 |
| Heartbeat Connection | Direct cables (load balance) |
| Monitor Interfaces | LAN, WAN |

### Result

- A failed heartbeat cable: the cluster continues on the other cable, no
  failover.
- A failed LAN or WAN cable on the primary: the monitored interface loses
  its link and the secondary takes over in less than a second.
- A failed primary: the secondary takes over after about three seconds.

### Why it works

On a direct cable both ends lose the link at the same moment, so neither
unit keeps sending on a dead cable. Through a switch this is different (see
below), which is why *Direct cables (load balance)* is only for cables that
run from unit to unit.

Use two heartbeat cables. If every heartbeat link fails while both units
are running, they no longer see each other and both take the primary role:
both answer for the cluster addresses, and traffic is disturbed until a
heartbeat link is back. Two cables on different ports make this unlikely.

## Switches and switch stacks

When the units are not next to each other, the heartbeat runs through
switches. Use a VLAN for the heartbeat that carries nothing else and is not
routed, and connect the heartbeat ports as access ports (untagged) in that
VLAN.

![Cluster connected to a switch stack: port1 (LAN) and the heartbeat ports port7 and port8 of each unit connect to both stack members](../../assets/diagrams/high-availability/switch-stack.svg)

### How it works

Each unit connects to both members of a switch stack (or to two switches
with multi-chassis link aggregation):

- the heartbeat ports port7 and port8 go to different stack members and
  form one LACP group per unit, in an isolated VLAN (here VLAN 999);
- the LAN port of *fw-a* goes to switch 1, the LAN port of *fw-b* to switch
  2.

If switch 1 fails, *fw-a* loses its LAN link (a monitored interface) and
hands over to *fw-b*, which is still connected through switch 2. The
heartbeat continues on port8 of both units through switch 2.

### Configuration example

| Field (both units) | Value |
|---|---|
| Heartbeat Interfaces | port7, port8 |
| Heartbeat Connection | Switch with LACP |
| Monitor Interfaces | LAN, WAN |

On the switches: one LACP group (aggregate) per unit with its two heartbeat
ports, both in VLAN 999 as access ports; the VLAN carries no other ports and
no routed interface.

Switches that cannot form LACP groups across two members: use **Switch
without LACP (failover in port order)**. The units then use port7 and switch
to port8 only when port7 loses its link. Connect port7 of both units to the
same switch, so that both use the same path.

### Result

- A failed stack member: the unit attached to it with its LAN port fails
  over if it was the primary; the heartbeat stays up on the other member.
- A failed heartbeat port or cable: LACP removes it from the group, the
  heartbeat continues on the other port.

### Why it works

Through a switch, a failed cable is only seen as a link loss on one side.
A static load-balancing bundle would keep sending part of the heartbeat
traffic into the port whose far side is dead. LACP detects this with its own
messages and removes the port; the failover bundle uses one port at a time
and moves to the next one on link loss. That is why *Direct cables (load
balance)* is not used through switches.

The heartbeat uses IPv6 link-local addresses and multicast within its
VLAN. Switch features that filter IPv6 multicast (MLD snooping without a
querier) must let it pass in that VLAN.

### Data interfaces and VLANs

Data interfaces may be VLAN interfaces on a trunk port, or aggregate
interfaces (LACP) to the switch. Configure them the same way on both units:
the configuration is synchronised and refers to the same ports and VLAN IDs.
A monitored aggregate interface loses its link only when all of its member
ports are down.

## Two internet connections

![Cluster with two internet connections: port2 of both units connects to ISP-A through WAN switch A, port3 to ISP-B through WAN switch B](../../assets/diagrams/high-availability/dual-wan.svg)

### How it works

Each internet connection ends on its own switch (or a VLAN of a shared
switch), and both units connect to it: port2 to ISP-A, port3 to ISP-B. Each
WAN interface has a static cluster address from its provider: 203.0.113.2 on
port2 and 198.51.100.2 on port3. Routing, [SD-WAN](../sd-wan.md) and the
policies are configured once on the primary and synchronised.

### Configuration example

| Field | Value |
|---|---|
| Monitor Interfaces | LAN (and the WAN interfaces when each provider's equipment is attached directly) |
| Remote Link Monitor | 203.0.113.1 and 198.51.100.1 (the provider gateways), one per row |
| Failover Threshold | 3 |
| Flip Timeout (minutes) | 60 |

### Result

When a provider's gateway stops answering the primary for three pings in a
row (about 30 seconds), the primary hands over its role. The secondary has
the same configuration and the same two connections; if it also cannot
reach the gateway, nothing is gained by failing over again, and the flip
timeout keeps the role where it is for 60 minutes.

### Why it works

A link monitor detects failures that are not a link loss: a provider
modem that is still powered but has lost its line, or a fault further
upstream. The pings leave from the primary only; the secondary has no
address on the WAN interfaces and cannot test them.

With SD-WAN, choose what should react to a failed connection. SD-WAN moves
traffic to the other connection on the same unit, without a failover. A
remote link monitor on the same gateway makes the cluster fail over
instead. Use a remote link monitor for a target that both connections need,
or for a cluster with a single internet connection; leave it empty when
SD-WAN already handles the connection failure.

Both WAN interfaces need static addresses: an internet connection that
gets its address by DHCP or PPPoE cannot be shared by a cluster.

## Switch pair with MLAG and two ISPs

![Cluster with LACP to an MLAG switch pair: each unit has an aggregate of port1 to switch 1 and port2 to switch 2 carrying the LAN and both WAN VLANs; ISP-A connects to switch 1, ISP-B to switch 2](../../assets/diagrams/high-availability/mlag-dual-isp.svg)

### How it works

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
  on separate ports as in [Switches and switch stacks](#switches-and-switch-stacks).
- Each WAN VLAN interface has a static cluster address from its provider,
  and [SD-WAN](../sd-wan.md) uses both connections.

### Configuration example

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
| Monitor Interfaces | lan |
| Remote Link Monitor | empty: SD-WAN handles a failed ISP |

On the switches: one MLAG aggregate per unit (switch 1 port 1 + switch 2
port 1 for *fw-a*, switch 1 port 2 + switch 2 port 2 for *fw-b*), as a trunk
with VLANs 10, 101 and 102. The ISP ports are access ports in VLAN 101 or
102 with spanning tree set to edge (no topology change when the provider's
equipment restarts).

### Result

| Failure | What happens |
|---|---|
| One cable or port of an aggregate | LACP removes it; the unit keeps all its networks on the other member. No failover. |
| Switch 1 | Both units lose port1 and keep running on port2 through switch 2. ISP-A is gone for both units, so SD-WAN moves traffic to ISP-B. No failover. |
| ISP-A (line or provider equipment) | SD-WAN detects it with its health check and moves traffic to ISP-B. No failover. |
| Both cables of the primary's aggregate | lan loses its link, the primary hands over to the secondary. |
| The primary unit | The secondary takes over all cluster addresses within seconds. |

### Why it works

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
[Switches and switch stacks](#switches-and-switch-stacks) with one port per
switch instead.

Both WAN interfaces need static addresses: an internet connection that gets
its address by DHCP or PPPoE cannot be shared by a cluster.

## DHCP on a cluster

The DHCP server configured on an interface (**Network > Interfaces**,
section **DHCP Server**), and the router advertisements for IPv6, run on the
primary only. The secondary stops them when it becomes secondary and starts
them when it becomes primary.

| Situation | What clients see |
|---|---|
| Normal operation | The primary hands out leases from the cluster address. |
| After a failover | The new primary starts its DHCP server on the same cluster address. Clients keep using their addresses until their next renewal, which the new primary answers. Because the leases are not copied, a client without a reservation can receive a different address then. |
| Reservations | Devices with a [reservation](../dhcp.md#reserve-addresses) always receive their reserved address, on either unit. |

The lease database is kept on each unit and is not copied to the other unit.
Give devices that must always keep the same address a reservation: the
reservation is part of the configuration and therefore known to both units.

## Related guides

- [High Availability overview](index.md)
- [Set up a cluster](setup.md)
- [Virtual machines](virtual-machines.md)
- [SD-WAN](../sd-wan.md)
- [DHCP](../dhcp.md)
