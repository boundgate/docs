---
description: "SD-WAN in Boundgate: combine internet links into an SD-WAN zone, measure them with performance SLAs and steer traffic with SD-WAN rules."
---

# SD-WAN

**Menus:** Network > SD-WAN (tabs SD-WAN Zones, SD-WAN Rules, Performance
SLAs); Dashboard > Status (SD-WAN widget); Log & Report > Events

## What SD-WAN is

SD-WAN combines several internet links into one logical interface, the
**SD-WAN zone**. Firewall policies use the zone as their outgoing interface
instead of a single WAN port. For every new session the firewall then picks
one of the links, the **members** of the zone, according to:

- **SD-WAN rules**, which send selected traffic (by source, destination,
  internet service, protocol or incoming interface) to a preferred link, to
  the link with the best measured quality, or to the cheapest link that
  meets a quality target;
- the **implicit rule**, which spreads all other sessions over the links;
- **performance SLAs**, which measure latency, jitter and packet loss of
  every link continuously and remove a failed link from all decisions.

When a link fails, new sessions use the remaining links within seconds, the
sessions that were using the failed link are ended so that the clients
reconnect through another link, and the firewall's own traffic can follow
through a default route to the zone.

## The example network

All examples in this guide use the demo network below: an office LAN behind
the firewall *boundgate* with two internet links. ISP-A on port2 is the
primary, fast link; ISP-B on port3 has a higher latency and some packet
loss. Both are members of the factory zone *SD-WAN*, and the firewall policy
*LAN to Internet* allows port1 to the zone.

![SD-WAN topology: the office LAN on port1, ISP-A on port2 and ISP-B on port3 as members of the zone SD-WAN, health check targets on the internet](../assets/diagrams/sd-wan/topology.svg)

| Object | Value |
|---|---|
| Member *ISP-A* | port2 (WAN), 203.0.113.2/28, gateway 203.0.113.1, IPv6 gateway 2001:db8:a::1, cost 0, fallback priority 1 |
| Member *ISP-B* | port3 (WAN2), 198.51.100.2/28, gateway 198.51.100.1, IPv6 gateway 2001:db8:b::1, cost 10, fallback priority 2 |
| Performance SLA *Internet* | Ping 203.0.113.80, second server 203.0.113.53, every second; targets 1 (50 ms, 10 ms, 2 %) and 2 (150 ms, 30 ms, 5 %) |
| Performance SLAs *Web*, *Internet-IPv6* | HTTP to 203.0.113.80; ping to 2001:db8:80::80 over IPv6 |
| SD-WAN rules | *Guest traffic on ISP-B* (manual), *Voice on best link* (best quality), *Office web* (lowest cost with load balancing) |
| Implicit rule | Source IP |
| Firewall policy | *LAN to Internet*: port1 (LAN) to SD-WAN, NAT on |

## How SD-WAN works

The decision is made **once per session**, when its first packet is
accepted by a firewall policy whose outgoing interface is an SD-WAN zone.
The chosen member is stored in the session; every further packet of the
session, in both directions, uses the same link. Changes in the
measurements therefore affect new sessions, while existing sessions stay on
their link until it fails.

```mermaid
flowchart TD
    A(["First packet of a new session"]) --> P{"Accepted by a firewall policy<br/>to an SD-WAN zone?"}
    P -- no --> RT["Routing table"]
    P -- yes --> PR{"Policy route matches?"}
    PR -- "Forward Traffic" --> GW["Gateway of the policy route"]
    PR -- "no match or Stop Policy Routing" --> SC{"Destination in a private range<br/>or a network of a non-member interface?"}
    SC -- yes --> RT
    SC -- no --> R{"Next SD-WAN rule<br/>matches the session?"}
    R -- "no further rule" --> IMP["Implicit rule: alive members of the zone,<br/>load balancing algorithm"]
    R -- yes --> AL{"Any member of the rule alive?"}
    AL -- no --> IMP
    AL -- yes --> ST{"Strategy"}
    ST -- Manual --> MAN["First alive member<br/>in preference order"]
    ST -- "Best quality" --> BQ["Alive member with the best value;<br/>switch only beyond the threshold"]
    ST -- "Lowest cost (SLA)" --> SLA{"Members meeting every<br/>required SLA target?"}
    SLA -- none --> MAN
    SLA -- some --> LC["Lowest cost member,<br/>or all of them with load balancing"]
    MAN --> S[("Member stored in the session")]
    BQ --> S
    LC --> S
    IMP --> S
    classDef decision stroke:#C03E14,stroke-width:2px
    class P,PR,SC,R,AL,ST,SLA decision
```

Three building blocks work together:

1. **Zones and members** define which links exist and how they are
   reached (interface, gateway, cost, priority, weights).
2. **Performance SLAs** decide whether a member is **alive** or **dead** and
   whether it meets the SLA targets, from probes sent through each member.
3. **SD-WAN rules and the implicit rule** turn this state into a selection
   per rule, which the firewall applies to new sessions.

A background service on the firewall runs the probes, keeps the state of
every member, and recomputes the selections whenever a member or SLA state
changes and every 30 seconds. Only the steering part of the ruleset is
replaced when a selection changes; the firewall policies are not reloaded
and established sessions are not affected.

## SD-WAN zones and members

### What it is

A **member** is a WAN interface together with its gateway for IPv4 and/or
IPv6. Each member belongs to exactly one **SD-WAN zone**. The factory zone
*SD-WAN* always exists and can not be renamed or deleted. Further zones can
be created, for example to keep internet links and links to a private
network apart.

### How it works

Once an interface is a member, firewall policies and Central SNAT rules use
it only through its zone: the member interface is no longer offered in
their interface pickers. Static routes, policy routes and virtual IPs can
still use the member interface directly.

The member's settings feed the selections:

- **Cost** is used by rules with the lowest cost strategy.
- **Fallback priority** orders the members of a zone for the implicit rule
  (spillover), for rules that select a whole zone, and for a default route
  to the zone. Members with the same priority are ordered by cost, then by
  port order.
- **Weight**, **volume ratio** and **spillover thresholds** are used by the
  load balancing algorithms. Without manual values, the shares follow the
  estimated bandwidth of the interfaces (set in
  [Interfaces & Zones](interfaces-zones.md)) when every member has one, and
  are equal otherwise.

### Configuration example

Create a zone (only needed for a zone besides *SD-WAN*):

1. Go to **Network > SD-WAN**, tab **SD-WAN Zones**.
2. Click **Create New** and choose **SD-WAN Zone**.
3. Enter the **Name** and click **Save**.

| Field | Description |
|---|---|
| Name | Up to 35 letters, digits and the characters `_ . -`, starting with a letter or digit. The name is how policies and routes refer to the zone. |
| Comments | Free text. |

A zone that is used by firewall policies, Central SNAT rules or static
routes can not be deleted.

Add the member *ISP-B*:

1. On the **SD-WAN Zones** tab, click **Create New** and choose **SD-WAN
   Member**.
2. **Interface**: port3 (WAN2); **SD-WAN Zone**: SD-WAN.
3. Check the gateway: for an interface with a static address the gateway of
   the interface is filled in (198.51.100.1, IPv6 2001:db8:b::1); an
   interface that learns its address (DHCP, PPPoE, SLAAC, DHCPv6) uses the
   gateway it learns.
4. **Cost**: 10; **Fallback priority**: 2; **Comments**: ISP-B.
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

Finally, use the zone in a firewall policy: in
[Firewall Policy](firewall-policy.md), set the **Outgoing Interface** of
*LAN to Internet* to *SD-WAN*.

### Result

![SD-WAN Zones tab with the factory zone and its two members](../assets/screenshots/sd-wan/zones.png)

The **SD-WAN Zones** tab lists each zone with its members below it. Above
the list, charts show the download and upload bandwidth of the members,
with time ranges of 1 hour, 6 hours, 24 hours and 7 days.

| Column | Description |
|---|---|
| Interface | The zone, or the member interface. |
| Gateway, IPv6 Gateway | Gateway of the member for each IP version; *dynamic* for a gateway learned by DHCP, PPPoE or router advertisements. A warning marks an address for which no gateway entry could be created. |
| Cost | Cost of the member, used by the lowest cost strategy. |
| Status | Health of the member per IP version: **alive**, **dead** or **not measured** (no performance SLA covers the member). |
| Download, Upload | Current throughput of the member. When the interface has an estimated bandwidth, the utilisation is shown as a percentage, amber from 80 % and red from 95 %. |
| Weight | The member's share of new sessions as currently in effect: a manual value, *auto* (from the estimated bandwidths) or equal shares. |
| Priority, Comments | Hidden by default; can be shown from the column menu. |
| Ref. | Number of objects that use the zone or member. |

If a firewall policy or Central SNAT rule still refers to a member interface
directly, a banner above the list names it and offers to replace the
reference with the zone, to open the object, or to remove the interface from
the zone.

### Why it works

- **A zone is a set of interfaces.** When the policies are compiled, a
  zone in a policy's outgoing interface is expanded into its enabled
  members. The policy therefore exists once per member on the outgoing
  side, with that member's NAT, and is valid whichever member a session
  ends up on. A member that comes back from *dead* needs no recompile.
- **Exclusive use** keeps the decision in one place: if a policy could name
  port3 directly next to the zone, the same traffic could be admitted by two
  policies with different steering. The interface pickers therefore offer
  only the zone.
- **Gateways per member.** Each member has its own next hop. Gateways that
  SD-WAN creates for a member are never made the system's default gateway,
  so adding a member does not change the routing of the firewall's own
  traffic.
- **Inbound sessions stay on their link.** Connections that arrive on a
  member (published servers, VPN peers, management) are answered through
  the gateway of that member, even when the default route points elsewhere.
  Without this, replies to a client on the internet that reached the
  firewall through ISP-B would leave through ISP-A with the wrong source
  address and be dropped by the provider.

## Performance SLAs

### What it is

A **performance SLA** (health check) sends probes through each member to
one or two servers and measures **latency**, **jitter** and **packet loss**.
It decides when a member is **dead** and **alive** again, and whether a
member meets the quality **SLA targets** that rules can require, for example
at most 50 ms latency and 2 % packet loss.

### How it works

Every check interval, the firewall sends one probe from each participating
member to the first server; when the first server does not answer, the
second one is used. A probe that gets no valid answer within the probe
timeout counts as lost.

| Protocol | Probe | Measured time |
|---|---|---|
| Ping | ICMP or ICMPv6 echo request | Until the echo reply |
| HTTP, HTTPS | GET request for the HTTP path; optionally the response must contain the expected content | Until the first byte of the response |
| DNS | Query for the domain; optionally the answer must contain the expected address | Until the answer |
| TCP connect | TCP handshake to the port | Until the handshake completes |

Members are monitored only while at least one performance SLA covers them.
A member without a performance SLA shows **not measured** and is treated as
alive, so it is not removed from the selections when its link fails. Cover
every member with at least one performance SLA.

### The default performance SLA

A new installation contains the performance SLA **Default_DNS**. It pings
the DNS servers the firewall itself uses (**Server**: **System DNS**, the
configured servers and those provided by the internet provider, updated
when they change) from every SD-WAN member:

| Setting | Value |
|---|---|
| IP Version, Protocol | IPv4, Ping |
| Server | System DNS |
| Participants | Empty: all SD-WAN members |
| Check interval | 1000 ms |
| Probe timeout | 1000 ms |
| Failed probes before down | 5 |
| Successful probes before up | 10 |
| Probe count | 30 |
| SLA target 1 | Latency 250 ms, jitter 50 ms, packet loss 5 % |
| Update static route | On |

Until WAN interfaces are added to an SD-WAN zone, the SLA has no members to
measure. Once they are, every member is monitored without further setup.
Edit the SLA or add your own when other servers or targets suit the links
better.

### Configuration example

Create the performance SLA *Internet* of the example network:

1. On the **Performance SLAs** tab, click **Create New**.
2. **Name**: Internet; **IP Version**: IPv4; **Protocol**: Ping.
3. **Server**: Specify; **Servers**: 203.0.113.80 and, in a second row,
   203.0.113.53.
4. **Participants**: leave empty, so that all members are measured.
5. Under **SLA Target**, click **Add target** twice: target 1 with latency
   50 ms, jitter 10 ms, packet loss 2 %; target 2 with 150 ms, 30 ms, 5 %.
6. Under **Link Status**: **Check interval** 1000 ms, **Failed probes before
   down** 5, **Successful probes before up** 5, **Probe count** 30.
7. Leave **Update static route** on and click **Save**.

![Performance SLA Internet with two SLA targets](../assets/screenshots/sd-wan/sla-edit.png)

| Field | Description |
|---|---|
| Name | Up to 35 letters, digits, spaces and `_ . -` (required, unique). |
| IP Version | **IPv4** or **IPv6**: the members are probed over this IP version. |
| Protocol | **Ping**, **HTTP**, **HTTPS**, **DNS** or **TCP connect** (see the table above). |
| Server | Ping and DNS: **Specify** (default) or **System DNS**, the DNS servers this firewall uses (configured and provided by the internet provider), updated when they change. |
| Servers | One or two servers, as address or host name. The second server is used when the first does not answer. Choose servers that are reachable through every member and answer reliably. |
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
| Probe count | Latency, jitter and packet loss are averaged over the last 5 to 30 probes (default 30), and the SLA targets are checked against these averages. |
| Probe timeout (ms) | Under **Advanced Options**. A probe without an answer within this time (20 to 5000 ms, default 500) counts as lost. |
| Update static route | Under **When a Member Is Down**. **On** (default): a dead member leaves the SD-WAN selections of this IP version (rules, implicit rule, default route to the zone). **Off**: the SLA only measures. |
| Status | **Enabled** or **Disabled**. |
| Comments | Free text. |

### Result

![Performance SLAs tab with the latency, jitter and packet loss charts of the SLA Internet](../assets/screenshots/sd-wan/sla-charts.png)

The list shows every performance SLA with its servers, protocol and the
current latency, packet loss and jitter of each member it measures. A green
arrow marks a member that meets the SLA targets, a red mark and red values
one that misses a target. The **Window** column shows over how many probes
and seconds the values are averaged. Selecting a performance SLA shows
latency, jitter and packet loss charts per member, with time ranges of
1 hour, 6 hours, 24 hours and 7 days.

In the example, ISP-A answers in well under a millisecond, while ISP-B
shows about 63 ms latency, 9 ms jitter and occasional loss. ISP-B therefore
meets target 2 but not target 1.

### Why it works

**Measurement window.** Each member keeps the results of the last *probe
count* probes. From this window:

- **latency** is the mean round-trip time of the answered probes;
- **jitter** is the mean absolute difference between consecutive round-trip
  times, |RTT(i) − RTT(i−1)|;
- **packet loss** is the share of lost probes in the window.

The window covers *check interval × probe count*: 500 ms × 30 = 15 s with
the defaults, 1000 ms × 30 = 30 s in the example. A longer window smooths
single slow probes; a shorter one reacts faster to a gradual degradation.

**Alive and dead.** Dead and alive do not use the averages but consecutive
probe results, so that an outage is detected quickly even though the window
is long:

| Transition | Condition | Time with the example values |
|---|---|---|
| alive → dead | *Failed probes before down* consecutive probes lost | 5 × 1 s ≈ 5 s, plus the probe timeout of the last probe |
| dead → alive | *Successful probes before up* consecutive probes answered | 5 × 1 s ≈ 5 s |
| link down | Interface down, disabled or without an address of the IP version | Dead at once (checked every second), no waiting for probes |

When several performance SLAs with **Update static route** measure a
member, the member is dead for that IP version as soon as one of them
declares it dead. IPv4 and IPv6 are separate: a member can be alive for
IPv4 and dead for IPv6.

**SLA targets.** Every second, the window averages of each member are
compared with every target. A change of the result has to hold for
*Failed probes before down* consecutive evaluations (met → missed) or
*Successful probes before up* evaluations (missed → met), at least three,
before it counts. A member near a threshold therefore does not move
sessions back and forth with every probe.

**Probes measure the member, not the routing table.** Each probe is sent
from the member's own address, using a separate routing table per member
that contains only the member's networks and a default route through its
gateway. The measurement of ISP-B therefore always travels over ISP-B,
whatever the main routing table says, and it keeps working when the default
route of the firewall has been removed or moved.

## SD-WAN rules

### What it is

**SD-WAN rules** steer selected traffic. Each rule matches sessions by
incoming interface, source, destination or internet service, and protocol,
and selects one or more members with one of three strategies:

| Strategy | Selected member |
|---|---|
| Manual | The first alive member in the order of the interface preference. |
| Best quality | The alive member with the best value of the quality criteria in the measured SLA. The current member is kept until another one is better by the link cost threshold. |
| Lowest cost (SLA) | Among the alive members that meet every required SLA target, the one with the lowest cost; the preference order breaks ties. If no member meets the targets, the first alive member in preference order is used. With **Load balancing**, all members meeting the targets share the sessions. |

If every member of a rule is dead, its sessions are distributed over the
alive members of the same zones, as by the implicit rule (source IP).

### How it works

When a firewall policy accepts a new session to an SD-WAN zone, the rules
are checked from the top of the list down. Rules for the other IP version
and rules whose incoming interface does not match are skipped. The first
rule that matches selects the member; sessions that match no rule follow
the implicit rule (see [The implicit rule](#the-implicit-rule-and-load-balancing)).

With **Lowest cost (SLA)** and **Load balancing**, the session is assigned
to one of the qualifying members with one of these methods:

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
otherwise; they are re-evaluated every 5 seconds and switch to another
member only when it is lower by 20 %.

### Configuration example

The rule *Office web* sends web traffic of the office over the cheapest link
that meets target 1 of the SLA *Internet*, and spreads it over every link
that meets it:

1. On the **SD-WAN Rules** tab, click **Create New**.
2. **Name**: Office web; **IP Version**: IPv4.
3. **Source > Address**: Office LAN. **Destination > Protocol**: HTTP,
   HTTPS.
4. **Interface selection strategy**: Lowest cost (SLA).
5. **Interface preference**: ISP-A, then ISP-B.
6. **Required SLA target**: Internet, target 1.
7. **Load balancing**: on; **Load balancing method**: Source IP.
8. Click **Save**. The rule is added at the end of the list; drag it to its
   position.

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
| Internet service | Internet services from the [Internet Service Database](security-profiles/internet-service-database.md); they replace the destination address and protocol. |
| Protocol | Services and service groups; any protocol when empty. |
| Negate destination | Under **Advanced Options**. Matches every destination except the selected entry. |
| Interface selection strategy | **Manual**, **Best quality** or **Lowest cost (SLA)**. |
| Interface preference | Members in order of preference. Drag them or use the arrows to change the order. |
| Zone preference | Zones whose members follow the listed members, ordered by their fallback priority. A rule needs at least one member or zone. |
| Measured SLA | Best quality: the performance SLA whose measurements decide. It must measure the rule's IP version. |
| Quality criteria | Best quality: **Latency**, **Jitter** or **Packet Loss**. |
| Link cost threshold (%) | Best quality, under **Advanced Options**: switch only when another member is better by this percentage, default 10. |
| Required SLA target | Lowest cost: one or more SLA targets (performance SLA and target number). A member qualifies when it meets all of them. |
| Load balancing | Lowest cost: spread the sessions over all members meeting the SLA instead of using only the cheapest one. |
| Load balancing method | Lowest cost with load balancing, see the table above. |
| Effective shares | Read-only: the shares of the rule's members, or whether the bandwidth methods compare utilisation or absolute rates. |

The other two rules of the example:

| Field | *Guest traffic on ISP-B* | *Voice on best link* |
|---|---|---|
| Incoming interface | Guest | Voice |
| Interface selection strategy | Manual | Best quality |
| Interface preference | ISP-B, ISP-A | ISP-A, ISP-B |
| Measured SLA | | Internet |
| Quality criteria | | Jitter |
| Link cost threshold | | 10 % |

Guest sessions use ISP-B and move to ISP-A only while ISP-B is dead.
Telephony uses the link with the lower jitter.

### Result

![SD-WAN rules with the implicit rule at the end](../assets/screenshots/sd-wan/rules.png)

The list shows the rules in evaluation order with their source,
destination, members in order of preference, the selection **Criteria**, the
performance SLA and the protocol. The members currently selected are framed
in green, dead members are struck through. The row of the implicit rule at
the end shows its algorithm and the members it currently uses.

In the example, *Office web* uses only ISP-A: ISP-B misses target 1, so it
does not qualify for load balancing. *Guest traffic on ISP-B* uses ISP-B, its
first preference. *Voice on best link* uses ISP-A, which has the lower
jitter.

The **SD-WAN routes** button (list icon) above the list opens a panel with,
for every rule and IP version, the member that new sessions are currently
steered to and the reason, for example *preferred member alive*, *lowest
cost meeting the SLA*, *no member meets the SLA*, *kept, not better by the
threshold* or *preferred member dead*.

### Why it works

**Steering on the admitting rule.** A firewall policy to an SD-WAN zone is
compiled into an admission step that calls a small, separate rule set for
that policy and incoming interface. This rule set contains one entry per
SD-WAN rule that can apply (same IP version, matching incoming interface),
in list order, and the implicit rule last. Each entry combines the match of
the policy with the match of the SD-WAN rule and carries a *route-to* to the
selected member's gateway, or to a pool of members for load balancing. The
first entry that matches admits the session and stores the route in the
session state. That is why:

- a session needs both: the policy must accept it, and only then does the
  SD-WAN rule choose its link;
- a session keeps its member for its whole life, in both directions;
- a change of selection replaces only these small rule sets, so it takes
  effect for new sessions at once without touching established ones.

**Routing scope.** A policy such as *LAN to Internet* must not send traffic
for internal networks to a provider. Before the SD-WAN entries, every
steering rule set passes, unsteered, destinations in the networks of the
interfaces that are not members (LAN, DMZ, VPN tunnels) and in the private
and link-local ranges (the private IPv4 ranges of RFC 1918, IPv4 and IPv6
link-local addresses, and IPv6 unique local addresses). Such traffic follows the routing
table, as if the zone were not involved.

**Order of the path decisions.** The firewall decides the path of a
forwarded session in this order:

1. [Policy routes](routing.md#policy-routes): a match with **Forward
   Traffic** sends the session to the route's gateway, and SD-WAN does not
   steer it. **Stop Policy Routing** ends the policy route lookup and hands
   the session on.
2. SD-WAN rules, then the implicit rule, for sessions accepted by a policy
   to an SD-WAN zone.
3. The routing table, for everything else.

**Hysteresis.** Best quality compares the current member with the best one
and switches only when the difference exceeds the link cost threshold (at
least 1 ms for latency and jitter and 0.5 percentage points for loss), so two
links with similar values do not alternate. Lowest cost uses the SLA target
results, which themselves change only after the hold described under
[Performance SLAs](#performance-slas).

**Source-Destination IP.** The pf packet filter can not hash several
outgoing interfaces by address, so the destination address space is divided
into ranges, weighted by the member shares, and each range is routed to one
member. Every client reaches a given destination through the same member.

## The implicit rule and load balancing

### What it is

The **implicit rule** is always the last row of the SD-WAN rules. It
distributes all sessions that no SD-WAN rule matched over the alive members
of the policy's zone.

### How it works

| Algorithm | Behaviour |
|---|---|
| Source IP | A client stays on one member (default). |
| Sessions | New sessions are distributed by the member weights. |
| Spillover | New sessions use the first member in fallback priority order until its spillover threshold is exceeded, then the next one. When every member is over its threshold, the sessions are distributed over all of them. |
| Source-Destination IP | The destination addresses are split into ranges, one member each. |
| Volume | New sessions go to the member that is furthest below its volume ratio of the measured traffic. |

### Configuration example

1. On the **SD-WAN Rules** tab, edit the row of the implicit rule at the end
   of the list.
2. **Load balancing algorithm**: Source IP. Click **Save**.

In the example, both interfaces have an estimated bandwidth, so the weights
follow the estimates; ISP-A receives five sessions for every one on ISP-B.

### Result

The implicit row of the rules list shows *Source IP* and, while both
members are alive, both members framed in green. Each LAN client is
assigned to one member and stays on it, so web sites that bind a login to
the client address keep working.

### Why it works

Source IP uses a round-robin pool with sticky source addresses: the first
session of a client picks the next member in the pool, and later sessions of
the same client follow it while the client has sessions. Weights are
applied by listing a member several times in the pool. Spillover and Volume
select a single member and move new sessions when the measured throughput
(measured from the interface counters) crosses a threshold or a
share. If every member of the zone is dead, the implicit rule uses all
members, because no better choice exists.

## Failover

### What happens

```mermaid
sequenceDiagram
    participant C as Guest client
    participant F as boundgate
    participant B as ISP-B (port3)
    participant A as ISP-A (port2)
    C->>F: New session (rule Guest traffic on ISP-B)
    F->>B: Session leaves through ISP-B
    Note over F,B: ISP-B stops answering
    F-xB: Probes of SLA Internet lost (5 in a row)
    Note over F: ISP-B dead: selections recomputed,<br/>sessions through ISP-B ended
    C->>F: Client reconnects
    F->>A: New session leaves through ISP-A
    Note over F,B: ISP-B answers again
    F->>B: 5 probes answered in a row
    Note over F: ISP-B alive: new sessions<br/>of the rule use ISP-B again
```

```mermaid
flowchart TD
    A(["Probe lost or link down"]) --> B{"Failed probes before down<br/>reached, or link down?"}
    B -- no --> A
    B -- yes --> C["Member dead for this IP version<br/>(event: member is now dead)"]
    C --> D["Selections recomputed:<br/>rules, implicit rule, default route"]
    D --> E["Steering rule sets of the changed<br/>policies replaced"]
    D --> F["Sessions routed through the<br/>dead member ended"]
    D --> G{"Default route to the zone<br/>held by this member?"}
    G -- yes --> H["Default route moved to the next<br/>alive member at once"]
    E --> I(["New sessions use alive members"])
    F --> I
    classDef decision stroke:#C03E14,stroke-width:2px
    class B,G decision
```

### Configuration example

Failover needs no configuration of its own. It follows from:

- every member being covered by a performance SLA with **Update static
  route** on;
- the timing of that SLA (check interval, probe timeout, failed and
  successful probes);
- for the firewall's own traffic, a [default route to the
  zone](#traffic-of-the-firewall-itself).

To fail over faster, shorten the check interval or lower *Failed probes
before down*; to ignore short interruptions, raise them.

### Result

In the demo network, ISP-B was made to drop all traffic. The member was
declared dead about 6 seconds later (five lost probes at one per second),
the rule *Guest traffic on ISP-B* moved to ISP-A, and the sessions through
ISP-B were ended. After the provider answered again, ISP-B was alive after
five answered probes, about 5 seconds, and new guest sessions used it again.

![SD-WAN Zones tab with ISP-B dead for IPv4 and IPv6](../assets/screenshots/sd-wan/failover-zones.png)

![SD-WAN rules while ISP-B is dead: ISP-B struck through, ISP-A selected by every rule](../assets/screenshots/sd-wan/failover-rules.png)

![SD-WAN dashboard widget with one of two members alive](../assets/screenshots/sd-wan/failover-widget.png)

**Log & Report > Events**, filtered by the event type SD-WAN, records each
step: the health checks declaring the member dead, the SLA targets missed,
the member state, the rule member change and the ended sessions.

![Events of the failover: health check member dead, SLA target missed, sessions of a dead member ended, SD-WAN rule member changed, member dead](../assets/screenshots/sd-wan/failover-events.png)

| Event (Log Description) | Logged when |
|---|---|
| Health check member dead / alive | A performance SLA changes the state of a member |
| SLA target missed / met | A member's result for an SLA target changes (after the hold) |
| Member dead / alive | The combined state of a member for an IP version changes |
| SD-WAN rule member changed | A rule now selects another member |
| Sessions of a dead member ended | The sessions through a member that died were ended |
| SD-WAN default route changed | The default route to the zone moved to another member |

### Why it works

**Detection time** is roughly *Failed probes before down* × *check
interval*, plus up to one *probe timeout* for the last probe. With the
defaults (500 ms, 5 failures, 500 ms timeout) a dead link is detected in
about 3 seconds; a link that goes down or loses its address is dead within a
second.

**New sessions** move as soon as the selections are recomputed, which
happens immediately after a state change (at most every 2 seconds).

**Existing sessions** carry the route of the dead member in their state.
They could not continue anyway: their packets would leave through a dead
link, and with NAT their source address belongs to that link. The firewall
therefore ends every session that was routed to the gateway of the member
that died. Clients notice a reset or time-out and open a new session, which
is steered to an alive member. Sessions that do not use the member, such as
management sessions to the firewall, are not affected.

**Recovery** affects new sessions only. A recovered member is used by new
sessions after *Successful probes before up* answered probes; sessions that
moved to another member during the outage stay there until they end. The
default route to the zone returns to a recovered member only after it has
been alive for 60 seconds, so a flapping link does not move the firewall's
own traffic back and forth.

**Partial degradation** (the link is up but slow or lossy) does not make a
member dead. It changes the SLA target results, which moves the sessions of
*Lowest cost (SLA)* rules, and the measured values, which moves *Best
quality* rules. *Manual* rules and the implicit rule react only to dead
members.

## NAT and IPv6 with SD-WAN

### What it is

Sessions to the internet usually need source NAT to the address of the link
they leave through. With SD-WAN that link is decided per session, so the
NAT has to follow the member.

### How it works

- **Policy-based NAT** (the default NAT mode): a policy with **NAT** on and
  **Use Outgoing Interface Address** translates each session to the address
  of the member it leaves through: 203.0.113.2 via ISP-A, 198.51.100.2 via
  ISP-B. With **Use Dynamic IP Pool**, give each member its own
  [IP pool](objects.md#ip-pools) with the **Associated interface** set to
  that member; a pool translates only towards its interface.
- **Central SNAT**: a Central SNAT rule with the zone as outgoing interface
  applies on each member, with the address of that member. An IP pool with an
  associated interface limits the rule to that member; on the other members
  the next matching rule applies. See [NAT](central-snat.md).
- **IPv6**: each provider usually assigns its own prefix. A LAN prefix
  routed by ISP-A is not accepted by ISP-B, so IPv6 sessions through a member
  that does not own the client's prefix need NAT66 to the member's address,
  or prefix translation with an IPv6 pool per member.
- **NAT64**: sessions of a NAT64 policy to an SD-WAN zone are translated on
  one member: the member that holds the IPv4 default route, or the next alive
  member when that one is dead. When this member changes, the policies are
  reloaded so that the translation follows. NAT64 sessions are not
  distributed by SD-WAN rules.

### Why it works

The outgoing part of a policy exists once per member (see
[SD-WAN zones and members](#sd-wan-zones-and-members)), and source NAT is
attached to it. pf evaluates it on the interface the packet really leaves,
after the *route-to* of the admission has chosen the member, so the
translation always matches the link. Replies come back to the translated
address on the same link and are matched to the session.

NAT64 is different: the address family is translated when the packet
arrives, and the translated packet is forwarded without a second outbound
rule pass. The firewall therefore fixes one member per NAT64 policy and
routes the translated packets to it, instead of choosing per session.

## Traffic of the firewall itself

### What it is

DNS lookups, updates, VPN connections and other traffic that the firewall
sends itself are not accepted by firewall policies, so SD-WAN rules do not
apply to them. They follow the routing table.

### How it works

A **default route to the zone** lets this traffic follow the best alive
member. Edit the default route in **Network > Static Routes** and select the
zone *SD-WAN* as its interface (see
[Static Routes and Policy Routes](routing.md#the-default-route)). The
firewall then installs the gateway of one member as its default gateway:
the alive member with the lowest fallback priority, then the lowest cost,
then the first in port order.

### Result

In the example, the default route uses ISP-A. When ISP-A dies, the default
route moves to ISP-B at once (event *SD-WAN default route changed*), and the
firewall's DNS queries and update checks continue through ISP-B. After ISP-A
has been alive for 60 seconds, the default route returns to it.

### Why it works

The kernel routing table can hold one default route per IP version. The
SD-WAN service replaces it with the gateway of the best alive member when
the current one dies, and puts the configured order back after the
hold-down. If every member is dead, the current default route is kept,
because removing it would not restore connectivity. Probes are not affected
by these changes, since they use their own routing tables per member.

## Proxy-based policies and inspected traffic

### How it works

- **Flow-based inspection** (intrusion prevention, application control and
  the flow-based security profiles) inspects the packets of a steered
  session without changing its path: the inspection and the *route-to* are
  attached to the same admitting rule, and inspected packets continue on the
  member stored in the session.
- **Proxy-based policies** end the client's connection at the firewall's
  proxy, which opens its own connection to the server. These proxy
  connections are steered by the SD-WAN rules too, and translated to the
  address of the member they leave through. Conditions on destination,
  internet service and protocol apply to them. Conditions on the source
  address or the incoming interface do not, because the client is not
  visible on the proxy's connection; a rule with such a condition is skipped
  for proxied traffic.

### Why it works

The proxy's connections originate on the firewall. To recognise the
connections that belong to a proxy-based policy to an SD-WAN zone, the
proxy marks them with a type-of-service value per listener; outbound
steering rules for the proxy match that mark and the SD-WAN rule's
destination and protocol, and route the connection to the selected member
with source NAT to its address. Load balancing over several members is
applied per connection, weighted by the member shares. Methods based on the
source address have no effect here, since the proxy is the only source.

## Monitoring

- **Network > SD-WAN:** member state, throughput and utilisation on the
  **SD-WAN Zones** tab; latency, jitter and packet loss on the
  **Performance SLAs** tab; the current selection of every rule in the rules
  list and under **SD-WAN routes** on the **SD-WAN Rules** tab.
- **Dashboard > Status:** the **SD-WAN** widget lists each member with its
  state (alive, partly alive when only one IP version is alive, dead or
  disabled) and the worst latency, jitter and packet loss measured by its
  performance SLAs. It links to the Performance SLAs tab.

  ![SD-WAN dashboard widget with both members alive](../assets/screenshots/sd-wan/dashboard-widget.png)

- **Dashboard > Routing Monitor:** the route of the zone and the member it
  currently uses.
- **Log & Report > Events:** the SD-WAN events listed under
  [Failover](#failover).
- **Log & Report > Forward Traffic:** the outgoing interface of each logged
  session shows the member it used.
- **Network > Diagnostics > Route Lookup:** for a source, destination and
  port, the firewall policy, the SD-WAN rule and the member a new session
  would use, with the reasons for the members not used (see
  [Network Diagnostics](diagnostics.md#route-lookup)).

## Verification

1. Check that every member is **alive** on the **SD-WAN Zones** tab and in
   the dashboard widget, and that no member shows **not measured**.
2. On the **SD-WAN Rules** tab, check that each rule selects the expected
   member; open **SD-WAN routes** for the reasons.
3. Run a **Route Lookup** for a client and destination that should match a
   rule, and check the rule and member it reports.
4. Generate traffic that matches a rule and look at the outgoing interface
   of the session in **Log & Report > Forward Traffic**.
5. Check failover by disconnecting one link: after the configured number of
   failures the member turns **dead**, the events show the member change and
   the ended sessions, and new sessions use the other member. After the link
   returns and the restore count is reached, the member is **alive** again
   and new sessions use it as before.

## Limitations

- SD-WAN steers sessions accepted by firewall policies whose outgoing
  interface is an SD-WAN zone. Traffic of the firewall itself follows the
  routing table (or the default route to the zone).
- Destinations in private and link-local ranges and in the networks of
  non-member interfaces are never steered; they follow the routing table.
- A session keeps its member for its lifetime; changed measurements affect
  new sessions only. Sessions through a member that dies are ended.
- With proxy-based firewall policies, rules with a source address or
  incoming interface condition do not apply to the proxy's connections;
  conditions on destination, internet service and protocol do.
- Source-Destination IP assigns members by destination address only.
- NAT64 sessions are translated on one member per policy, not distributed
  by SD-WAN rules.
- A member interface can not be used on its own in firewall policies and
  Central SNAT rules; use the zone.

## Related guides

- [Static Routes and Policy Routes](routing.md)
- [Interfaces & Zones](interfaces-zones.md)
- [Firewall Policy](firewall-policy.md)
- [NAT](central-snat.md)
- [Objects](objects.md)
- [Traffic Shaping](traffic-shaping.md)
- [Network Diagnostics](diagnostics.md#ping-traceroute-and-dns-lookup): ping and traceroute through a chosen member
