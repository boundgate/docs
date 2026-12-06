# Switched

**Menu:** System > High Availability

## What it is

When the units are not next to each other, the heartbeat runs through
switches. Use a VLAN for the heartbeat that carries nothing else and is not
routed, and connect the heartbeat ports as access ports (untagged) in that
VLAN. The units can be in different racks or rooms; each unit connects to both members of a switch stack, so that a failed switch does not take the cluster down.

![Cluster connected to a switch stack: port1 (LAN) and the heartbeat ports port7 and port8 of each unit connect to both stack members](../../../assets/diagrams/high-availability/switch-stack.svg)

## How it works

Each unit connects to both members of a switch stack (or to two switches
with multi-chassis link aggregation):

- the heartbeat ports port7 and port8 go to different stack members and
  form one LACP group per unit, in an isolated VLAN (here VLAN 999);
- the LAN port of *fw-a* goes to switch 1, the LAN port of *fw-b* to switch
  2.

If switch 1 fails, *fw-a* loses its LAN link (a monitored interface) and
hands over to *fw-b*, which is still connected through switch 2. The
heartbeat continues on port8 of both units through switch 2.

## Configuration example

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

## Result

- A failed stack member: the unit attached to it with its LAN port fails
  over if it was the primary; the heartbeat stays up on the other member.
- A failed heartbeat port or cable: LACP removes it from the group, the
  heartbeat continues on the other port.

## Why it works

Through a switch, a failed cable is only seen as a link loss on one side.
A static load-balancing bundle would keep sending part of the heartbeat
traffic into the port whose far side is dead. LACP detects this with its own
messages and removes the port; the failover bundle uses one port at a time
and moves to the next one on link loss. That is why *Direct cables (load
balance)* is not used through switches.

The heartbeat uses IPv6 link-local addresses and multicast within its
VLAN. Switch features that filter IPv6 multicast (MLD snooping without a
querier) must let it pass in that VLAN.

## Data interfaces and VLANs

Data interfaces may be VLAN interfaces on a trunk port, or aggregate
interfaces (LACP) to the switch. Configure them the same way on both units:
the configuration is synchronised and refers to the same ports and VLAN IDs.
A monitored aggregate interface loses its link only when all of its member
ports are down.


## Related guides

- [Topologies overview](index.md)
- [MLAG core with two ISPs](mlag-core.md)
- [Set up a cluster](../setup.md)
- [Monitoring and failover](../monitoring.md)
