# SD-WAN

**Menu:** Network > SD-WAN (tabs SD-WAN Zones, SD-WAN Rules, Performance SLAs)

SD-WAN combines several internet links into one logical interface, the
SD-WAN zone. Firewall policies use the zone as their outgoing (or incoming)
interface; the firewall measures the health and quality of each link and
picks a link for every new session according to SD-WAN rules. When a link
fails, new sessions use the remaining links, and the firewall's own traffic
moves with them.

## Concepts

### Zones and members

A **member** is a WAN interface together with its gateway. Each member
belongs to exactly one **SD-WAN zone**. The factory zone *SD-WAN* always
exists; it can not be renamed or deleted. Further zones can be created, for
example to keep internet links and links to a private network apart.

Once an interface is a member, firewall policies and Central SNAT rules use
it only through its zone: the member interface is no longer offered in
their interface pickers. Static routes, policy routes and virtual IPs can
still use the member interface directly.

### Performance SLAs

A **performance SLA** (health check) sends probes through each member to
one or two servers and measures latency, jitter and packet loss. A member
that stops answering is declared **dead** and leaves every selection until
it recovers. **SLA targets** define the quality a member has to deliver, for
example at most 50 ms latency and 2 % packet loss; rules can require them.

### SD-WAN rules and the implicit rule

When a firewall policy accepts a new session to an SD-WAN zone, the
**SD-WAN rules** are checked from the top down. The first rule that matches
the session selects the member it leaves on. Sessions that match no rule
follow the **implicit rule**, which distributes them over the alive members
of the zone with the chosen load balancing algorithm.

The decision is made once per session: an established session stays on its
member while that member is alive. When a member is declared dead, its
sessions are ended so that the clients reconnect through another member.

### Order of the path decisions

[Policy routes](routing.md#policy-routes) are evaluated before the SD-WAN
rules; a session that matches a policy route with the action **Forward
Traffic** is not steered by SD-WAN. Traffic that the firewall sends itself
(DNS lookups, updates, VPN connections) and traffic of policies whose
outgoing interface is not a zone follow the routing table. A
[default route to the zone](routing.md#the-default-route) makes that
traffic use the best alive member as well.

## The SD-WAN Zones tab

![SD-WAN Zones tab with the factory zone and its two members](../assets/screenshots/sd-wan/zones.png)

The list shows each zone with its members below it:

| Column | Description |
|---|---|
| Interface | The zone, or the member interface. |
| Gateway, IPv6 Gateway | Gateway of the member for each IP version; *dynamic* for a gateway learned by DHCP, PPPoE or router advertisements. A warning marks an address for which no gateway entry could be created. |
| Cost | Cost of the member, used by the lowest cost strategy. |
| Status | Health of the member per IP version: **alive**, **dead** or **not measured** (no performance SLA covers the member). |
| Download, Upload | Current throughput of the member. When the interface has an estimated bandwidth (see [Interfaces & Zones](interfaces-zones.md)), the utilisation is shown as a percentage, amber from 80 % and red from 95 %. |
| Weight | The member's share of new sessions as currently in effect: a manual value, *auto* (from the estimated bandwidths) or equal shares. |
| Priority, Comments | Hidden by default; can be shown from the column menu. |
| Ref. | Number of objects that use the zone or member. |

Above the list, charts show the download and upload bandwidth of the
members, with time ranges of 1 hour, 6 hours, 24 hours and 7 days.

If a firewall policy or Central SNAT rule still refers to a member interface
directly, a banner above the list names it and offers to replace the
reference with the zone, to open the object, or to remove the interface from
the zone.

### Create an SD-WAN zone

1. Go to **Network > SD-WAN**, tab **SD-WAN Zones**.
2. Click **Create New** and choose **SD-WAN Zone**.
3. Enter the **Name** and click **Save**.

| Field | Description |
|---|---|
| Name | Up to 35 letters, digits and the characters `_ . -`, starting with a letter or digit. The name is how policies and routes refer to the zone. |
| Comments | Free text. |

A zone that is used by firewall policies, Central SNAT rules or static
routes can not be deleted.

### Add a member

1. On the **SD-WAN Zones** tab, click **Create New** and choose **SD-WAN
   Member**.
2. Select the **Interface** and the **SD-WAN Zone**.
3. Check the gateway addresses. For an interface with a static address the
   gateway of the interface is filled in; an interface that learns its
   address (DHCP, PPPoE, SLAAC, DHCPv6) uses the gateway it learns.
4. Set the **Cost** and the **Fallback priority**, and the load balancing
   values if the implicit rule needs them.
5. Click **Save**.

An interface can not become a member while a firewall policy or Central
SNAT rule uses it on its own; change those to the zone first. An interface
that belongs to an interface zone can not be an SD-WAN member.

![SD-WAN member editor for ISP-B](../assets/screenshots/sd-wan/member-edit.png)

| Field | Description |
|---|---|
| Interface | The WAN interface (required). Each interface can be a member only once. |
| SD-WAN Zone | The zone of the member (required). |
| Gateway | IPv4 next hop of the member. Empty or greyed out for an interface that learns its gateway. An address without a gateway entry gets one, which does not become a default route. |
| IPv6 Gateway | IPv6 next hop, as for the IPv4 gateway. |
| Cost | 0 to 4294967295, default 0. Rules with the lowest cost strategy prefer members with a lower cost among those meeting the SLA. |
| Fallback priority | 1 to 65535, default 1 (lower first). Order of the members of a zone for the implicit rule, for rules that select a whole zone, and for the default route to the zone. Members with the same priority are ordered by cost, then by port order. |
| IPv6 fallback priority | The same for IPv6. |
| Weight | 1 to 255. Share of new sessions for the implicit rule algorithm **Sessions**. Empty: automatic, in the ratio of the estimated upstream bandwidth of the interfaces when every member has one (this also applies to the round robin, source IP and source-destination IP methods); otherwise equal shares. A manual weight on any member of the zone turns the automatic shares off. |
| Spillover threshold, egress (kbit/s) | For the implicit rule algorithm **Spillover**: while the member sends more than this, new sessions use the next member. 0: no limit. |
| Spillover threshold, ingress (kbit/s) | The same for traffic the member receives. |
| Spillover threshold, egress (% of estimate) | Alternative to the kbit/s threshold of the same direction, used while that one is 0: a percentage (1 to 100) of the interface's estimated upstream bandwidth. |
| Spillover threshold, ingress (% of estimate) | The same for the estimated downstream bandwidth. |
| Volume ratio | 1 to 255. For the implicit rule algorithm **Volume**: the share of the traffic volume this member should carry. Empty: automatic, in the ratio of the estimated bandwidth in both directions when every member has one, otherwise equal. |
| Effective shares | Read-only: the weights and volume ratios currently in effect for the zone. |
| Status | **Enabled** or **Disabled**. A disabled member carries no SD-WAN traffic. |
| Comments | Free text, shown in the list and used in this guide as the link name (*ISP-A*, *ISP-B*). |

## The Performance SLAs tab

![Performance SLAs with the measurements of two members](../assets/screenshots/sd-wan/performance-slas.png)

The list shows every performance SLA with its servers, protocol and the
current latency, packet loss and jitter of each member it measures; a red
value misses an SLA target. The **Window** column shows over how many probes
and seconds the values are averaged. Selecting a performance SLA shows
latency, jitter and packet loss charts per member, with time ranges of
1 hour, 6 hours, 24 hours and 7 days.

Members are monitored only while at least one performance SLA covers them.
A member without a performance SLA shows **not measured** and is treated as
alive, so it is not removed from the selections when its link fails. Cover
every member with at least one performance SLA.

### Create a performance SLA

1. On the **Performance SLAs** tab, click **Create New**.
2. Enter a **Name**, choose the **IP Version** and the **Protocol**.
3. Enter one or two **Servers**, one per row.
4. Under **SLA Target**, click **Add target** for each quality level that
   rules should be able to require.
5. Check the **Link Status** timings and click **Save**.

![Performance SLA Internet with two SLA targets](../assets/screenshots/sd-wan/sla-edit.png)

| Field | Description |
|---|---|
| Name | Up to 35 letters, digits, spaces and `_ . -` (required, unique). |
| IP Version | **IPv4** or **IPv6**: the members are probed over this IP version. |
| Protocol | **Ping**: ICMP echo. **HTTP** / **HTTPS**: a GET request, measured to the first byte of the response. **DNS**: a query for the domain. **TCP connect**: the time of the TCP handshake. |
| Server | One or two servers, as address or host name. The second server is used when the first does not answer. Choose servers that are reachable through every member and answer reliably. |
| Port | HTTP, HTTPS, DNS and TCP connect. Empty: 80 (HTTP), 443 (HTTPS), 53 (DNS). Required for TCP connect. |
| HTTP path | HTTP and HTTPS: the path requested, default `/`. |
| Expected content | HTTP and HTTPS, optional: text the response must contain, otherwise the probe counts as failed. |
| Domain | DNS: the name queried, default `www.example.com`. |
| Expected address | DNS, optional: an address the answer must contain. |
| Participants | The members measured by this SLA. Empty: all SD-WAN members. |
| SLA Targets | Numbered targets, each with a **Latency** (ms), **Jitter** (ms) and **Packet Loss** (%) threshold; an empty threshold is not checked. A member meets a target while it is alive and within every threshold set. Rules refer to a target by its number. |
| Check interval (ms) | Time between two probes of a member, 20 to 3600000, default 500. |
| Failed probes before down | Consecutive failed probes before the member is declared dead, default 5. A missed SLA target counts only after this many consecutive evaluations (one per second). |
| Successful probes before up | Consecutive successful probes before a dead member is alive again, default 5. A met SLA target counts again after this many consecutive evaluations. |
| Probe count | Latency, jitter and packet loss are averaged over the last 5 to 30 probes (default 30), and the SLA targets are checked against these averages. The measurement window is the check interval times the probe count: 500 ms × 30 = 15 s by default. |
| Probe timeout (ms) | Under **Advanced Options**. A probe without an answer within this time (20 to 5000 ms, default 500) counts as lost. |
| Update static route | Under **When a Member Is Down**. **On** (default): a dead member leaves the SD-WAN selections of this IP version (rules, implicit rule, default route to the zone). **Off**: the SLA only measures. |
| Status | **Enabled** or **Disabled**. |
| Comments | Free text. |

Probes leave through the member they measure, even when the routing table
would send the traffic elsewhere, so each member is measured on its own
link.

## The SD-WAN Rules tab

![SD-WAN rules with the implicit rule at the end](../assets/screenshots/sd-wan/rules.png)

The list shows the rules in evaluation order with their source,
destination, protocol, the members in order of preference, the selection
**Criteria** and the performance SLA they use. Drag a rule to change its
position. The row of the implicit rule at the end shows the algorithm of the
implicit rule and the members it currently uses.

The **SD-WAN routes** button (list icon) above the list opens a panel that
shows, for every rule and IP version, the member that new sessions are currently steered to and the
reason, for example *preferred member alive*, *lowest cost meeting the SLA*
or *preferred member dead*.

### Create an SD-WAN rule

1. On the **SD-WAN Rules** tab, click **Create New**.
2. Enter a **Name** and choose the **IP Version**.
3. Under **Source** and **Destination**, describe the traffic.
4. Under **Outgoing Interfaces**, choose the **Interface selection
   strategy** and the members or zones in order of preference.
5. Complete the settings of the strategy and click **Save**. The rule is
   added at the end of the list; drag it to its position.

![SD-WAN rule Office web with the lowest cost strategy and load balancing](../assets/screenshots/sd-wan/rule-edit.png)

| Field | Description |
|---|---|
| Name | Up to 64 characters (required). |
| IP Version | **IPv4** or **IPv6**. A rule applies to sessions of one IP version. |
| Status | **Enabled** or **Disabled**. |
| Comments | Free text. |
| Incoming interface | Interfaces the session arrives on. Empty: any incoming interface. |
| Address (Source) | Address objects, networks or countries; *all* when empty. |
| Negate source | Under **Advanced Options**. Matches every source except the selected entry. |
| Address (Destination) | Address objects, networks or countries; *all* when empty. |
| Internet service | Internet services from the [Internet Service Database](objects.md); they replace the destination address and protocol. |
| Protocol | Services and service groups; any protocol when empty. |
| Negate destination | Under **Advanced Options**. Matches every destination except the selected entry. |
| Interface selection strategy | **Manual**, **Best quality** or **Lowest cost (SLA)**, described below. |
| Interface preference | Members in order of preference. Drag them or use the arrows to change the order. |
| Zone preference | Zones whose members follow the listed members, ordered by their fallback priority. A rule needs at least one member or zone. |
| Measured SLA | Best quality: the performance SLA whose measurements decide. It must measure the rule's IP version. |
| Quality criteria | Best quality: **Latency**, **Jitter** or **Packet Loss**. |
| Link cost threshold (%) | Best quality, under **Advanced Options**: switch only when another member is better by this percentage, default 10. Prevents sessions flapping between members with similar values. |
| Required SLA target | Lowest cost: one or more SLA targets (performance SLA and target number). A member qualifies when it meets all of them. |
| Load balancing | Lowest cost: spread the sessions over all members meeting the SLA instead of using only the cheapest one. |
| Load balancing method | Lowest cost with load balancing, described below. |
| Effective shares | Read-only: the shares of the rule's members, or whether the bandwidth methods compare utilisation or absolute rates. |

### Interface selection strategies

| Strategy | Selected member |
|---|---|
| Manual | The first alive member in the order of the interface preference. |
| Best quality | The alive member with the best value of the quality criteria in the measured SLA. The current member is kept until another one is better by the link cost threshold. |
| Lowest cost (SLA) | Among the alive members that meet every required SLA target, the one with the lowest cost; the preference order breaks ties. If no member meets the targets, the first alive member in preference order is used. |

If every member of a rule is dead, its sessions are distributed over the
alive members of the same zones, as by the implicit rule. To use several
links at the same time for one rule, choose **Lowest cost (SLA)** and turn
on **Load balancing**.

### Load balancing methods of a rule

| Method | Behaviour |
|---|---|
| Round robin | New sessions take the members in turn (default). |
| Source IP | All sessions of a client use the same member. |
| Source-Destination IP | The destination addresses are split into ranges, one member each, so a destination always uses the same member. |
| Inbound bandwidth | New sessions go to the member with the lowest received throughput. |
| Outbound bandwidth | New sessions go to the member with the lowest sent throughput. |
| Bidirectional bandwidth | New sessions go to the member with the lowest total throughput. |

Round robin, Source IP and Source-Destination IP follow the automatic
member weights when every member has an estimated bandwidth. The bandwidth
methods compare the utilisation (throughput as a share of the estimated
bandwidth) when every member has an estimate, and the absolute rate
otherwise; they are re-evaluated every 5 seconds and switch only when
another member is clearly less loaded. Existing sessions stay where they are.

### Configure the implicit rule

1. On the **SD-WAN Rules** tab, edit the row of the implicit rule at the end
   of the list.
2. Choose the **Load balancing algorithm** and click **Save**.

| Algorithm | Behaviour |
|---|---|
| Source IP | A client stays on one member (default). |
| Sessions | New sessions are distributed by the member weights. |
| Spillover | New sessions use the first member in fallback priority order until its spillover threshold is exceeded, then the next one. When every member is over its threshold, the sessions are distributed over all of them. |
| Source-Destination IP | The destination addresses are split into ranges, one member each. |
| Volume | New sessions go to the member that is furthest below its volume ratio of the measured traffic. |

## Examples

The demo configuration has the zone *SD-WAN* with the members *ISP-A*
(port2 WAN, gateway 203.0.113.1, cost 0) and *ISP-B* (port3 WAN2, gateway
198.51.100.1, cost 10). The firewall policy *LAN to Internet* has the
outgoing interface *SD-WAN*.

### Measuring both links

The performance SLA *Internet* pings 203.0.113.80 and, as second server,
203.0.113.53 through both members every second:

| Target | Latency | Jitter | Packet loss |
|---|---|---|---|
| 1 | 50 ms | 10 ms | 2 % |
| 2 | 150 ms | 30 ms | 5 % |

ISP-B has a higher latency and some loss in the demo network, so it meets
target 2 but not target 1. A second SLA, *Web*, requests the public web
site over HTTP.

### Web traffic on the links meeting the SLA

| Field | Value |
|---|---|
| Name | Office web |
| Source | Office LAN |
| Protocol | HTTP, HTTPS |
| Interface selection strategy | Lowest cost (SLA) |
| Interface preference | ISP-A, ISP-B |
| Required SLA target | Internet, target 1 |
| Load balancing | On, Source IP |

While only ISP-A meets target 1, all office web sessions use it. If ISP-B
also met the target, each client would be assigned to one of the two links.

### Guests on the second link

| Field | Value |
|---|---|
| Name | Guest traffic on ISP-B |
| Incoming interface | Guest |
| Interface selection strategy | Manual |
| Interface preference | ISP-B, ISP-A |

Guest sessions use ISP-B and move to ISP-A only while ISP-B is dead.

### Telephony on the link with the lowest jitter

| Field | Value |
|---|---|
| Name | Voice on best link |
| Incoming interface | Voice |
| Interface selection strategy | Best quality |
| Measured SLA | Internet |
| Quality criteria | Jitter |
| Link cost threshold | 10 % |

### Default route to the zone

To let the firewall's own traffic fail over as well, edit the default route
in **Network > Static Routes** and select the zone *SD-WAN* as its interface
(see [Static Routes and Policy Routes](routing.md)). The best alive member
by fallback priority and cost then carries the firewall's own traffic; when
it fails, the default route moves to the next member at once, and back
after the member has been alive again for a minute.

## Monitoring

- **Network > SD-WAN:** member state, throughput and utilisation on the
  **SD-WAN Zones** tab; latency, jitter and packet loss on the
  **Performance SLAs** tab; the current selection of every rule under
  **SD-WAN routes** on the **SD-WAN Rules** tab.
- **Dashboard > Status:** the **SD-WAN** widget lists each member with its
  state (alive, partly alive when only one IP version is alive, dead or
  disabled) and the worst latency, jitter and packet loss measured by its
  performance SLAs. It links to the Performance SLAs tab.
- **Dashboard > Routing Monitor:** the route of the zone and the member it
  currently uses.
- **Log & Report > Forward Traffic:** the outgoing interface of each logged
  session shows the member it used.

## Verification

1. Check that every member is **alive** on the **SD-WAN Zones** tab and in
   the dashboard widget.
2. Open **SD-WAN routes** on the **SD-WAN Rules** tab and check that each
   rule selects the expected member for the expected reason.
3. Generate traffic that matches a rule and look at the outgoing interface
   of the session in **Log & Report > Forward Traffic**.
4. Test failover by disconnecting one link: after the configured number of
   failures the member turns **dead**, its sessions end and new sessions
   use the other member. After the link returns and the restore count is
   reached, the member is **alive** again and new sessions use it as before.

## Limitations

- SD-WAN steers sessions accepted by firewall policies whose outgoing
  interface is an SD-WAN zone. Traffic of the firewall itself follows the
  routing table (or the default route to the zone).
- A session keeps its member for its lifetime; changed measurements affect
  new sessions only.
- With proxy-based firewall policies, the proxy opens the connection to the
  server itself. Rules with a source address or incoming interface condition
  do not apply to these connections; conditions on destination, internet
  service and protocol do.
- Source-Destination IP assigns members by destination address only.
- A member interface can not be used on its own in firewall policies and
  Central SNAT rules; use the zone.

## Related guides

- [Static Routes and Policy Routes](routing.md)
- [Interfaces & Zones](interfaces-zones.md)
- [Firewall Policy](firewall-policy.md)
- [NAT](central-snat.md)
- [Objects](objects.md)
- [Traffic Shaping](traffic-shaping.md)
- [Diagnostics](diagnostics.md#ping-traceroute-and-dns-lookup): ping and traceroute through a chosen member
