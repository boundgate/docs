# VPN monitors and VPN Map

**Menus:** Dashboard > IPsec Monitor; Dashboard > OpenVPN Monitor;
Dashboard > WireGuard Monitor; Dashboard > VPN Map

Each VPN type has a monitor on the Dashboard that shows the live state of its
tunnels and connected users. The VPN Map shows all tunnels of the
three types on a world map. The monitors refresh themselves while they are
open; the **Refresh** button updates them at once.

Viewing a monitor needs the matching Dashboard privilege. Actions that change
a tunnel (bring up, bring down, end a session) also need read-write access to
VPN in the administrator's profile.

## Common features

The monitors use the same list as the configuration pages:

- **Summary cards** at the top of the IPsec and WireGuard monitors count the tunnels or peers per state and per
  age (uptime or handshake age). Clicking an entry of a card filters the list
  to it; clicking it again removes the filter.
- **Search and filters**: the search field searches all columns, or one
  column with `column:value`; **Add filter** builds filters per column.
- **Views**: grouped (by type, instance or interface) or a plain list.
- **Columns** shows or hides columns; **Export** saves the list.
- Selecting rows shows the actions that apply to them.

## IPsec Monitor

![Dashboard > IPsec Monitor](../../assets/screenshots/vpn-monitors/ipsec-monitor.png)

**By Type** groups the tunnels (for example *Custom* site-to-site tunnels and
*Dial-up* tunnels); **List** shows them as one list.

| Column | Content |
|---|---|
| Name | Tunnel name; the arrow expands its phase 2 selectors (site to site) or its connected users (dial-up) |
| Remote Gateway | Address of the peer, or *Dialup user* |
| Interface | Outgoing interface |
| Bytes | Data received and sent |
| Phase 1 | State of the IKE security association |
| Phase 2 Selector | State of the IPsec security associations, for example *2 of 2 up* |
| Status | *Up*, *Partially up* (some selectors down), *Phase 1 up*, *Connecting*, *Down* or *Disabled*; a dial-up tunnel without users shows *Waiting for users* and the number of connected users next to its name |
| Uptime | Time since the tunnel came up |

The summary cards count the tunnels per status and per uptime (less than 1
hour, 1 to 24 hours, 1 to 7 days, more than 7 days).

Selecting a tunnel offers:

| Action | Effect |
|---|---|
| Bring Up / Bring Down | For the whole tunnel (phase 1 and all phase 2 selectors) or a single selector |
| Show phase 2 selectors / Show users | Expands the selectors of a site-to-site tunnel or the connected users of a dial-up tunnel |
| Show on VPN map | Opens the VPN Map centred on the tunnel |
| View IPsec tunnel | Opens the tunnel in **VPN > IPsec Tunnels** |
| Show matching logs | Opens **Log & Report > Events** with the tunnel's entries of the last 24 hours |

The detail panel of a tunnel shows the created time, incoming and outgoing
data and packets, the peer and local IDs, local and remote addresses and
ports, the phase 2 protocol, the tunnel interface, the IKE version, the
authentication type (pre-shared key or signature), the negotiated phase 1 and
phase 2 proposals and the time to the next rekey.

A dial-up tunnel lists its connected users with their groups, sign-in method,
tunnel address, public address, traffic and uptime. **Disconnect** ends a
user's session. **Export JSON** saves the raw state of all tunnels.

See [IPsec](ipsec/index.md) for the configuration.

## OpenVPN Monitor

![Dashboard > OpenVPN Monitor](../../assets/screenshots/vpn-monitors/openvpn-monitor.png)

The monitor shows one row per connected user or peer of each server
instance, one row per client instance, and one *Listening* row for a server
without connections. **By instance** groups the rows; **List** shows them
flat.

| Column | Content |
|---|---|
| Instance | Name of the OpenVPN instance |
| Status | *Connected*, *Listening*, *Connecting*, *Down* or *Disabled* |
| User / Peer | The user (remote access, with a link to the user's traffic log of the last 24 hours) or the peer's certificate name |
| User Groups | The user's groups, including groups resolved from LDAP / Active Directory |
| Remote Host | Public address and port of the client |
| Tunnel IP | IPv4 and IPv6 tunnel addresses |
| Authentication | Local, LDAP, RADIUS, or single sign-on |
| Duration | Time since the connection was made |
| Bytes In / Out | Data received and sent |
| Cipher | Data channel cipher (hidden by default) |

**OpenVPN** in the toolbar opens **VPN > OpenVPN**. **End Session** disconnects the selected users or peers after a
confirmation. The client is told to exit rather than reconnect, and the user's
mapping in the Firewall User Monitor ends at once.

See [OpenVPN](openvpn.md) for the configuration.

## WireGuard Monitor

![Dashboard > WireGuard Monitor](../../assets/screenshots/vpn-monitors/wireguard-monitor.png)

Peers are grouped by WireGuard interface. Each group header shows the
interface, its device, its state and the number of peers with a recent
handshake.

| Column | Content |
|---|---|
| Peer | Peer name; the tooltip shows the comments |
| User | Owner of the device |
| Tunnel Address | The peer's tunnel addresses |
| Endpoint | The address and port the peer's packets currently come from |
| Last Handshake | Age of the latest handshake, or *Never* |
| Received / Sent | Data received from and sent to the peer |
| Status | *Up* (handshake in the last 180 seconds), *Idle*, *No handshake yet*, *Suspended* or *Disabled*; *Device config out of date* when the device needs its configuration again |

The summary cards count peers by handshake age (less than 2 minutes, 2 to 3
minutes, older, never) and by status. **Bring Up** and **Bring Down** on an
interface start and stop the tunnel device.

WireGuard has no sessions: a peer is *Up* while it exchanges handshakes, which
every active peer does at least every two minutes. A device with persistent
keepalive keeps its handshake fresh while idle.

See [WireGuard](wireguard.md) for the configuration.

## VPN Map

![Dashboard > VPN Map](../../assets/screenshots/vpn-monitors/vpn-map.png)

The map draws this firewall and the remote ends of its IPsec, OpenVPN and
WireGuard tunnels, with a line for each tunnel. The **Legend** explains the
symbols:

| Symbol | Meaning |
|---|---|
| Solid line in the colour of the VPN type | Tunnel up (IPsec orange, WireGuard teal, OpenVPN purple) |
| Dashed line in the colour of the VPN type | Partly up, for example phase 1 up and a phase 2 selector down |
| Dashed grey line | Connection down |
| Pin colour | State of the remote end: up, partially up, down or disabled |
| Number badge | Several tunnels end at one place |

The filter buttons at the top right show or hide tunnels by VPN type and
state. Clicking a pin or line shows its details: type, endpoint, instance,
interface, location and how it was found, the autonomous system, phase 2
selectors (IPsec), last handshake (WireGuard), data in each direction and
uptime. The zoom buttons zoom in and out, to the tunnels or to the whole
world.

### Where the peers are placed

Remote ends are located by their public address:

- at their approximate city, when the MaxMind GeoLite2 City database is
  switched on in the update settings (**System > Firmware & Updates**);
- otherwise at their country, from the firewall's IP information database.

The side list shows **This firewall** with its location and sorts the remote
ends into **Remote gateways** (on the map),
**Local network** (private, shared, link-local and documentation addresses,
which have no location: listed only) and **Location unknown** (no entry in the
database, or a dynamic DNS name that does not resolve).

### Device location

**Device Location** sets where this firewall is drawn:

| Field | Description |
|---|---|
| Location | **Automatic**: the country of the firewall's public address in the IP database. **Specify**: exact coordinates. |
| Latitude | Decimal degrees, north positive (-90 to 90), for example 53.4794. |
| Longitude | Decimal degrees, east positive (-180 to 180), for example -2.2453. |

The firewall's pin can also be dragged on the map; the new position is saved
as its device location, with **Undo** to go back. If the location is unknown
(no public address in the database), the map asks for the device location
before it can draw tunnels.

### Map settings

| Field | Description |
|---|---|
| Map background | **OpenStreetMap** (public map tiles), **Custom tile server**, or **Offline outline map** (bundled, nothing is loaded from the internet). |
| Tile URL | Custom tile server: an `https` URL template with `{z}`, `{x}` and `{y}` (optional `{s}` for the subdomains a, b, c). |
| Attribution | Custom tile server: the credit line the tile provider requires, shown on the map. |

Map tiles are requested by the browser of the person viewing the page, not by
the firewall; the tile server sees that browser's address. The public
OpenStreetMap tiles are meant for light use. If the tiles cannot be loaded,
the map falls back to the offline outline map.

The demo configuration sets the device location manually to Manchester, UK,
with the offline outline map. Its peers use documentation addresses, which
have no location, so they are listed under **Local network** and not drawn;
a peer that never connected has no address and is listed under **Location
unknown**.

## Related guides

- [IPsec](ipsec/index.md), [OpenVPN](openvpn.md), [WireGuard](wireguard.md)
- [Monitoring & Logs](../../monitoring-logs.md)
