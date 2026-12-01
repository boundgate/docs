# NAT

**Menus:** System > Settings (NAT mode); Policy & Objects > Firewall Policy,
IP Pools, Virtual IPs; in Central SNAT mode also Policy & Objects > Central
SNAT and DNAT & Virtual IPs

Boundgate supports two ways of configuring source NAT (SNAT). The mode is
selected with the **Central SNAT** switch in the system operation settings.
Policy-based NAT is the default: the switch is off on a new installation.

## NAT modes

| Mode | Source NAT | [Virtual IPs](objects.md#virtual-ips) (destination NAT) |
|---|---|---|
| Policy-based NAT (default) | NAT settings on each [firewall policy](firewall-policy.md) | Apply only when a policy uses the virtual IP as destination |
| Central SNAT | An ordered Central SNAT table, independent of firewall policies | Apply on their own |

| | Policy-based NAT | Central SNAT |
|---|---|---|
| Policy editor | NAT switch, NAT type, IP pool configuration and source port translation on ACCEPT policies | A note links to the Central SNAT rules; NAT46 / NAT64 is the only NAT setting of a policy |
| Policy list | **NAT** and **IP Pool** columns | Optional **NAT** column with the matching Central SNAT rules |
| Policy & Objects menu | **Virtual IPs**; no Central SNAT entry | **Central SNAT** and **DNAT & Virtual IPs** |
| Destination of a policy for a published server | The virtual IP | The server's internal address |
| IP pools used by | Firewall policies | Central SNAT rules |

## Policy-based NAT

Each ACCEPT policy carries its own source NAT settings under
**Firewall/Network Options**:

| Setting | Description |
|---|---|
| NAT | Translates the source address of the traffic the policy accepts. On for a new policy. |
| NAT type | **NAT** (same IP version, NAT44 / NAT66), **NAT46** or **NAT64**. |
| IP pool configuration | **Use Outgoing Interface Address** or **Use Dynamic IP Pool**. With a dynamic pool, one IPv4 and / or one IPv6 [IP pool](#ip-pools) is selected. |
| Source port translation | **Always** (random source port), **When port conflicts** (default) or **Never** (keep the source port). |

A virtual IP does nothing on its own in this mode. It is applied by the
policies that use it as destination: such a policy matches the traffic to
the public address and forwards it to the mapped address.

## Central SNAT rules

In Central SNAT mode, source NAT for accepted traffic comes from the rules
under **Policy & Objects > Central SNAT**. Rules are evaluated in order. Each
rule matches incoming and outgoing interface, IP version, source,
destination and service, and translates to:

- the address of the outgoing interface,
- a specific IP address,
- an [IP pool](#ip-pools), or
- no translation (**No NAT**).

Options: static port, logging.

Traffic accepted by a policy that no Central SNAT rule matches leaves the
firewall untranslated. Every enabled virtual IP applies on its own, and
policies for a published server use the server's internal address as
destination.

## Switching the mode

1. Go to **System > Settings**, section **System Operation Settings**.
2. Switch **Central SNAT** on (Central SNAT mode) or off (policy-based NAT).
3. Click **Apply**.

Central SNAT cannot be switched on while policies still use virtual IPs or IP
pools; the affected policies are listed. Switching it off is always possible:
the Central SNAT table is kept but not used, and the Central SNAT page shows
that the mode is off with a link to the setting. Policies created in Central
SNAT mode have NAT switched off; switch it on for the policies whose traffic
needs source NAT.

A configuration that was running in Central SNAT mode keeps it after an
upgrade.

## IP pools

**Policy & Objects > IP Pools** defines address pools for source NAT (fields
and steps: [Objects](objects.md#ip-pools)):
Overload, One-to-One and Fixed Port Range for IPv4; Overload and One-to-One
(prefix translation) for IPv6. Pools are used by firewall policies in
policy-based NAT mode and by Central SNAT rules in Central SNAT mode.

## IPv6 translation

NAT66, prefix translation, NAT64 (with DNS64) and NAT46 are supported. NAT64
and NAT46 require shared forwarding to be switched off; the policy editor shows
a note when this applies.
