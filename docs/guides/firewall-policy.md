---
description: "Create firewall policies in Boundgate: incoming and outgoing interface, addresses, services, action, security profiles, NAT and logging, evaluated in order."
---

# Firewall Policy

**Menu:** Policy & Objects > Firewall Policy

Firewall policies decide which traffic may pass *through* the firewall. A
policy names the interface the traffic arrives on, the interface it leaves
on, the addresses and services it covers and what happens to it. Inspection
by security profiles and logging are part of the same entry, so one policy
describes a traffic flow completely.

Traffic addressed to the firewall itself, such as management access or VPN
negotiation, is not handled here; see [Local-In Policy](local-in-policy.md).

## Concepts

### Evaluation order

Policies are checked from the top of the list to the bottom. The first policy
that matches a new connection decides; later policies are not consulted. Each
policy has an **ID** (shown in brackets after its name) that sets its
position. Place specific policies above general ones: in the demo
configuration used for the screenshots, *LAN to Internet* (all destinations)
is the last policy, so the more specific policies for the DMZ and the branch
office above it are found first.

A connection that matches no policy is dropped by the **Implicit Deny** entry
at the end of the list. Replies belonging to an accepted connection are
passed automatically and need no policy of their own.

A new installation starts with no forward policies, only the Implicit Deny,
and the policy engine is always on: no traffic passes through the firewall
until a policy accepts it.

### How a new connection is evaluated

```mermaid
---
config:
  flowchart:
    curve: linear
---
flowchart TD
    A([New connection arrives on an interface]) --> D[Destination NAT: a virtual IP maps the destination to the internal server]
    D --> B{Addressed to the firewall itself?}
    B -- yes --> L[Local-In policy]
    B -- no --> R[Routing selects the outgoing interface: policy routes, SD-WAN rules, routing table]
    R --> P[Firewall policies, top to bottom: interfaces, source, destination, service, schedule]
    P --> M{First matching policy}
    M -- ACCEPT --> S[Security profiles inspect the session, flow-based or proxy-based]
    M -- DENY --> X([Dropped, logged with Log Violation Traffic])
    M -- no match --> I([Implicit Deny: dropped and logged])
    S -- allowed --> N[Source NAT: NAT setting of the policy or Central SNAT rule]
    S -- blocked --> Y([Blocked by the profile, security event logged])
    N --> F([Forwarded; the session is tracked and its replies pass])
    classDef decision stroke:#C03E14,stroke-width:2px
    class B,M decision
```

Only the first packet of a connection takes this path. Once a policy accepts
it, the connection is entered in the state table with its translations, and
every later packet of it, in both directions, is matched against that entry
instead of the policy list. This is why replies need no policy of their own,
and why the Bytes / Hits counters of a policy keep growing while the
connections it accepted are open.

Destination NAT comes first, so the policy for a published server sees the
server as the destination: in Central SNAT mode its internal address, in
policy-based NAT mode the virtual IP that the policy names. Routing comes
before the policy check because the outgoing interface is one of the match
criteria. Source NAT is applied last, to traffic that is already accepted, so
source addresses in policies are always the original, internal ones.

### Interfaces in a policy

The **Incoming interface** and **Outgoing interface** of a policy can each
hold one or more of the following:

| Entry | Matches |
|---|---|
| Interface | Traffic on that interface, for example *port4 (DMZ)* |
| [Zone](interfaces-zones.md#zones) | Traffic on any member interface of the zone |
| [SD-WAN zone](sd-wan.md) | Traffic on any SD-WAN member, for example the factory zone *SD-WAN* |
| IPsec tunnel | Traffic through a site-to-site tunnel interface, for example *Branch-Office* |
| Dial-up tunnel | Traffic of the users connected to a remote-access tunnel, for example *Remote-Access* |
| any | Every interface |

For an interface or a tunnel, the outgoing interface is the one the routing
table selects for the destination. When the outgoing interface is an SD-WAN
zone, accepted traffic is sent through the SD-WAN members as the
[SD-WAN rules](sd-wan.md#sd-wan-rules) decide;
[policy routes](routing.md#policy-routes) are evaluated before them. Put policies whose traffic must take
another path, such as a VPN tunnel, above a general policy to the SD-WAN
zone.

An interface that belongs to a zone is selected through the zone. Interfaces
that are zone members are not offered on their own.

### Objects

Policies refer to objects instead of raw values, so a change to an object
applies to every policy that uses it:

| Object | Menu | Used for |
|---|---|---|
| [Addresses and address groups](objects.md#addresses) | Policy & Objects > Addresses | Source and destination (hosts, networks, ranges, host names, countries) |
| [Services and service groups](objects.md#services) | Policy & Objects > Services | Protocols and ports |
| [Schedules](objects.md#schedules) | Firewall: Schedules | Times at which a policy applies |
| Users and user groups | User & Authentication | Source, for identity-based policies |
| [Internet services](objects.md#internet-service-database) | Policy & Objects > Internet Service Database | Destination, for well-known cloud and internet services |

Objects can also be created from inside the policy editor; the picker offers
a **Create** entry for the object type being selected.

### NAT

In the default policy-based NAT mode each ACCEPT policy carries its own
source NAT settings: the **NAT** switch (on for a new policy) translates the
source address to the address of the outgoing interface or to an
[IP pool](objects.md#ip-pools). A published server is a
[virtual IP](objects.md#virtual-ips) under **Policy & Objects > Virtual IPs**,
used as the destination of the policy that allows the traffic to it.

In the optional Central SNAT mode a policy carries no NAT settings apart
from NAT46 / NAT64. Source NAT for accepted traffic comes from the rules in
**Policy & Objects > Central SNAT**, virtual IPs under **Policy & Objects >
DNAT & Virtual IPs** apply on their own, and the policy for a published
server uses the server's internal address as destination. See
[NAT](central-snat.md) for both modes and how to switch between them.

### Security profiles and logging

An ACCEPT policy can attach [security profiles](security-profiles/index.md)
(AntiVirus, Web Filter, DNS Filter, Application Control, IPS, File Filter,
Geo Blocking, SSL Inspection) and choose flow-based or proxy-based
inspection. Logging is set per policy: an ACCEPT policy can log all sessions
or security events only, a DENY policy logs the traffic it blocks.

## The policy list

![Firewall Policy list grouped by interface pair](../assets/screenshots/firewall-policy/policy-list.png)

The list has two views, selected with the view button next to **Export**:

- **Grouped by Interface Pair** puts the policies under a heading per
  incoming and outgoing interface pair, for example
  *Internal → port4 (DMZ)*. The number after the heading is the number of
  policies in the group. Within a group, policies keep their global order.
- **By Sequence** shows all policies as one list in evaluation order, with
  **From** and **To** columns for the interfaces.

![Firewall Policy list By Sequence](../assets/screenshots/firewall-policy/policy-list-sequence.png)

| Column | Content |
|---|---|
| Policy | Name and ID; a disabled policy is shown greyed out |
| From / To | Incoming and outgoing interfaces (By Sequence view) |
| Source / Destination | Address objects, users and internet services; *all* when unrestricted |
| Schedule | *always*, or the schedule that limits the policy |
| Service | Services and service groups; *ALL* when unrestricted |
| Action | ACCEPT or DENY |
| Security Profiles | Attached profiles and the inspection mode |
| NAT / IP Pool | Policy-based NAT: whether the policy translates, and its IP pools. Central SNAT mode: the matching Central SNAT rules (optional column) |
| Log | *All* (all sessions), *Security events*, *Violation* (blocked traffic) or not logged |
| Bytes / Hits | Traffic and packets counted since the last filter reload or counter reset |

Further columns can be shown or hidden with the column button at the right
of the toolbar.

### Working with policies

Select a policy to show its action bar (**Edit**, **Clone**, **Disable**,
**Delete**, **More**), or right-click it for the full menu:

![Context menu of a policy](../assets/screenshots/firewall-policy/policy-context-menu.png)

| Action | Effect |
|---|---|
| Filter by Policy | Shows only this policy |
| Edit | Opens the policy editor |
| Insert | Creates a new policy directly above or below this one |
| Set Status | Enables or disables the policy |
| Delete | Removes the policy |
| Copy / Paste | Copies the policy and pastes the copy above or below another policy |
| Clone | Opens the editor with a copy of the policy |
| Move to... | Moves the policy before another policy or to the end |
| Show matching logs | Opens **Log & Report > Forward Traffic** filtered to this policy |

Policies can also be moved by dragging the handle in front of the name.
Changes are applied to the running firewall when they are saved.

The search field filters the list by any text; the filter button adds
conditions on single columns. **Export** saves the list as CSV or JSON.

## Create a firewall policy

1. Go to **Policy & Objects > Firewall Policy** and click **Create new**.
   To create the policy at a particular position, right-click an existing
   policy and choose **Insert > Policy above** or **Policy below** instead.
2. Enter a **Name** and choose the **Action**.
3. Select the **Incoming interface** and **Outgoing interface**. Click the
   field to open the interface picker, select one or more entries and close
   the picker.
4. Under **Source & Destination**, choose the **IP version** and select the
   **Source**, **Destination** and **Service** objects.
5. For an ACCEPT policy, choose the inspection mode and check the NAT
   settings under **Firewall/Network Options** (in policy-based NAT mode NAT
   is on for a new policy), then choose the security profiles under
   **Security Profiles**.
6. Under **Logging Options**, choose what to log.
7. Click **Save**. The policy is applied immediately.

![New policy: general settings and Source & Destination](../assets/screenshots/firewall-policy/policy-new.png)

![Interface picker of the policy editor](../assets/screenshots/firewall-policy/policy-interface-picker.png)

### General settings

| Setting | Description |
|---|---|
| Name | Short name of the policy (required). It appears in the list and in the logs. |
| Schedule | *always*, or a schedule object; outside the schedule the policy does not match. |
| Action | **ACCEPT** passes the connection and tracks it; **DENY** drops it silently. |
| Incoming interface | Interfaces, zones or tunnels the traffic arrives on (required). |
| Outgoing interface | Interfaces, zones or tunnels the traffic leaves on, as chosen by routing (required). |

### Source & Destination

| Setting | Description |
|---|---|
| IP version | **IPv4 + IPv6** (default), **IPv4** or **IPv6**. Objects that hold no address of the selected version are hidden in the pickers. |
| Source | Address objects and groups, users and user groups (identity-based policies) or internet services. *all* matches every source. |
| Destination | Address objects and groups, host names or internet services. A host name entered here is kept in a managed host object whose addresses follow DNS. |
| Service | Services and service groups. Empty matches all traffic (*ALL*). An internet service as destination brings its own protocols and ports, so the service field is not used then. |
| Negate (source or destination) | Shown when the field holds a single entry: the policy matches everything except that entry. |

### Firewall/Network Options

| Setting | Description |
|---|---|
| Inspection mode | **Flow-based** inspects packets as they pass; **Proxy-based** terminates web connections on the firewall to inspect their content. Profile options that do not apply to the selected mode are hidden. |
| NAT | Policy-based NAT: translates the source address of the accepted traffic; on for a new policy. Central SNAT mode: a note links to the Central SNAT rules that translate this policy's traffic. |
| NAT type | Policy-based NAT, with NAT on: **NAT** (same IP version), **NAT46** or **NAT64**. |
| IP pool configuration | Policy-based NAT, with NAT on: **Use Outgoing Interface Address** or **Use Dynamic IP Pool** (one IPv4 and / or one IPv6 pool). |
| Source port translation | Policy-based NAT, with NAT on: **Always**, **When port conflicts** (default) or **Never**. |
| NAT46 / NAT64 | Central SNAT mode: translation between IPv4 and IPv6 for this policy, **Off** (default), **NAT46** or **NAT64**. |

### Security Profiles

Each profile type is switched on with its toggle and a profile is selected.
The help text under each type explains what it inspects in the selected
inspection mode. **+ Create** opens the profile editor. See
[Security Profiles](security-profiles/index.md).

### Logging Options

![Logging options of a policy](../assets/screenshots/firewall-policy/policy-logging.png)

| Setting | Description |
|---|---|
| Log traffic | ACCEPT policies: **Off**, **Security events** (events of the attached security profiles) or **All sessions**. |
| Log Violation Traffic | DENY policies: logs the connections the policy drops. |
| Comments | Free text shown in the list and in the editor. |
| Enable this policy | A disabled policy stays in the list but is not evaluated. |

## Edit a policy and read its statistics

Open a policy with **Edit**. The right-hand panel
shows the counters of the policy and links to related pages:

![Editing the policy Web server access](../assets/screenshots/firewall-policy/policy-edit.png)

| Counter | Meaning |
|---|---|
| ID | Position of the policy in the evaluation order |
| Hits (packets) | Packets matched by the policy |
| Bytes | Traffic matched by the policy |
| Active sessions | Connections currently open through the policy |
| Evaluations | How often the policy was checked |

Counters start at zero after a filter reload or a counter reset.
**View matching logs** opens the Forward Traffic log filtered to the policy,
and **API Preview** shows the request the form sends when it is saved.

## Implicit Deny

The **Implicit Deny** entry is always the last line of the list and cannot be
moved or deleted. It drops every connection that no policy accepted. Open it
to choose whether the dropped traffic is logged, separately for IPv4 and
IPv6. Both are on by default.

![The Implicit Deny entry](../assets/screenshots/firewall-policy/implicit-deny.png)

## Examples

The examples use the objects of the demo configuration: the zone
*Internal* (LAN and voice VLAN), the zone *Untrusted* (guest VLAN), the DMZ
port, the factory SD-WAN zone *SD-WAN* with the members *ISP-A* and
*ISP-B*, and the IPsec tunnel *Branch-Office*. The demo configuration runs
in Central SNAT mode; the examples give the settings for both NAT modes.

### Internet access for the office

| Setting | Value |
|---|---|
| Name | LAN to Internet |
| Incoming interface | Internal |
| Outgoing interface | SD-WAN |
| Source | Office LAN (192.0.2.0/25, 2001:db8:0:10::/64) |
| Destination | all |
| Service | ALL |
| Action | ACCEPT |
| Log traffic | All sessions |
| NAT (policy-based NAT) | On, **Use Outgoing Interface Address** |

In policy-based NAT mode the policy translates the source to the address of
the outgoing WAN interface. In Central SNAT mode the policy has no NAT
setting; a Central SNAT rule with the outgoing interface *SD-WAN* does the
same translation.

### Publishing a web server in the DMZ

1. Under **Policy & Objects > Virtual IPs** (**DNAT & Virtual IPs** in
   Central SNAT mode), create a virtual IP *Web-Server-VIP* that maps the
   public address 203.0.113.4 on the WAN interface to the web server
   192.0.2.130.
2. In Central SNAT mode, create an address object *Web Server* for
   192.0.2.130 and 2001:db8:0:20::130.
3. Create the policy:

| Setting | Value |
|---|---|
| Name | Web server access |
| Incoming interface | SD-WAN |
| Outgoing interface | port4 (DMZ) |
| Source | all |
| Destination | Policy-based NAT: Web-Server-VIP. Central SNAT mode: Web Server |
| Service | HTTP, HTTPS |
| Action | ACCEPT |

In policy-based NAT mode the virtual IP is applied by the policy that uses
it as destination. Switch NAT off on this policy unless the server should
see the firewall's address as the source. In Central SNAT mode the
virtual IP applies on its own before the policy is checked, so the
destination is the server's internal address.

### Keeping guests away from internal networks

Two policies for the *Untrusted* zone: *Guest internet* accepts the services
of the group *Web Access* and DNS to *SD-WAN*, and *Block guests
to internal* denies everything to *Internal* and the DMZ with **Log
Violation Traffic** on. Without the DENY policy the Implicit Deny drops the
same traffic; the explicit policy documents the intent and keeps its own
counters and log entries.

### Site-to-site traffic

A route-based IPsec tunnel is an interface in the policy pickers. Traffic in
each direction needs its own policy, for example *Head office to branch*
(Internal → Branch-Office, Office LAN → Branch LAN) and *Branch to head
office* (Branch-Office → Internal and port4 (DMZ)). See
[IPsec](vpn/ipsec/site-to-site.md#5-allow-the-traffic).

## Verification

- **Counters:** the Bytes / Hits column and the statistics in the editor
  show whether a policy is used.
- **Logs:** **Show matching logs** in the context menu or **View matching
  logs** in the editor opens **Log & Report > Forward Traffic** with the
  sessions the policy handled.
- **Policy match:** the **Policy match** button above the list opens the
  **Policy Test**, which finds the policy a given connection would match.
  Enter the incoming interface, protocol, source, destination and, if
  needed, ports; the outgoing interface is taken from the routing table
  unless it is set. The result names the matching policy and lists every
  policy above it with the reason it did not match. **Show in list** jumps
  to the policy.

![Policy Test with a connection that only the Implicit Deny matches](../assets/screenshots/firewall-policy/policy-match.png)

## Limitations

- Policies apply to traffic through the firewall only. Traffic to the
  firewall is controlled by [Local-In Policy](local-in-policy.md) and the
  administrative access of each interface.
- Negation of the source or destination applies to a single entry.
- Host names in the destination are resolved periodically; a connection to
  an address the name has only just started to use may be handled by a later
  policy until the next resolution.
- An interface that is a member of a zone can only be used through the zone.

## Related guides

- [Objects](objects.md): addresses, services, schedules, internet services, IP pools and virtual IPs
- [NAT](central-snat.md): policy-based NAT and Central SNAT
- [Local-In Policy](local-in-policy.md): traffic to the firewall itself
- [Interfaces & Zones](interfaces-zones.md), [SD-WAN](sd-wan.md) and [Routing](routing.md): the interfaces a policy names and how the outgoing interface is chosen
- [Traffic Shaping](traffic-shaping.md): bandwidth limits and priorities for the traffic a policy accepts
- [Load Balancing](load-balancing.md): virtual servers as the destination of a policy
- [Diagnostics](diagnostics.md#debug-flow): Debug Flow traces a packet through the policies
- [DHCP](dhcp.md#reservations-and-devices): device address objects from DHCP reservations
