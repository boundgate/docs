# OpenVPN

**Menus:** VPN > OpenVPN (tabs Instances and Client Overrides); Dashboard > OpenVPN Monitor

OpenVPN carries IP packets or Ethernet frames over a TLS-protected connection
on a single UDP or TCP port. The firewall uses it for:

- **Remote access:** users connect with an OpenVPN client and sign in with
  their user name and password, or with single sign-on through an identity
  provider.
- **Site to site:** other firewalls or routers connect with a certificate, and
  the networks behind them are routed through the tunnel.
- **Client connections:** this firewall connects to another OpenVPN server,
  either a site-to-site partner or a commercial **VPN provider** whose tunnel
  is used like a WAN.

Each configuration is an **instance** with its own interface. Which traffic
may use it is decided by [firewall policies](../firewall-policy.md), as for
any other interface.

## Concepts

### Instances

An instance is one OpenVPN server or client:

| Role | Type | Use |
|---|---|---|
| Server | Remote access | Users sign in with user name and password, or single sign-on |
| Server | Site to site | Peers connect with a certificate of the same certificate authority; their networks are routed here |
| Client | Site to site | This firewall connects to another server with a certificate |
| Client | VPN provider (WAN) | This firewall connects to a VPN service; the tunnel becomes a WAN |

Every instance gets an interface named after it. It is listed in
**Network > Interfaces** below the first listen (or outgoing) interface and is
used as incoming or outgoing interface of policies, in routes and in NAT.
Saving an instance applies it at once.

### TUN and TAP

| Device | What it carries | When to use |
|---|---|---|
| TUN (routed) | IP packets; the instance has its own IPv4 and IPv6 tunnel networks | Recommended for remote access and site to site |
| TAP (layer 2) | Ethernet frames | When clients must be in the same broadcast domain. The instance either has its own address and client range, or it is bridged into another network (**Network > Interfaces**, bridge) and clients take their addresses from that network's DHCP. Many mobile clients do not support TAP. |

### Who may connect

A remote access instance admits the members of one **user group**
(**User & Authentication > User Groups**):

- local users who are members of the group sign in with their password;
- users of the LDAP / Active Directory and RADIUS servers listed as remote
  entries of the group are checked against those servers, in order; an entry
  that names a directory group admits only members of that group.

In addition, a user is admitted only if an **enabled firewall policy** allows
them from the instance's interface: the policy's incoming interface is the
instance's interface (or *any*), its action is accept, and its source lists
the user, one of the user's groups, or no users at all. A user who is in the
group but in no such policy is refused at sign-in. Until a policy uses the interface, the instances list shows a
warning icon and the editor a warning panel.

Site-to-site and client instances are not subject to this check.

### Identity

Connected remote access users are mapped to their tunnel addresses (IPv4 and
IPv6 together form one device):

- policies with users or user groups in the source match their traffic;
- **Dashboard > Firewall User Monitor** lists them with the source *OpenVPN*;
- the traffic logs show the user of each session.

The mapping ends when the user disconnects or the session is ended from the
monitor.

## The instances list

![VPN > OpenVPN, tab Instances](../../assets/screenshots/openvpn/instances-list.png)

| Column | Content |
|---|---|
| Name | Instance name; *(disabled)* for disabled instances; a warning icon on remote access servers that no firewall policy uses yet |
| Role / Type | For example *Server · Remote access · TUN*, *(SSO)* for single sign-on |
| Listen on / Server | Listen interfaces and port (servers), remote servers (clients) |
| Tunnel Network | IPv4 and IPv6 tunnel networks, or the TAP address |
| Interface | The instance's interface and its device (`ovpns1`, `ovpnc2`, ...) |
| Description | Free text (hidden by default) |

**List** or **By role** groups the rows. **Import Provider Profile** creates a
VPN provider client from a `.ovpn` file. An instance whose interface is still
used by policies or routes cannot be deleted.

## Create a remote access instance

The example uses the demo configuration: the instance *SSL-Users* on the WAN
interface for the user group *Staff*.

### Prepare a certificate

The server presents a certificate from **System > Certificates**. Clients
verify it with the certificate authority that signed it, which is included in
the client configuration download. Create or import a certificate authority
and a server certificate first, for example the internal CA *Demo CA* and the
server certificate *vpn.example.com* signed by it.

### General and connection

Go to **VPN > OpenVPN**, click **Create New** on the Instances tab.

![Instance SSL-Users: general and connection](../../assets/screenshots/openvpn/instance-general.png)

| Field | Description |
|---|---|
| Enabled | On or off. |
| Name | Up to 16 characters. Also the name of the instance's interface. Example: *SSL-Users*. |
| Role | **Server**: users or peers connect to this firewall. **Client**: this firewall connects to another server. |
| Type | Server: **Remote access** or **Site to site**. Client: **Site to site** or **VPN provider (WAN)**. |
| Device | **TUN (routed)** or **TAP (layer 2)**. |
| Description | Free text. |
| Listen on Interface(s) | Server: connections are accepted on these interfaces only. A Local-In rule for the port is created on each, and answers leave through the same interface. Client: the interface the connection normally leaves through. |
| Protocol | **UDP** (faster) or **TCP** (passes networks that allow only web traffic). |
| Port | Server: port to listen on. A new server starts with UDP 443 when no other OpenVPN server uses it, otherwise 1194 or the next free port. Client: port of the server when the remote server entries have none. |
| Server Certificate | Server: the certificate the server presents. Site-to-site peers need a certificate of the same certificate authority. |
| Idle logout (seconds) | Remote access: the client ends the tunnel after this time without traffic. 0: never. Default 300. |
| TLS Key Exchange | **Hybrid ML-KEM, classical fallback** (default): TLS 1.3 with the post-quantum hybrid group X25519MLKEM768 for peers that support it, X25519 or ECDHE for all others. **Classical only**: no hybrid groups. See [Post-quantum cryptography](../system/certificates/post-quantum.md). |

Advanced options (remote access):

| Field | Description |
|---|---|
| Require Client Certificate | Users also need a certificate of the server's certificate authority, in addition to their sign-in. |
| Authentication timeout (seconds) | After this time the user must sign in again. Default 28800 (8 hours). |
| Login attempt limit | Failed sign-ins in a row from one address before the address is blocked. Default 2; 0: no limit. |
| Block duration (seconds) | How long a blocked address stays blocked. Default 60. |
| Limit users to one connection at a time | A new connection of a user ends the user's previous one. |

### Authentication

![Authentication with a user group](../../assets/screenshots/openvpn/instance-auth.png)

| Field | Description |
|---|---|
| Authentication method | **User name and password** or **Single sign-on (OIDC)** (TUN only), see [Single sign-on](#single-sign-on). |
| User Group | The group whose members may connect: its local members, and users of the LDAP / Active Directory and RADIUS servers in its remote entries. |

### Tunnel

| Field | Description |
|---|---|
| IPv4 tunnel network | TUN: clients get their tunnel address from this network; the firewall takes the first address. Must not overlap a local network. Example: `198.51.100.96/27`. |
| IPv6 tunnel network | TUN: a /64 to /124 network, for example `2001:db8:0:70::/64`. Empty: no IPv6 in the tunnel. |
| Firewall address | TAP: the firewall's address on the TAP network, with prefix length. Empty: the instance is bridged into another network and clients use its DHCP. |
| Client address range | TAP: the range clients get addresses from, for example `192.0.2.100-192.0.2.150`. |

### Networks and DNS

![Networks and DNS of SSL-Users](../../assets/screenshots/openvpn/instance-networks.png)

| Field | Description |
|---|---|
| Client traffic | Remote access, TUN: **Split tunnel** (only the networks below go through the tunnel) or **Full tunnel** (all client traffic; internet access then needs a policy from the instance's interface to the WAN with NAT). |
| Networks | Routes pushed to the clients: networks (CIDR), addresses, or address objects of the kinds host and network (ranges in them are sent as the covering networks). Host names are left out. Site to site: the local networks the peers reach. |
| Remote networks | Site to site: networks behind the peer, routed here through the tunnel. |
| Peer certificate name | Site-to-site server: the common name of the peer's certificate through which the remote networks are reached. |
| DNS server | Remote access: **This firewall** (its tunnel address), **Specify** or **None** (clients keep their own DNS). |
| DNS servers | Up to four addresses, one per row (with **Specify**). |
| DNS suffix | Domains, one per row, for example `example.com`. |

The networks are sent to each client when it signs in, so changes reach users
at their next connection without a new client configuration.

Click **Save**. The instance starts, and its interface is created.

### Allow the users' traffic

Create a policy with the instance's interface as incoming interface. Without
it, every user is refused at sign-in.

| Setting | Value |
|---|---|
| Name | OpenVPN users to LAN |
| Incoming interface | SSL-Users |
| Outgoing interface | Internal, port4 (DMZ) |
| Source | all, with the user group *Staff* |
| Destination | Office LAN, DMZ Servers |
| Service | HTTPS, SSH, RDP, Mail, PING |

### Client configuration

The information panel of a saved remote access server offers **Download client
configuration**: one `.ovpn` file for every user, with the server's address,
port and protocol, and the certificate authority inline. It contains no
secret: users enter their own user name and password when they connect. The
file works with the common OpenVPN clients for Windows, macOS, Linux, iOS and
Android.

The address in the file is the address of the first listen interface. If
users dial a host name, for example *vpn.example.com*, change the `remote`
line before handing out the file.

## Single sign-on

With **Single sign-on (OIDC)**, the OpenVPN client opens the sign-in page of an
OpenID Connect identity provider in the user's browser. The firewall uses the
bundled openvpn-auth-oauth2 component for this.

![Single sign-on settings](../../assets/screenshots/openvpn/instance-sso.png)

| Field | Description |
|---|---|
| Issuer URL | The OIDC issuer of the identity provider. Its `/.well-known/openid-configuration` must be reachable from the firewall. |
| Client ID | The client (application) ID registered at the identity provider. |
| Client secret | The client secret. Never shown again; empty keeps the stored secret. |
| Scopes | One per row. Default: openid, profile, email; add the scope that releases the group claim if the provider needs one. |
| Group claim | Claim of the ID token that lists the user's groups. Default `groups`. |
| Sign-in port (HTTPS) | Port of the sign-in callback on the listen interfaces, default 9443. A Local-In rule is created for it. It must differ from the web interface port. |
| User Group | Users must be in a group with exactly this name at the identity provider (in the group claim). On the firewall they then belong to this user group, so policies and client overrides for the group apply to them. |

Register the **redirect URI** shown in the information panel at the identity
provider: `https://<server address>:<sign-in port>/oauth2/callback`.

Single sign-on works with TUN instances and with clients that support web
authentication, such as the OpenVPN GUI for Windows (2.6 and later),
Tunnelblick, Viscosity and openvpn3 on Linux. The client configuration
download contains the settings these clients need. Clients without web
authentication are refused with a message saying so.

## Client overrides

Client overrides change the settings of single users, user groups or
site-to-site peers.

![VPN > OpenVPN, tab Client Overrides](../../assets/screenshots/openvpn/overrides-list.png)

| Column | Content |
|---|---|
| User / Group / Peer | Whom the override applies to |
| Applies to | User, User group or Certificate name |
| Instances | Server instances, or *All servers* |
| Networks | Additional networks, or *Blocked* |
| DNS | DNS servers, if set |
| Fixed Tunnel IP | Fixed IPv4 / IPv6 tunnel address |

### Create a client override

On the **Client Overrides** tab, click **Create New**.

![Client override for carol](../../assets/screenshots/openvpn/override-edit.png)

| Field | Description |
|---|---|
| Enabled | On or off. |
| Applies to | **User group** or **User** (users of remote access instances), or **Certificate name** (a peer of a site-to-site server, by the common name of its certificate). |
| User group / User / Certificate name | The target. |
| Instances | Server instances the override applies to. Empty: every server instance. |
| Description | Free text. |
| Block | Refuse the connection. |
| Additional networks | Routes pushed in addition to the instance's networks. |
| Networks behind the peer | Certificate name: networks reached through this peer, routed here. |
| DNS server | **Same as server** or **Specify** (up to four addresses). |
| Fixed IPv4 tunnel address / Fixed IPv6 tunnel address | User or certificate name: an address of the instance's tunnel network that is not handed out otherwise. |

User and group overrides are evaluated at every sign-in: all matching
overrides apply, their networks add up, and the first DNS setting wins. A
change reaches a user at the next connection. Certificate name overrides take
effect when they are saved.

Examples from the demo configuration:

| Applies to | Target | Settings |
|---|---|---|
| User | carol | Fixed IPv4 tunnel address 198.51.100.110, additional network Printers |
| User group | Guests | Block |

## Site to site

### Server

1. Create an instance with the role **Server**, the type **Site to site** and
   the device **TUN**.
2. Choose the listen interface, protocol and port (for example UDP 1194), and
   the **Server Certificate**.
3. Enter the **IPv4 tunnel network** (and optionally an IPv6 one).
4. Under **Networks**, enter the local networks the peer reaches, the
   **Remote networks** behind the peer and the **Peer certificate name**.
5. Save, and create firewall policies for each direction with the instance's
   interface as incoming or outgoing interface.

The peer needs a client certificate signed by the same certificate authority
as the server certificate. With several peers on one server, add one client
override per peer certificate name, each with its **Networks behind the
peer**.

### Client

1. Create an instance with the role **Client** and the type **Site to site**.
2. Enter the **Remote server** entries (`host` or `host:port`, one per row;
   further rows are tried in order) and the port.
3. Choose the **Client Certificate** and, if it was not issued by the same CA
   as the server certificate, the **Server CA**.
4. Enter the **Remote networks** behind the server; they are routed through
   the tunnel.
5. Save and create the policies.

## VPN provider as WAN

**Import Provider Profile** on the Instances tab reads the `.ovpn` profile of a
VPN service:

1. Enter a **Name**, choose the **Outgoing interface** and open the
   **Profile** file (certificates and keys inline).
2. Click **Import**. The certificate authority, the client certificate (if
   any) and the TLS key are stored, and a disabled client instance of the
   type **VPN provider (WAN)** is created. Parts of the profile that cannot be
   used are listed after the import.
3. Edit the instance, enter the account's **User name** and **Password**
   (never shown again; empty keeps it) and enable it.

| Field | Description |
|---|---|
| Remote server, Port, Protocol | From the profile. |
| Client Certificate | The certificate from the profile, or *(none: user name and password)*. |
| Server CA | The certificate authority from the profile. |
| User name / Password | The provider account. |
| Accept routes from the provider | Advanced option, off by default: routes and redirect-gateway pushed by the provider are ignored. |

The instance's interface gets the WAN role and a gateway named
`<NAME>_VPNV4`. Nothing the provider pushes changes the routing table, so
management access and the default route stay where they are. Send traffic
into the tunnel with a [policy route](../sd-wan.md), an SD-WAN rule or a static
route, allow it with a firewall policy to the instance's interface, and
translate it with the policy's NAT setting (or a Central SNAT rule in Central
SNAT mode).

## Verification

1. **Dashboard > OpenVPN Monitor** ([VPN monitors](monitors.md)): a remote
   access server shows one row per connected user with the tunnel address,
   remote host, groups and traffic; a server without users shows
   *Listening*; a client shows *Connected*.
2. **Dashboard > Firewall User Monitor**: connected users are listed with the
   source *OpenVPN*.
3. **Network > Interfaces**: the instance's interface is listed below its
   listen interface.
4. **Policy & Objects > Firewall Policy** and **Log & Report > Forward
   Traffic**: the policy counters increase and the sessions show the user.
5. **Log & Report > Events**: successful and failed sign-ins (type User), and
   connections and disconnections of peers (type VPN).

If a user is refused, the user may not be in the instance's user group, may
be blocked by a client override, locked out after failed attempts, or not
admitted by any policy from the instance's interface. If the
connection does not start at all, check that the client reaches the listen
port (protocol and port must match the client configuration).

## Limitations

- A remote access instance admits the members of one user group.
- OpenVPN has no shared-key mode: site-to-site tunnels use certificates.
- Single sign-on needs a TUN instance and a client with web authentication;
  users must be in a group named like the instance's user group at the
  identity provider.
- Networks accept addresses, networks and address objects of the kinds host
  and network (address ranges in them are sent as the networks that cover
  them); host names and object groups are not used.
- Users of TAP remote access instances are not mapped to their addresses, so
  user-based policies and the Firewall User Monitor do not include them.

## Related guides

- [VPN monitors and VPN Map](monitors.md)
- [IPsec](ipsec/index.md) and [WireGuard](wireguard.md)
- [Post-quantum cryptography](../system/certificates/post-quantum.md)
- [Firewall Policy](../firewall-policy.md)
- [Users & Authentication](../users-authentication.md)
- [SD-WAN](../sd-wan.md)
