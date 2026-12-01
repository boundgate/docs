# Static Routes and Policy Routes

**Menu:** Network > Static Routes, Network > Policy Routes, Dashboard > Routing Monitor

The firewall forwards traffic by its routing table. Networks that are
directly attached to an interface are known automatically; every other
destination needs a route. **Static routes** add those destinations,
including the default route to the internet. **Policy routes** override the
routing table for selected traffic: they send matching sessions to a chosen
gateway regardless of their destination route. The **Routing Monitor** shows
the routes the firewall currently uses and how often each policy route
matched.

## Concepts

### How the outgoing path is chosen

For a new session that passes the firewall, the outgoing path is decided in
this order:

1. **Policy routes**, from the top of the list down. The first matching
   policy route decides: it either forwards the session to its gateway or
   ends the policy route lookup.
2. **SD-WAN rules**, when the session is accepted by a firewall policy whose
   outgoing interface is an SD-WAN zone (see [SD-WAN](sd-wan.md)).
3. **The routing table**: the most specific route to the destination.

Routing decides the path, but it does not allow anything: a firewall policy
must still accept the traffic for the pair of incoming and outgoing
interfaces (see [Firewall Policy](firewall-policy.md)).

### Destinations, distance and priority

A static route consists of a destination network, the outgoing interface
and the next hop (gateway). Of several routes to the same destination, the
one with the lowest **administrative distance** is installed; the others are
kept as **standby** and take over when the installed one is removed or
disabled. Routes with the same destination and the same distance are not
accepted: give one of them a higher distance. The **priority** breaks ties
between routes of equal distance in the system routing table and rarely
needs changing.

### The default route

A route to `0.0.0.0/0` (IPv4) or `::/0` (IPv6) is a default route. It
selects the default gateway of the firewall for that IP version: the gateway
of the enabled default route with the lowest distance. Further default
routes are standby.

A default route can point to an **SD-WAN zone** instead of an interface. The
firewall's own traffic and traffic that is not steered by SD-WAN then use
the best member of the zone, in the order of the members' fallback
priority and cost, and move to another member when the selected one fails.
Sessions accepted by firewall policies to the zone are distributed by the
SD-WAN rules.

### Protection against losing access

A change to the default route can cut off the connection to the web
interface. After a change that alters the installed default route, the
**Static Routes** page shows a banner with a countdown. Click **Keep** to
confirm the change. If the change is not confirmed within two minutes, the
previous routing is restored.

## Static routes

**Menu:** Network > Static Routes

![Static routes with the default route, the standby default route and the route to the branch office](../assets/screenshots/routing/static-routes.png)

The page has a tab for **IPv4** and for **IPv6**. The list shows:

| Column | Description |
|---|---|
| Destination | Destination network or named address. A default route is marked as such. |
| Gateway IP | Next hop. For a route to an SD-WAN zone, the gateways of the zone's members with their health state. |
| Interface | Outgoing interface, SD-WAN zone, tunnel or **Blackhole**. |
| Status | **Enabled**, **Disabled**, **Enabled / standby** (another route to the destination has a lower distance) or **Enabled / no gateway** (the gateway of the interface is not known yet, for example before a DHCP lease). |
| Distance, Priority | Hidden by default; can be shown from the column menu. |
| Comments | Free text. |

### Create a static route

1. Go to **Network > Static Routes** and choose the **IPv4** or **IPv6**
   tab.
2. Click **Create New**. The destination of a new route is the default
   route (`0.0.0.0/0` or `::/0`); replace it for any other destination.
3. Choose the **Destination** type and enter the network or select a named
   address.
4. Select the **Interface**.
5. Enter the **Gateway Address**, or choose **Dynamic** to use the gateway
   the interface already has.
6. Adjust the **Administrative Distance** if the route is a backup for
   another route to the same destination.
7. Click **Save**. The route is applied immediately. If the installed
   default route changed, confirm it with **Keep** in the banner.

![Editing the standby default route through ISP-B](../assets/screenshots/routing/static-route-edit.png)

| Field | Description |
|---|---|
| Destination | **Subnet**: a network in CIDR notation, for example `198.51.100.128/25`; `0.0.0.0/0` or `::/0` is the default route. **Named Address**: an address object of the type host or network; one route is created for each of its entries of the tab's IP version. Internet services are not available as route destinations; use an SD-WAN rule or a policy route for them. |
| Gateway Address | **Specify**: the IPv4 or IPv6 address of the next hop. It must lie in a network of the selected interface and must not be an address of the firewall. **Dynamic**: the gateway of the interface, whether configured statically or learned through DHCP, PPPoE or router advertisements. Not shown for tunnel interfaces without a remote tunnel address, for SD-WAN zones and for Blackhole. |
| Interface | The outgoing interface, an IPsec or WireGuard tunnel interface, an SD-WAN zone (its members carry the traffic) or **Blackhole** (matching traffic is discarded). A default route can not be a blackhole route. Interfaces that are members of an SD-WAN zone can be used directly in static routes. |
| Gateways | Shown for an SD-WAN zone: the gateways of the zone's members and their health. The member that carries the firewall's own traffic is marked. |
| Administrative Distance | 1 to 255, default 10. Of several routes to the same destination the lowest distance is installed. |
| Comments | Free text shown in the list. |
| Status | **Enabled** or **Disabled**. A disabled route is kept but not installed. |
| Priority | Under **Advanced Options**. Tie-break among routes with the same distance in the system routing table; lower is preferred. Default 1 for IPv4 and 1024 for IPv6. |

The panel on the right summarises how default routes and routes to an
SD-WAN zone behave and links to the Routing Monitor and the SD-WAN page.

### Working with the list

Right-click a route, or use the buttons above the list, to edit, clone,
enable, disable or delete it. Cloning opens the editor with a copy of the
route, which is useful for the IPv6 counterpart of an IPv4 route or for a
backup route with a higher distance.

## Policy routes

**Menu:** Network > Policy Routes

![Policy routes in evaluation order](../assets/screenshots/routing/policy-routes.png)

Policy routes select the path of traffic by more than its destination: the
incoming interface, the source, the protocol and ports, or the type of
service byte. They apply to traffic passing the firewall, not to traffic
the firewall sends itself.

The page has the tabs **Routing Policy** (IPv4) and **IPv6 Routing Policy**.
Policy routes are checked in the order of the list, the first match decides.
Drag a row to change the order. The list shows the sequence number, the
incoming and outgoing interface, source, destination, protocol and the
**Hit Count** (packets, bytes and active sessions of the route). A route
marked **not used** does not take effect, because no firewall policy accepts
traffic on its incoming interface or its gateway is not available.

### Actions

- **Forward Traffic:** matching sessions are sent to the gateway of the
  route. A firewall policy must still accept the traffic from the incoming
  interface to the route's outgoing interface; source NAT is applied on the
  interface the traffic really leaves.
- **Stop Policy Routing:** matching sessions leave the policy route lookup
  and are routed by the SD-WAN rules or the routing table. Place such a route
  above a broader Forward Traffic route to exempt part of its traffic.

### Create a policy route

1. Go to **Network > Policy Routes** and choose the **Routing Policy** or
   **IPv6 Routing Policy** tab.
2. Click **Create New**.
3. Under **If incoming traffic matches**, select the **Incoming Interface**
   and the conditions the traffic must meet.
4. Under **Then**, choose the **Action**. For **Forward Traffic**, select
   the outgoing interface and the gateway.
5. Click **Save**. The route is added at the end of the list and applied
   immediately. Drag it to its position in the list.

![Policy route that sends HTTPS of the Admin PC through ISP-B](../assets/screenshots/routing/policy-route-edit.png)

**If incoming traffic matches:**

| Field | Description |
|---|---|
| Incoming Interface | One or more interfaces the traffic arrives on (required). |
| Source Address | Address objects, networks or countries; *all* when empty. |
| Negate source | Under **Advanced Options**. Matches every source except the selected entry; needs a single entry (use an address group for several addresses). |
| Destination Address | Address objects, networks or countries; *all* when empty. Hidden while internet services are selected. |
| Internet Service | Instead of destination addresses: the addresses and ports of internet services from the [Internet Service Database](objects.md). |
| Negate destination | Under **Advanced Options**. Matches every destination except the selected entry. |
| Protocol | **TCP**, **UDP**, **SCTP**, **ANY** or **Specify** (an IP protocol number from 0 to 255; 0 is any). |
| Source ports, Destination ports | For TCP, UDP and SCTP: a port range from the first to the last port (0 to 65535 matches every port). |
| Type of service | A hexadecimal byte such as `0xb8`; together with the **Bit Mask**, matches the bits set in the mask. `0x00` with mask `0x00` matches any value. The two ECN bits are not compared, and the mask must cover at least four of the six DSCP bits. |
| Bit Mask | Hexadecimal mask for the type of service, for example `0xfc`. |

**Then:**

| Field | Description |
|---|---|
| Action | **Forward Traffic** or **Stop Policy Routing**. |
| Outgoing Interface | Forward Traffic only. **On**: select the outgoing interface, including SD-WAN member interfaces and tunnel interfaces. **Off**: the interface whose network holds the gateway address. |
| Gateway Address | Forward Traffic only. **Specify**: the next hop address. **Dynamic**: the gateway of the selected outgoing interface (requires the outgoing interface). |
| Comments | Free text shown in the list. |
| Status | **Enabled** or **Disabled**. |

### Policy routes and proxy-based policies

With a proxy-based firewall policy, web sessions end at the firewall's
proxy, and the proxy opens its own connection to the server. The client's
address is not visible on that second connection. A policy route applies to
these proxy connections when it has no source address, source port or type
of service condition, its protocol is TCP or ANY, and its incoming
interfaces cover those of the firewall policy.

## Examples

The examples use the demo configuration: the LAN (port1, 192.0.2.0/25), the
WAN interface of ISP-A (port2, gateway 203.0.113.1), the WAN2 interface of
ISP-B (port3, gateway 198.51.100.1) and the IPsec tunnel *Branch-Office* to
the branch network 198.51.100.128/25.

### Default route with a backup

| Route | Destination | Interface | Gateway | Distance |
|---|---|---|---|---|
| Primary | 0.0.0.0/0 | WAN | 203.0.113.1 | 10 |
| Backup default route through ISP-B | 0.0.0.0/0 | WAN2 | 198.51.100.1 | 20 |

The route through ISP-A is installed; the route through ISP-B is listed as
standby. Disabling the primary route installs the backup route and shows
the confirmation banner. To switch between several internet links
automatically, depending on their health, add them to an SD-WAN zone and
point the default route to the zone instead.

### Route to a network behind a tunnel

| Field | Value |
|---|---|
| Destination | Subnet, 198.51.100.128/25 |
| Interface | Branch-Office |
| Gateway Address | Dynamic |
| Comments | Branch office network through Branch-Office |

Route-based IPsec tunnels and WireGuard interfaces carry traffic only for
the networks routed to them. See [Site-to-site tunnels](vpn/ipsec/site-to-site.md).

### Sending one host's traffic through the second link

The demo has two policy routes on the LAN, in this order:

| Seq. | Incoming | Matches | Action |
|---|---|---|---|
| 1 | LAN | Destination *Branch LAN* | Stop Policy Routing |
| 2 | LAN | Source *Admin PC*, TCP, destination port 443 | Forward Traffic, WAN2, gateway 198.51.100.1 |

HTTPS of the Admin PC leaves through ISP-B; its traffic to the branch office
still follows the static route through the tunnel, because the first route
ends the policy route lookup for that destination. The firewall policy
*LAN to Internet* (outgoing interface *SD-WAN*, which includes WAN2)
accepts the forwarded traffic.

## Routing Monitor

**Menu:** Dashboard > Routing Monitor

![Routing table in the Routing Monitor](../assets/screenshots/routing/routing-monitor.png)

The **Routing Table** tab lists the routes the firewall currently uses,
grouped by IP version. Above the list, a summary counts the routes per type
and per interface. The columns are:

| Column | Description |
|---|---|
| Network | Destination network. |
| Gateway IP | Next hop, or the interface for directly connected networks. |
| Interfaces | Outgoing interface. For a route to an SD-WAN zone, the member currently used. |
| Distance | Administrative distance of a static route. |
| Type | **Connected** (network of an interface), **Static**, **Blackhole**, **Kernel** (added by the system, for example for VPN), **Local** (an address of the firewall) or **SD-WAN Zone**. Static routes that are not installed are marked **standby** or **no gateway**. |
| Flags | Hidden by default; the routing table flags. |

**Show local addresses** adds the firewall's own addresses; **Refresh**
reloads the table, which also refreshes itself while the page is open.

![Policy routes with their hit counts in the Routing Monitor](../assets/screenshots/routing/routing-monitor-policy.png)

The **Policy Routes** tab lists the policy routes of both IP versions with
their hit counts and active sessions.

## Verification

- **Static routes:** the **Status** column of **Network > Static Routes**
  shows whether a route is installed, standby or waiting for its gateway.
  **Dashboard > Routing Monitor** shows the route that is actually used.
- **Policy routes:** the **Hit Count** grows while matching traffic passes.
  A route without hits that is marked **not used** has no firewall policy
  admitting traffic on its incoming interface.
- **Traffic:** **Log & Report > Forward Traffic** shows the outgoing
  interface of each logged session.
- **Path of a connection:** **Policy Test** in
  [Firewall Policy](firewall-policy.md#verification) shows which policy
  accepts the traffic for the incoming and outgoing interface pair.

## Limitations

- Equal-cost multipath routing is not available: two routes to the same
  destination need different distances. Use [SD-WAN](sd-wan.md) to
  distribute traffic over several internet links.
- Interface zones are not route targets; select the interface itself.
- Internet services can not be the destination of a static route; use a
  policy route or an SD-WAN rule.
- Policy routes apply to traffic passing the firewall, not to traffic of the
  firewall itself.
- The administrative distance decides only between static routes to the
  same destination; a more specific route always wins over a less specific
  one.

## Related guides

- [SD-WAN](sd-wan.md)
- [Interfaces & Zones](interfaces-zones.md)
- [Firewall Policy](firewall-policy.md)
- [IPsec VPN](vpn/ipsec/index.md)
- [Objects](objects.md)
- [Diagnostics](diagnostics.md#route-lookup): Route Lookup for a destination
