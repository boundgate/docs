# Central SNAT

**Menus:** System > Settings (NAT mode); Policy & Objects > Central SNAT,
IP Pools, DNAT & Virtual IPs

Boundgate supports two ways of configuring source NAT (SNAT). The mode is
selected with the **Central SNAT** switch in the system operation settings.

## NAT modes

| Mode | Source NAT | Virtual IPs (destination NAT) |
|---|---|---|
| Central SNAT (default) | An ordered Central SNAT table, independent of firewall policies | Apply on their own |
| Policy-based | A NAT setting on each [firewall policy](firewall-policy.md) | Apply only when a policy uses the virtual IP as destination |

Central SNAT cannot be switched on while policies still use virtual IPs or IP
pools; the affected policies are listed. Switching it off is always possible;
the Central SNAT table is kept but not used.

## Central SNAT rules

Rules are evaluated in order. Each rule matches incoming and outgoing
interface, IP version, source, destination and service, and translates to:

- the address of the outgoing interface,
- a specific IP address,
- an [IP pool](#ip-pools), or
- no translation (**No NAT**).

Options: static port, logging.

## IP pools

**Policy & Objects > IP Pools** defines address pools for source NAT:
Overload, One-to-One and Fixed Port Range for IPv4; Overload and One-to-One
(prefix translation) for IPv6.

## IPv6 translation

NAT66, prefix translation, NAT64 (with DNS64) and NAT46 are supported. NAT64
and NAT46 require shared forwarding to be switched off; the policy editor shows
a note when this applies.

## Planned

Port block allocation, virtual IP groups, hairpin NAT and NAT64 on a
non-default WAN are planned.
