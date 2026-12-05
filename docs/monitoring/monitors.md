# Monitors

**Menus:** Dashboard > DHCP Monitor, Routing Monitor, Traffic Shaping
Monitor, Load Balance Monitor, WiFi Clients

The monitors show the live state of one function each. They read the running
system; actions on a monitor that change configuration need Read/Write on
the menu area that holds it (see
[admin profiles](../guides/system/administrators.md#admin-profiles-and-areas)).

Other monitors have their own pages:

- [Firewall User Monitor](firewall-user-monitor.md) and
  [Detected Devices](detected-devices.md);
- IPsec, OpenVPN and WireGuard monitors and the VPN map:
  [VPN monitors and VPN Map](../guides/vpn/monitors.md).

Lists on the monitors share the same tools: a search field, column choice,
grouping views and **Export** as CSV.

## DHCP Monitor

**Dashboard > DHCP Monitor** shows the address pools of the DHCP servers and
their leases.

The cards at the top show one entry per interface with a DHCP server: the
used addresses of the IPv4 pool (*1 / 20 (5%)*), the reserved addresses, and
the IPv6 mode (a pool, *SLAAC (no pool)*, *SLAAC + DNS (no pool)*, *Relay
(no pool)* or *Off*). Clicking a card shows only the leases of that interface.

| Column | Content |
|---|---|
| Device | Host name sent by the client, or the name of its reservation |
| IP | Leased or reserved address |
| Interface | Interface of the DHCP server |
| Status | *Leased*, *Reserved* or *Expired* |
| MAC | Hardware address of the client |
| Reserved | Name of the address reservation, when there is one |
| Expires | End of the lease |

The filter field accepts terms such as `interface:LAN`, `status:leased`,
`ip:192.0.2.0/24`, `mac:02:00:*` or `expires<1h`. Views group by interface or
IP version.

| Action | Effect |
|---|---|
| Reserve | Creates an IP address assignment rule for the selected lease, so the client always gets this address. Needs Network Read/Write. |
| Revoke | Releases the selected leases. The DHCP server restarts for a moment; the client is refused at its next renewal and asks for a new lease at once (a reserved client gets its reserved address again). |
| DHCP settings | **Authoritative DHCP server**: this firewall is the only DHCP server on its networks, and requests for unknown or released leases are refused at once. |

The DHCP server itself is configured per interface in **Network >
Interfaces**.

## Routing Monitor


**Routing Table** lists the active routes. The cards count the routes by type
(Connected, Static, SD-WAN Zone, Blackhole, Kernel, Local) and by interface;
clicking a card filters the list.

| Column | Content |
|---|---|
| Network | Destination network, grouped by IP version |
| Gateway IP | Next hop, or 0.0.0.0 / :: for connected networks |
| Interfaces | Outgoing interface |
| Distance | Administrative distance; the route with the lowest distance is used |
| Type | Connected, Static, SD-WAN Zone, Blackhole, Kernel or Local; *standby* marks a route that is configured but not active (for example its interface or gateway is down) |
| Flags | Route flags of the system |

**Show local addresses** adds the firewall's own addresses.

**Policy Routes** lists the policy routes in their order with **Hit Count**
(packets, bytes, active sessions). *not used* marks a policy route that no
firewall policy admits traffic for, or whose gateway is not available.

## Traffic Shaping Monitor

**Dashboard > Traffic Shaping Monitor** shows the live use of the shapers.
The **Cards** layout shows a download and an upload dial per shaper with the
current rate against the maximum bandwidth, the busiest address or policy and
the peak of the last five minutes; *at the limit* marks a shaper that is
holding traffic back. **Table** lists the same values per shaper and class.
The live sessions of a shaper are listed with their bytes down and up.

The monitor is read only. Shapers and shaping policies are configured in
**Policy & Objects > Traffic Shaping**.

## Load Balance Monitor

**Dashboard > Load Balance Monitor** lists the real servers of each virtual
server.

| Column | Content |
|---|---|
| Real Server | Address and port |
| Status | *Up*, *Down*, *Up, failing*, *Down, recovering*, *Maintenance*, *Draining* or *Up (no check)* |
| Mode | Active or Standby |
| Health Check | Result of the last health check, for example *L7OK: Layer7 check passed* |
| Response Time | Time of the last check |
| Last Change | Time since the last status change |
| Sessions, Total Sessions | Current and total sessions |
| Bytes | Traffic to and from the server |
| Down Count | How often the server went down |

| Action | Effect |
|---|---|
| Mark as Up | Return a server from maintenance or draining to normal operation. |
| Drain | Send no new sessions to the server; existing sessions continue. |
| Maintenance | Take the server out of service. |

The actions need Policy & Objects Read/Write. Virtual servers and health checks
are configured in **Policy & Objects > Virtual Servers** and **Health Check**.

## WiFi Clients

**Dashboard > WiFi Clients** lists the wireless clients of the managed access
points with signal, band, SSID and traffic, and can disconnect or block a
client. It is described in the
[WiFi Controller guide](../guides/wifi-controller/managed-aps-clients.md#wifi-clients).

## Verification

1. **DHCP Monitor**: a client that was just connected appears as *Leased*.
2. **Routing Monitor**: the default route points at the expected gateway, and
   routes of interfaces that are down are marked *standby*.
3. **Load Balance Monitor**: every real server is *Up* with a passed health
   check.

## Related pages

- [Dashboards](dashboards.md)
- [Logs and reports](logs.md)
- [SD-WAN](../guides/sd-wan.md)
