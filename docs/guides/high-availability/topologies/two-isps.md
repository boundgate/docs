# Two ISPs

**Menu:** System > High Availability

## What it is

The site has two internet connections, each ending on its own switch (or a VLAN of a shared switch), and both units connect to both. Routing and SD-WAN are configured once on the primary and synchronised.

![Cluster with two internet connections: port2 of both units connects to ISP-A through WAN switch A, port3 to ISP-B through WAN switch B](../../../assets/diagrams/high-availability/dual-wan.svg)

## How it works

Each internet connection ends on its own switch (or a VLAN of a shared
switch), and both units connect to it: port2 to ISP-A, port3 to ISP-B. Each
WAN interface has a static cluster address from its provider: 203.0.113.2 on
port2 and 198.51.100.2 on port3. Routing, [SD-WAN](../../sd-wan.md) and the
policies are configured once on the primary and synchronised.

## Configuration example

| Field | Value |
|---|---|
| Monitor Interfaces | LAN (and the WAN interfaces when each provider's equipment is attached directly) |
| Remote Link Monitor | 203.0.113.1 and 198.51.100.1 (the provider gateways), one per row |
| Failover Threshold | 3 |
| Flip Timeout (minutes) | 60 |

## Result

When a provider's gateway stops answering the primary for three pings in a
row (about 30 seconds), the primary hands over its role. The secondary has
the same configuration and the same two connections; if it also cannot
reach the gateway, nothing is gained by failing over again, and the flip
timeout keeps the role where it is for 60 minutes.

## Why it works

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

## Related guides

- [Topologies overview](index.md)
- [MLAG core with two ISPs](mlag-core.md)
- [SD-WAN](../../sd-wan.md)
- [Set up a cluster](../setup.md)
- [Monitoring and failover](../monitoring.md)
