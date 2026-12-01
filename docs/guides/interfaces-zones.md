# Interfaces & Zones

**Menu:** Network > Interfaces

## Interfaces

Supported interface types: physical, VLAN, aggregate (LAGG), bridge, loopback
and tunnel. Each interface has a role (LAN, WAN, DMZ or undefined), addressing,
MTU, an estimated bandwidth and the [administrative access](local-in-policy.md)
it allows.

- **IPv4 addressing:** static or DHCP client.
- **IPv6 addressing:** static, SLAAC client, DHCPv6 client, or a prefix
  delegated from a WAN interface.
- **DHCP and DNS** can be configured per interface; for IPv6, SLAAC and
  DHCPv6 are both available.

The list can be grouped by type, role, status or zone and shows where each
interface is referenced. An interface that is in use cannot be deleted.

## Zones

A zone groups interfaces so that a [firewall policy](firewall-policy.md) can
use them as a single incoming or outgoing interface.

- An interface can be a member of one zone only.
- **Block intra-zone traffic** (on by default) denies traffic between members
  of the same zone unless a policy allows it.

SD-WAN zones are listed here as well, but are managed in
[SD-WAN](sd-wan.md).
