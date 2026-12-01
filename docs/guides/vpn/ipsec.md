# IPsec

**Menus:** VPN > IPsec Tunnels; Dashboard > IPsec Monitor

IPsec connects networks over the internet (site-to-site) and lets users
reach internal networks from their devices (remote access, also called
dial-up). Tunnels are created in one editor with the sections Network,
Authentication, Phase 1 Proposal and Phase 2 Selectors. Which traffic may use
a tunnel is decided by [firewall policies](../firewall-policy.md), as for any
other interface.

## Concepts

### Route-based site-to-site tunnels

Every site-to-site tunnel gets its own tunnel interface (`ipsec1000`,
`ipsec1001`, ...), named after the tunnel in the GUI. In **Network >
Interfaces** it appears under the outgoing interface the tunnel uses.

Three things make traffic flow through a site-to-site tunnel:

1. the tunnel itself, with phase 2 selectors that cover the networks on both
   sides;
2. a [static route](../routing.md#create-a-static-route) to the remote networks through the tunnel interface
   (**Network > Static Routes**);
3. **firewall policies** with the tunnel as incoming or outgoing interface,
   one for each direction that is allowed.

### Dial-up tunnels

A tunnel with the remote gateway **Dialup User** accepts connections from
clients with changing addresses. All users connected to it share one
interface named after the tunnel, for example *Remote-Access*, which is used
as the incoming interface of the policies for their traffic. The clients
receive an address from the tunnel's address ranges, DNS servers and the
networks they may reach.

Who may connect is decided by the tunnel's **User Group** and by the
policies: a user is admitted only when an enabled policy with the tunnel as
incoming interface lists the user or one of the user's groups, or lists no
users at all.

### Phases

IKE negotiates the tunnel in two steps. **Phase 1** authenticates the two
gateways (pre-shared key or certificate) and sets up an encrypted control
channel. **Phase 2** negotiates the security associations that carry the
traffic between the networks named by the **phase 2 selectors**. Both sides
must agree on the algorithms (proposals) and Diffie-Hellman groups of each
phase.

## The tunnel list

![VPN > IPsec Tunnels](../../assets/screenshots/ipsec/tunnels-list.png)

The list groups the tunnels by type (custom site-to-site tunnels and dial-up
tunnels).

| Column | Content |
|---|---|
| Tunnel | Name, and the remote gateway address or *Dialup user* |
| Interface Binding | Outgoing interface of the tunnel |
| Status | *Up* or *Down* per tunnel; for dial-up tunnels the number of connected users |
| Ref. | Number of policies and routes that use the tunnel |

Select a tunnel to edit, clone or delete it, or to bring it up or down. A
tunnel that policies or routes refer to cannot be deleted until those
references are removed.

## Create a site-to-site tunnel

The steps use the demo configuration: the head office firewall
(WAN address 203.0.113.2, networks 192.0.2.0/24) and a branch office gateway
at 203.0.113.50 with the network 198.51.100.128/25.

[![Site-to-site topology: head office and branch office connected by the route-based IPsec tunnel Branch-Office](../../assets/diagrams/ipsec/site-to-site.svg)](../../assets/diagrams/ipsec/site-to-site.svg)

The tunnel runs between the WAN addresses 203.0.113.2 and 203.0.113.50
across the internet. On the head office firewall it is the interface
*Branch-Office*: a static route sends traffic for 198.51.100.128/25 into
it, and policies allow the traffic between *Internal* and *Branch-Office*.
The second WAN (198.51.100.2) is not used by this tunnel.

### 1. Network

Go to **VPN > IPsec Tunnels**, click **Create New** and fill in the general
settings and the **Network** section.

![Site-to-site tunnel Branch-Office: general and network settings](../../assets/screenshots/ipsec/s2s-network.png)

| Setting | Description |
|---|---|
| Name | Up to 15 characters; also the name of the tunnel interface. Example: *Branch-Office*. |
| Comments | Free text. |
| Status | Enabled or disabled. |
| IP Version | IP version of the tunnel endpoints (the outside addresses). The traffic inside the tunnel can be IPv4, IPv6 or both, as set by the phase 2 selectors. |
| Remote Gateway | **Static IP Address**, **Dialup User** (remote access) or **Dynamic DNS** (the peer is found by its host name). |
| IP Address | Address of the remote gateway, for example 203.0.113.50 (static remote gateway). |
| Interface | Outgoing interface: IKE and ESP to the remote gateway leave and arrive here. |
| Local Gateway | **Interface Address**, or **Specify** another address of the outgoing interface. |
| NAT Traversal | **Enable** (encapsulate in UDP when a NAT device is detected) or **Forced** (always encapsulate). |
| Dead Peer Detection | **Disable**, **On Idle** or **On Demand**, with **DPD Retry Count** and **DPD Retry Interval (s)**. |
| Advanced options | **IKE Fragmentation** and **MOBIKE** (IKEv2). |

### 2. Authentication and phase 1

![Authentication and phase 1 proposal](../../assets/screenshots/ipsec/s2s-authentication.png)

| Setting | Description |
|---|---|
| Method | **Pre-shared Key** or **Signature** (certificate from **System > Certificates**). |
| Pre-shared Key | The shared secret. It is never shown again after saving; leave the field empty to keep the stored key. |
| IKE | **Version 1** or **Version 2** (default). IKEv1 adds the choice of main or aggressive mode. |
| Accepted Peer ID | IKE identity the peer must present (IP address, name, user@name or key ID). Empty accepts any identity. |
| Encryption - Authentication | Phase 1 proposals, one per row. **Add proposal** adds a row; the **Recommended** button sets AES256-SHA256 with DH group 20. Default: AES128-SHA256, AES256-SHA256, AES128GCM-PRFSHA256, AES256GCM-PRFSHA384, CHACHA20POLY1305-PRFSHA256. |
| Diffie-Hellman Groups | Groups offered in phase 1. Default: 20 and 21. |
| Key Lifetime | Lifetime of the phase 1 security association in seconds. Default: 86400. |
| Local ID | Identity this firewall sends; empty uses the interface address. |
| Advanced options | **Rekey** and **Reauthenticate**. |

### 3. Phase 2 selectors

![Phase 2 selectors of Branch-Office](../../assets/screenshots/ipsec/s2s-phase2.png)

Each selector names a local and a remote network. Click **Create New** to add
a selector, or the pencil icon to edit one.

| Setting | Description |
|---|---|
| Name | Name of the selector; defaults to the tunnel name. |
| Local Address / Remote Address | An IPv4 or IPv6 subnet, a range (a-b) or a host. `0.0.0.0/0` or `::/0` stands for everything. Add one selector per IP version to carry both. |
| Phase 2 Proposal | Encryption and authentication algorithms. Default: AES128-SHA1, AES256-SHA1, AES128-SHA256, AES256-SHA256, AES128GCM, AES256GCM, CHACHA20POLY1305. |
| Enable replay detection | On by default. |
| Enable perfect forward secrecy (PFS) | On by default, with its own **Diffie-Hellman Groups** (default 20). |
| Protocol, Local Port, Remote Port | Limit the selector to a protocol and ports; the default covers all traffic. |
| Auto-negotiate | Bring the phase 2 up without waiting for traffic. |
| Autokey Keep Alive | Keep the phase 2 up when there is no traffic. |
| Key Lifetime | Seconds, kilobytes or both. Default: 43200 seconds. |

All selectors of a tunnel are negotiated together on its tunnel interface, so
the advanced settings apply to every selector of the tunnel.

Click **Save**. The tunnel interface is created and appears in
**Network > Interfaces** under the outgoing interface.

![Information panel of a route-based tunnel](../../assets/screenshots/ipsec/s2s-route-info.png)

### 4. Route the remote networks

Go to **Network > Static Routes**, click **Create New** and add a route for
each remote network with the tunnel as **Interface**, for example
198.51.100.128/25 through *Branch-Office*. No gateway address is needed for a
tunnel interface.

![Static route to the branch network](../../assets/screenshots/ipsec/static-routes.png)

### 5. Allow the traffic

Create a firewall policy for each direction that is allowed:

| Policy | Incoming interface | Outgoing interface | Source | Destination | Service |
|---|---|---|---|---|---|
| Head office to branch | Internal | Branch-Office | Office LAN | Branch LAN | ALL |
| Branch to head office | Branch-Office | Internal, port4 (DMZ) | Branch LAN | Internal Networks, DMZ Servers | ALL |

Place the policies above a general internet policy, so that traffic to the
branch is not handled by the policy to the SD-WAN zone. IKE and ESP to the
firewall itself are allowed for configured tunnels; no Local-In policy is
needed for them.

### Settings for the remote gateway

The remote gateway must be configured to match:

| Setting | Head office (this firewall) | Branch office |
|---|---|---|
| IKE version | 2 | 2 |
| Authentication | Pre-shared key | The same pre-shared key |
| Gateway address / identity | 203.0.113.2 | 203.0.113.50 |
| Phase 1 | One common proposal, for example AES256-SHA256 with DH group 20 | The same |
| Local network | 192.0.2.0/24 | 198.51.100.128/25 |
| Remote network | 198.51.100.128/25 | 192.0.2.0/24 |
| Phase 2 | One common proposal, PFS with DH group 20 | The same |

## Remote access

### Prepare the users

Remote users authenticate with their user name and password (EAP-MSCHAPv2)
when the tunnel uses EAP. Prepare a user group under
**User & Authentication > User Groups**:

1. Add the users as members, for example the group *Staff* with *alice*,
   *bob* and *carol*.
2. Set **IPsec IKEv2 EAP** to **Allow**. Local members may then sign in to
   dial-up tunnels with their password.
3. Set the password of members that already had one before the group allowed
   IKEv2 EAP once more. The firewall stores the additional password hash
   that EAP-MSCHAPv2 needs when the password is set.

When the group has RADIUS servers, the EAP exchange of their users is
relayed to the RADIUS server.

### Create a dial-up tunnel

Create a tunnel as for site-to-site and choose **Dialup User** as
**Remote Gateway**. The Network section then offers the client settings:

![Dial-up tunnel Remote-Access: network settings](../../assets/screenshots/ipsec/dialup-network.png)

| Setting | Description |
|---|---|
| Mode Config | Clients get an address, DNS servers and the split tunnel networks from the firewall. |
| Client Address Range (IPv4 / IPv6) | A subnet or a start-end range that must not overlap the firewall's networks, for example 192.0.2.240/28 and 2001:db8:0:60::/64. Leave one empty to give no addresses of that version. |
| DNS Server | **This Firewall** (its address on the local network, reached through the tunnel), **Specify** up to four addresses, or **None** (clients keep their own DNS). |
| Enable Split Tunnel | On: only the **Accessible Networks** go through the tunnel. Off: all client traffic goes through the tunnel, and internet access then needs a policy from the tunnel to the WAN. |
| Accessible Networks | Networks or address objects the clients reach through the tunnel, one per row. They also become the tunnel's local traffic selectors. |
| Advanced options: Add Route | While a client is connected, a route to its tunnel address is added to the tunnel interface. |

![Dial-up tunnel: authentication with EAP and user group](../../assets/screenshots/ipsec/dialup-authentication.png)

| Setting | Description |
|---|---|
| Method | **Pre-shared Key** or **Signature** for the authentication of the firewall. |
| IKE | **Version 2** for EAP; **Version 1** uses XAuth for the user sign-in. |
| Accepted Peer ID | Distinguishes several dial-up tunnels on the same address. Leave it empty on a tunnel that is used by Windows clients, which send their IP address. |
| EAP | Users sign in with user name and password (EAP-MSCHAPv2). Off: clients authenticate with the pre-shared key or a certificate only. |
| EAP Peer Identification | **Send EAP Identity Request** (default) or **Use IKEv2 IDi Payload**. |
| User Group | The group whose members may connect (required with EAP or XAuth). The hint below it shows how many local members can sign in. |

The phase 2 selector of a dial-up tunnel names everything on both sides
(`0.0.0.0/0`): the local side is taken from the accessible networks and the
remote side is the address each client receives. The selector still holds
the phase 2 proposal, PFS and lifetimes.

### Allow the users' traffic

Create a policy with the dial-up tunnel as incoming interface:

| Setting | Value |
|---|---|
| Name | Remote access to LAN |
| Incoming interface | Remote-Access |
| Outgoing interface | Internal, port4 (DMZ) |
| Source | Remote Users (the client address ranges) and the user group *Staff* |
| Destination | Office LAN, DMZ Servers |
| Service | HTTPS, SSH, RDP, Mail |

Users who are in the tunnel's user group but in no such policy are refused
when they connect.

### Client profiles

The information panel of a saved dial-up tunnel offers configuration
profiles for the VPN clients built into the operating systems: Windows
(PowerShell script, IKEv2), Apple devices (IKEv2 profile) and Apple devices
with the IKEv1 client. Enter the name or address the clients dial; the
pre-shared key is never part of a download and is entered on the device.

Windows clients need a gateway certificate (authentication method
**Signature**); Apple devices also work with a pre-shared key.

## Monitoring

**Dashboard > IPsec Monitor** shows the state of every tunnel:

![Dashboard > IPsec Monitor with a site-to-site tunnel and a connected user](../../assets/screenshots/ipsec/ipsec-monitor.png)

| Column | Content |
|---|---|
| Name | Tunnel, with an arrow to expand its selectors or connected users |
| Remote Gateway | Address of the peer, or *Dialup user* |
| Interface | Outgoing interface |
| Bytes | Traffic received and sent |
| Phase 1 / Phase 2 Selector | State of the IKE and the IPsec security associations |

Selecting a tunnel offers **Bring Up** or **Bring Down**. A dial-up tunnel
lists its connected users with their groups, sign-in method, tunnel address,
public address, traffic and uptime; **Disconnect** ends a user's session.
The counters at the top summarise tunnel uptime and state. Connected
remote-access users are also listed in **Dashboard > Firewall User
Monitor**.

## Verification

1. **Dashboard > IPsec Monitor**: phase 1 and the phase 2 selectors show
   *up*.
2. **Network > Interfaces**: the tunnel interface shows the status *up*.
3. **Policy & Objects > Firewall Policy**: the Bytes / Hits counters of the
   tunnel policies increase when traffic passes.
4. **Log & Report > Forward Traffic**: the sessions of the tunnel policies
   are listed when the policies log their traffic.

If phase 1 does not come up, compare the proposals, Diffie-Hellman groups,
identities and the pre-shared key with the remote gateway. If phase 1 is up
but no traffic passes, check the phase 2 selectors on both sides, the static
route and the policies.

## Limitations

- Tunnel names are limited to 15 characters.
- Site-to-site tunnels are routed with static routes; **Add Route** applies
  to dial-up tunnels only.
- A dial-up tunnel admits the members of one user group.
- Users of LDAP servers cannot sign in with EAP-MSCHAPv2, which needs a
  password hash the directory does not provide; use local users or RADIUS.
- EAP-MSCHAPv2 sign-in of local users needs the password to be set while
  the user's group allows IKEv2 EAP.
- Windows' built-in client does not support a pre-shared key for the
  gateway together with EAP; use a gateway certificate.
