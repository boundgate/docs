---
description: "WireGuard VPN in Boundgate: remote access for phones and computers with one key pair per device, and site-to-site tunnels between firewalls."
---

# WireGuard

**Menus:** VPN > WireGuard (tabs Peers and Interfaces); Dashboard > WireGuard Monitor

WireGuard is a lean VPN protocol with one key pair per endpoint and no
negotiation of algorithms. The firewall uses it for two purposes:

- **Remote access:** phones and computers connect to a WireGuard interface of
  the firewall. Each device is a peer with its own key pair and tunnel
  addresses, optionally linked to a user, so that
  [firewall policies](../firewall-policy.md) can match it by user or user
  group.
- **Site to site:** another firewall or router connects, and the networks
  behind it are routed through the tunnel.

A third use, **VPN provider**, turns a WireGuard interface into a WAN: the
firewall is the client of a commercial VPN service and sends selected traffic
through it.

As with every other interface, traffic through a WireGuard interface needs a
firewall policy. Nothing is allowed automatically except the WireGuard
handshake itself (UDP to the listen port).

## Concepts

### Interfaces and peers

A **WireGuard interface** is one tunnel device of the firewall, for example
*Remote-Users*. It has a key pair, a UDP listen port, its own tunnel addresses
(IPv4 and/or IPv6 with prefix length) and an outgoing interface (Interface
Binding). Saving creates the interface automatically: it appears in
**Network > Interfaces** below its outgoing interface and can be used in
policies, static routes, policy routes and NAT like any other interface.

A **peer** is one remote endpoint: one device or one site. Every peer has a
public key, tunnel addresses inside the interface's subnets and, for sites,
the networks behind it. A user with a laptop and a phone has two peers.

| Peer type | Use | What is configured |
|---|---|---|
| Remote access device | A phone, tablet or computer | User, tunnel addresses, device configuration (allowed IPs, DNS, endpoint) |
| Site to site | A firewall or router with networks behind it | Tunnel addresses, networks behind the peer, endpoint, keepalive |

### Keys

WireGuard authenticates with key pairs. The firewall generates its own key
pair for each interface when the interface is saved; the private key is never
shown and never leaves the firewall. For a device, the key pair can either be
generated on the firewall, which then keeps the device's private key so that
the configuration can be shown as a QR code or downloaded at any time, or be
made on the device, in which case only its public key is entered here.

A **pre-shared key** per peer adds a second, symmetric secret to the
handshake and protects recorded traffic against a future quantum computer
(see [Post-quantum cryptography](../system/certificates/post-quantum.md)).
New remote access devices get one by default. It is stored on the firewall and
is part of the device configuration, but is never shown on its own. Peers with
a pre-shared key carry a **PSK** label in the peer list and the WireGuard
Monitor.

### Allowed networks in three levels

A device's configuration names the networks it sends through the tunnel
(WireGuard's *AllowedIPs*). They are assembled from three levels:

| Level | Where | Typical content |
|---|---|---|
| Global | Interfaces tab > **Global Settings** | Networks every remote access device reaches, for example the office LAN |
| Interface | WireGuard interface > **Remote Access Devices** | Networks for the devices of this interface, for example the DMZ servers |
| Device | Peer > **Device configuration** | Extra networks for one device, for example a lab network for one administrator |

The levels add up. If any level selects **Full tunnel**, the device sends all
traffic (`0.0.0.0/0` and `::/0`) through the tunnel and the network lists below
that level are not used. The tunnel subnets of the interface are always part
of the result, and entries already covered by a larger network are dropped.
The peer editor shows the merged result under **This Device Gets**, with the
level each entry comes from.

Network entries are typed networks (CIDR), single addresses or
[address objects](../firewall-policy.md) of the kinds subnet, host (single
addresses), range and groups of these. Objects are resolved every time a
device configuration is shown or downloaded.

!!! note "Configuration changes reach devices only by re-deploying"
    WireGuard cannot push settings to a device. When a global, interface or
    device setting changes what a device should receive, the peer list and
    the WireGuard Monitor mark the device as *Device config out of date*:
    show its QR code or download its file again and import it on the device.
    A full tunnel with firewall policies deciding what is reachable avoids
    most of these updates.

### DNS for devices

The DNS servers written into a device configuration follow the same levels:

| Level | Choices | Default |
|---|---|---|
| Global | **This firewall** (the tunnel addresses of the device's WireGuard interface), **Specify**, **None** | None |
| Interface | **Same as global**, **This firewall**, **Specify** | Same as global |
| Device | **Same as interface**, **Same as global**, **Specify** | Same as interface |

With **This firewall**, devices resolve names through the firewall's DNS
resolver. The resolver must answer queries from the tunnel subnets, and a
Local-In policy for DNS on the WireGuard interface must allow them if the
default Local-In policies do not.

### Peers linked to users

A remote access device can be linked to an owner: a **local user**, an
account of an **LDAP / Active Directory** server, or an account of a
**RADIUS** server ([Users & Authentication](../users-authentication.md)).
While the device has a recent handshake (at most 180 seconds old), its tunnel
addresses are mapped to that user:

- [Firewall policies](../firewall-policy.md) with users or user groups in the
  source match the device's traffic.
- **Dashboard > Firewall User Monitor** lists the device with the source
  *WireGuard* and the method *Peer key*; its IPv4 and IPv6 tunnel addresses
  form one row.
- The traffic logs show the user of each session.

The owner also controls whether the peer may connect at all. The firewall
**suspends** a linked peer (it is removed from the interface, so its
handshakes fail) while:

- the local user is disabled, expired or deleted;
- the LDAP / AD account is disabled or no longer found;
- the interface lists **Allowed User Groups** and the owner is in none of
  them.

When the reason goes away, the peer is resumed automatically. Directory
accounts are checked every 15 minutes and on every change of the WireGuard
configuration; if the directory cannot be reached, the last known state is
kept. RADIUS has no directory to query, so RADIUS owners are never suspended
automatically, and their groups are known only if the account is also listed
in **User & Authentication > User Definition** and added to groups there.

Peers without a user (sites, or devices left unassigned) are matched by their
addresses only.

## The peer list

![VPN > WireGuard, tab Peers](../../assets/screenshots/wireguard/peers-list.png)

The **Peers** tab lists all peers, grouped by WireGuard interface (**By
Interface**) or as one list.

| Column | Content |
|---|---|
| Peer | Name; the tooltip shows the endpoint and the comments |
| User | Owner of the device, or empty |
| Type | Remote access device or Site to site (hidden by default) |
| Tunnel Address | The peer's tunnel addresses, IPv4 first |
| Networks | Networks behind the peer (site to site) |
| Status | *Up* (handshake in the last 180 seconds), *Idle* (older handshake), *No handshake yet*, *Disabled* or *Suspended* with the reason; *Device config out of date* when the device needs its configuration again |
| Last Handshake | Age of the latest handshake |
| Comments | Free text (hidden by default) |

The toolbar offers **Create New** (a peer with all settings), **Add device**
(a remote access device with keys generated here), **Import** and **Pair a
firewall**. With one device selected whose private key is stored on the
firewall, **Show QR** opens its device configuration. Peers can be edited,
cloned, deleted, enabled and disabled; disabling a peer removes it from the
interface without restarting the tunnel for the other peers.

## Create a WireGuard interface

Go to **VPN > WireGuard**, open the **Interfaces** tab and click **Create
New**.

![WireGuard interface Remote-Users: general, network and keys](../../assets/screenshots/wireguard/interface-network.png)

### General and network

| Field | Description |
|---|---|
| Name | Up to 15 characters, starting with a letter (letters, digits, `-` and `_`). Also the interface name in Network > Interfaces, policies and routes. Example: *Remote-Users*. |
| Comments | Free text. |
| Status | Enabled or disabled. A disabled interface is stopped; its peers cannot connect. |
| Role | **Server (peers connect here)** for remote access and site to site, or **VPN provider (this firewall is the client)**; see [VPN provider as WAN](#vpn-provider-as-wan). |
| Interface | Outgoing interface. Peers reach the listen port here (a Local-In rule for the port is created on this interface), the WireGuard interface is listed below it in Network > Interfaces, and its address is the default endpoint for devices. |
| Listen Port | UDP port of the interface, default 51820. Use a different port for each WireGuard interface. |
| Tunnel Addresses | The firewall's own addresses inside the tunnel, with prefix length, one per row, for example `192.0.2.225/28` and `2001:db8:0:50::1/64`. Device addresses are taken from these subnets. |
| Add Route | On (default): the networks behind the peers are routed to this interface, without a gateway. |
| MTU | Advanced option. Default 1420. |

### Keys

| Field | Description |
|---|---|
| Public Key | The interface's public key, with a copy button. Peers need it in their configuration. **Rotate** creates a new key pair at once: every peer then needs the new public key, so devices must import their configuration again. |
| Private Key | *Stored on this firewall*. Generated when the interface is first saved, never shown. |

### Remote access devices

![Remote access defaults of the interface](../../assets/screenshots/wireguard/interface-remote-access.png)

These settings are the interface level of the device configuration.

| Field | Description |
|---|---|
| Public Endpoint | Host name or address the devices dial, for example *vpn.example.com*. Empty: the address of the outgoing interface. |
| Device Networks | **Split tunnel (add networks)** adds the networks below to the global ones; **Full tunnel** sends all device traffic through the tunnel. |
| Networks for This Interface's Devices | Networks or address objects, one per row (split tunnel only). |
| DNS Servers | **Same as global**, **This firewall** (the interface's tunnel addresses) or **Specify** (addresses or host objects). |
| Persistent Keepalive (s) | Written into the device configuration, default 25. Keeps the handshake fresh, so a device's user mapping does not lapse while it is idle. 0 turns it off. |
| Allowed User Groups | Only users in these groups may own an active device peer of this interface; the peers of other users are suspended. Empty: any linked user. |

Click **Save**. The interface is created, assigned and brought up. The
**Interfaces** list then shows it:

![VPN > WireGuard, tab Interfaces](../../assets/screenshots/wireguard/interfaces-list.png)

| Column | Content |
|---|---|
| Name | Interface name and device (`wg0`, `wg1`, ...) |
| Interface Binding | Outgoing interface |
| Listen Port | UDP port |
| Tunnel Address | The firewall's tunnel addresses |
| Peers | Peers with a recent handshake / all peers |
| Status | *Up*, *Down* or *Disabled*, with **Bring Up** / **Bring Down** |
| Public Key | Hidden by default |
| Ref. | Number of policies, routes and other objects that use the interface. An interface that is still referenced cannot be deleted. |

**Bring Down** stops the tunnel until it is brought up again or the WireGuard
configuration is next saved.

## Global settings

**Global Settings** on the Interfaces tab holds the first level of the device
configuration, shared by every remote access interface.

![WireGuard Global Settings](../../assets/screenshots/wireguard/global-settings.png)

| Field | Description |
|---|---|
| Device Networks | **Split tunnel (these networks)** or **Full tunnel** for all devices. Default: split tunnel. |
| Networks for All Devices | Networks or address objects, one per row (split tunnel only). |
| DNS Servers | **This firewall** (the tunnel addresses of the device's WireGuard interface), **Specify** or **None** (devices keep their own DNS). Default: None. |

## Add a remote access device

1. On the **Peers** tab click **Add device**. The editor opens with the key
   pair set to **Generate on this firewall**, a pre-shared key set to
   **Generate**, and the next free tunnel addresses of the interface filled
   in.
2. Enter a **Name** for the device, for example *alice-laptop*.
3. Choose the **User Source** and the owner.
4. Adjust the device's networks and DNS if it needs more than the interface
   gives it.
5. Click **Save**. The **Device configuration** dialog opens.

![Device configuration dialog (the QR code is blurred here: it contains the device's private key)](../../assets/screenshots/wireguard/device-config.png)

Scan the QR code with the WireGuard app on a phone, or click **Download** to
save `<peer>.conf` for a computer. **Show text** shows the configuration as
text. The configuration contains the device's private key: hand it only to
the owner of the device. The dialog can be opened again later with **Show
QR**, from the peer list or the peer editor.

If the interface has no public endpoint and its outgoing interface has no
address, the dialog warns that the device has nothing to connect to.

## Peer settings

**Create New** on the Peers tab opens the full peer editor; **Add device**
uses the same editor with device defaults.

![Peer alice-laptop: peer, keys and addresses](../../assets/screenshots/wireguard/peer-edit.png)

### General and peer

| Field | Description |
|---|---|
| Name | Letters, digits, `.`, `_` and `-`. Name a device after the device, for example *bob-phone*. |
| Comments | Free text. |
| Status | Enabled or disabled. A suspended peer shows the reason here. |
| WireGuard Interface | The interface the peer belongs to. |
| Type | **Remote access device** or **Site to site**. |
| User Source | **Local user**, **LDAP / AD user** or **RADIUS user** (devices only). |
| User | A local user record (local users). |
| Authentication Server | The LDAP / AD or RADIUS server (directory and RADIUS users). |
| Account | The account name. For LDAP / AD, typing searches the directory by account name, name or display name; pick the account from the results. For RADIUS, type the name as the RADIUS server knows it. |
| Owner State | For directory and RADIUS owners: how the account's state and groups are checked. |

### Keys

| Field | Description |
|---|---|
| Key pair | **Generate on this firewall**: the firewall creates the device's key pair and keeps the private key (QR code and download possible). **Enter public key**: the device made its own keys; enter its public key. **Keep** (existing peers): leave the keys as they are. Choosing **Generate** on an existing peer replaces its keys; the old key stops working at once. |
| Public Key | The peer's public key (44 characters, base64). |
| Private Key | *Stored on this firewall*, with **Show QR**, or *Not stored (the device keeps it)*. Never shown in clear. |
| Pre-shared Key | **None**, **Keep stored**, **Generate** or **Enter**. New remote access devices start with **Generate**; site-to-site peers with **None** (use **Enter** with the same key on both sides). Never shown again after saving. |

### Addresses

| Field | Description |
|---|---|
| Tunnel Addresses | The peer's own addresses inside the tunnel, single addresses, one per row. **Next free addresses** fills in the next unused address of each tunnel subnet of the interface. |
| Networks Behind the Peer | Site to site: networks or address objects reached through this peer. With **Add Route** on the interface, they are routed to it. |
| Endpoint / Endpoint Port | Where the firewall reaches the peer. Empty for devices and for peers that always connect to the firewall. |
| Persistent Keepalive (s) | Advanced option: keepalive the firewall sends to this peer, useful when the firewall is behind NAT towards a site. |

A tunnel address or network may not overlap another peer of the same
interface.

### Device configuration

![Device configuration section of a peer](../../assets/screenshots/wireguard/peer-device.png)

| Field | Description |
|---|---|
| Additional Networks for This Device | Networks or address objects added to the global and interface networks (split tunnel only). If full tunnel is set at a higher level, the field is replaced by a note naming that level. |
| DNS Servers | **Same as interface**, **Same as global** or **Specify**. |
| Endpoint the Device Dials | Overrides the interface's public endpoint for this device. |
| This Device Gets | Read only: every network with the level it comes from, the merged AllowedIPs list and the resolved DNS servers. |

## Import configurations

**Import** on the Peers tab reads a WireGuard configuration from three
sources. The content stays in the browser until the review is saved.

![Import dialog](../../assets/screenshots/wireguard/import.png)

| Source | Use |
|---|---|
| Paste a configuration, or open a .conf file | Configuration text in the usual `[Interface]` / `[Peer]` format |
| Picture of a QR code | A PNG or JPEG of a WireGuard QR code, decoded in the browser |
| Camera | Scans a QR code with the camera of the computer or tablet |

Click **Review**. The review lists every value that will be saved; keys are
shown as present, never in clear. Errors such as an overlapping address or a
public key that is already in use are shown before saving. What is created
depends on the content:

| Content | Result |
|---|---|
| A device configuration (`[Interface]` with a private key and one `[Peer]` that is this firewall) | **Use as: A device / peer of this firewall**: a remote access peer with the device's key pair, addresses, allowed IPs, DNS and pre-shared key; the target interface and the owner are chosen in the review. A warning appears when the configuration points at another server. **Use as: VPN provider** creates a provider interface (see below). |
| `[Peer]` blocks only | One peer per block; the allowed IPs are split into tunnel addresses and networks behind the peer. |
| A pairing code of another firewall | A site-to-site peer for that firewall (see below). |

## Site to site

### Pair two firewalls

When both ends are firewalls of this product, pairing exchanges only public
information:

1. On firewall A, click **Pair a firewall** (Peers tab, or with an interface
   selected on the Interfaces tab).
2. Select the **WireGuard interface** and enter the **Networks behind this
   firewall**, one per row, then click **Show pairing code**.

    ![Pair a firewall](../../assets/screenshots/wireguard/pairing.png)

3. The pairing code holds A's public key, endpoint, tunnel addresses and
   networks. On firewall B, import it with **Import** (paste, file or
   picture). B creates a site-to-site peer for A.
4. Import B's pairing code on A the same way.

Each firewall keeps its own private key. A pre-shared key is optional and
recommended for post-quantum resistance; if one is used, enter the same key on
both peers.

### Configure a site-to-site peer manually

1. Create a WireGuard interface with **Add Route** on, for example
   *Branch-WG* with the tunnel address `192.0.2.249/30`, listening on port
   51821.
2. On the Peers tab click **Create New** and choose the type **Site to
   site**.
3. Choose **Enter public key** and paste the remote side's public key.
4. Enter the remote **Tunnel Addresses** (`192.0.2.250`), the **Networks
   Behind the Peer** (for example `198.51.100.128/25`) and, if this firewall
   connects to the remote side, its **Endpoint** and **Endpoint Port**.
5. Save, then give the remote side this interface's public key, the
   firewall's endpoint and port, and the local networks as its allowed IPs.
6. Create firewall policies for each direction, with the WireGuard interface
   as incoming or outgoing interface.

The networks behind the peer are routed to the interface automatically. A
static route to a WireGuard interface (**Network > Static Routes**) needs no
gateway, but the destination must also be in a peer's networks: WireGuard
sends a packet only to the peer whose allowed IPs contain the destination.

## Remote access example

The demo configuration uses the interface *Remote-Users* for staff devices:

| Setting | Value |
|---|---|
| Interface | port2 (WAN), listen port 51820 |
| Tunnel Addresses | 192.0.2.225/28, 2001:db8:0:50::1/64 |
| Public Endpoint | vpn.example.com |
| Device Networks | Split tunnel: Office LAN, DMZ Servers |
| DNS Servers | This firewall |
| Allowed User Groups | Staff |
| Peers | *alice-laptop* (user alice, 192.0.2.226, 2001:db8:0:50::226), *bob-phone* (user bob, 192.0.2.227, 2001:db8:0:50::227) |

The users' traffic is allowed by one policy:

| Setting | Value |
|---|---|
| Name | WireGuard users to LAN |
| Incoming interface | Remote-Users |
| Outgoing interface | Internal, port4 (DMZ) |
| Source | Remote Users and the user group *Staff* |
| Destination | Office LAN, DMZ Servers |
| Service | HTTPS, SSH, RDP, Mail, PING |

For full-tunnel devices that should also reach the internet, add a policy from
the WireGuard interface to the SD-WAN zone with NAT enabled (or, in Central
SNAT mode, a Central SNAT rule for the tunnel subnets).

## VPN provider as WAN

The firewall can be the client of a commercial WireGuard VPN service and use
the tunnel like a WAN:

1. Download the WireGuard configuration from the provider.
2. On the Peers tab click **Import**, paste or open the file and click
   **Review**.
3. Choose **Use as: VPN provider: this firewall connects to it (used like a
   WAN)** and the **Outgoing interface**, then **Save**.

The import creates a WireGuard interface with the role **VPN provider**: the
firewall's key and tunnel address from the file, and the provider as its only
peer. The interface:

- gets the WAN role and gateways named `<NAME>_TUNNELV4` and `<NAME>_TUNNELV6`
  (next hop: **IPv4 Gateway** / **IPv6 Gateway** in the interface editor,
  derived from the tunnel address when empty), which appear in the gateway
  lists, as SD-WAN members and in policy routes;
- installs no routes from the provider's allowed IPs, so the default route and
  management access stay where they are;
- has no listen port (empty: a random source port) and no Local-In rule;
- shows the provider's DNS servers as information only; the firewall's own DNS
  resolver is not changed.

Send traffic into the tunnel with a [policy route](../sd-wan.md), an SD-WAN
rule or a static route, allow it with a firewall policy whose outgoing
interface is the provider interface, and translate it with NAT on that policy
(or a Central SNAT rule in Central SNAT mode).

## Verification

1. **Dashboard > WireGuard Monitor** ([VPN monitors](monitors.md)): the
   peer's status is *Up*, the last handshake is less than two minutes old and
   the received and sent counters increase.
2. **VPN > WireGuard**, Interfaces tab: the interface is *Up* and the peer
   count shows the connected peers.
3. **Network > Interfaces**: the WireGuard interface is listed below its
   outgoing interface.
4. **Dashboard > Firewall User Monitor**: a device linked to a user is listed
   with the source *WireGuard*.
5. **Policy & Objects > Firewall Policy**: the counters of the WireGuard
   policies increase; **Log & Report > Forward Traffic** shows the sessions
   with the user.

If a device never completes a handshake, check that its configuration has the
current public key of the interface (after **Rotate** it must be imported
again), that the endpoint resolves to an address of the firewall, and that
UDP to the listen port reaches the firewall. If the handshake succeeds but no
traffic passes, check the policies and that the destination is in the
device's allowed IPs (**This Device Gets**).

## Limitations

- Interface names are limited to 15 characters.
- WireGuard cannot push configuration changes: devices need their
  configuration again after changes to their networks, DNS or the
  interface's keys.
- A peer belongs to one interface. Tunnel addresses and networks may not
  overlap between the peers of an interface.
- A peer that has no handshake for 180 seconds can carry no traffic until
  the next handshake; its user mapping ends at the same time.
- RADIUS owners of devices are not suspended automatically.
- **Bring Down** lasts until the next change of the WireGuard configuration.

## Related guides

- [VPN monitors and VPN Map](monitors.md)
- [IPsec](ipsec/index.md) and [OpenVPN](openvpn.md)
- [Post-quantum cryptography](../system/certificates/post-quantum.md)
- [Firewall Policy](../firewall-policy.md)
- [Users & Authentication](../users-authentication.md)
- [SD-WAN](../sd-wan.md)
