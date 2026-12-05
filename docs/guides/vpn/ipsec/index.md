---
description: "IPsec VPN in Boundgate: site-to-site tunnels between networks and remote access for users, with the IPsec monitor for tunnel status."
---

# IPsec overview

**Menus:** VPN > IPsec Tunnels; Dashboard > IPsec Monitor

IPsec protects IP traffic between two gateways, or between a gateway and a
user's device, with encryption and integrity checks that both ends have
agreed on. The firewall uses it for two scenarios:

- **Site to site**: two networks, for example a head office and a branch
  office, are joined through the internet. Each site keeps its own internet
  access and its own policies; traffic between the sites passes the tunnel.
- **Remote access** (dial-up): users connect from their notebooks and phones
  with the VPN client built into the operating system, sign in with their
  user name and password or a certificate, and reach the internal networks
  that the policies allow.

Both are configured in one editor under **VPN > IPsec Tunnels**. The IKE
version (IKEv1 or IKEv2) is a setting of each tunnel, not a separate kind of
tunnel.

| Page | Content |
|---|---|
| IPsec overview (this page) | How IPsec works, IKEv1 and IKEv2, algorithms, IP versions, and how tunnels fit into policies, routing, Local-In and SD-WAN |
| [Site-to-site tunnels](site-to-site.md) | Route-based tunnel between two gateways: configuration, routes, policies, verification, troubleshooting |
| [Remote access](remote-access.md) | Dial-up tunnels for users: address pool, DNS and split networks, EAP, XAuth, certificates, client setup |
| [Monitoring & troubleshooting](monitoring.md) | IPsec Monitor, events, Debug Flow and a step-by-step troubleshooting chart |

## What IPsec is

IPsec is a set of protocols that work together:

- **IKE** (Internet Key Exchange, UDP port 500, and 4500 behind NAT)
  authenticates the two ends and negotiates the algorithms and keys. It runs
  between the two gateways only and carries no user traffic.
- **ESP** (Encapsulating Security Payload, IP protocol 50, or inside UDP 4500
  behind NAT) carries the protected traffic. Each packet is encrypted,
  protected against changes and numbered against replay.

The firewall uses ESP in **tunnel mode**: the original packet, with its
internal source and destination addresses, is encrypted completely and put
into a new packet between the two gateways' public addresses. On the
internet only the gateways' addresses are visible.

## How it works

### IKE in two phases

A tunnel comes up in two steps, called phases:

1. **Phase 1** sets up the **IKE security association** (IKE SA). The two
   gateways agree on an encryption and an integrity algorithm, run a
   Diffie-Hellman exchange to create shared keys without sending them, and
   prove their identities to each other with a pre-shared key or a
   certificate. Everything that follows is protected by the IKE SA.
2. **Phase 2** sets up the **IPsec security associations** (child SAs) for
   the traffic, one for each direction. They carry their own keys and
   algorithms and describe which traffic they protect: the **traffic
   selectors**.

The settings in the tunnel editor follow this order: the **Phase 1
Proposal** section belongs to the IKE SA, the **Phase 2 Selectors** to the
child SAs.

With IKEv2, four messages bring up the IKE SA and the first child SA
together:

```mermaid
sequenceDiagram
    participant I as Initiator (this firewall)
    participant R as Responder (remote gateway)
    I->>R: IKE_SA_INIT: phase 1 proposals, Diffie-Hellman value, nonce, NAT detection
    R->>I: IKE_SA_INIT: chosen proposal, Diffie-Hellman value, nonce, NAT detection
    Note over I,R: Keys derived; all further messages are encrypted
    I->>R: IKE_AUTH: identity, authentication, phase 2 proposals, traffic selectors
    R->>I: IKE_AUTH: identity, authentication, chosen phase 2 proposal, traffic selectors
    Note over I,R: IKE SA and first child SA up: ESP traffic flows
    I-->>R: INFORMATIONAL: dead peer detection, deletes
    I-->>R: CREATE_CHILD_SA: rekeying, further child SAs
```

IKEv1 needs more messages for the same result: six in main mode (three in
aggressive mode) for phase 1, then three in quick mode for each phase 2.

### Security associations and lifetimes

Every SA has a lifetime. Before it runs out, the gateways negotiate a
replacement (rekeying), so the traffic continues without a break:

- The IKE SA lives for the phase 1 **Key Lifetime** (default 86,400
  seconds). With **Rekey** on, it is renewed with new keys; with
  **Reauthenticate** on, a new IKE SA is built with a full authentication
  instead.
- The child SAs live for the phase 2 **Key Lifetime**, in seconds (default
  43,200), in kilobytes, or both. The firewall starts the rekeying at 90 % of
  the lifetime.

With **Enable perfect forward secrecy (PFS)**, every phase 2 rekeying runs a
new Diffie-Hellman exchange, so a key that becomes known later does not
reveal the traffic protected by earlier or later keys.

### Traffic selectors

The traffic selectors of a child SA name the local and remote networks (and,
if set, the protocol and ports) whose traffic it carries. Both gateways must
agree on them. A gateway that receives a packet through the SA that lies
outside the agreed selectors drops it.

On the firewall, each **phase 2 selector** of a tunnel has a **Local
Address** and a **Remote Address**: a subnet, a range or a host, IPv4 or
IPv6. `0.0.0.0/0` and `::/0` stand for everything.

### Route-based and dial-up tunnels

The firewall builds two kinds of tunnels:

| | Site to site (route-based) | Remote access (dial-up) |
|---|---|---|
| Remote Gateway | **Static IP Address** or **Dynamic DNS** | **Dialup User** |
| Peers | One remote gateway | Any number of clients with changing addresses |
| Interface | Its own tunnel interface (`ipsec1000`, `ipsec1001`, ...), named after the tunnel | One interface named after the tunnel, shared by all connected users |
| Which traffic enters the tunnel | The routing table: static routes to the tunnel interface | Each client's tunnel address; the client decides what it sends |
| Traffic selectors | The phase 2 selectors | Local side everything, remote side the client's tunnel address |
| Who starts the tunnel | Either side | The client |

In both cases the tunnel name is what the [firewall
policies](../../firewall-policy.md) show as the incoming or outgoing
interface.

### NAT traversal

ESP has no ports, so a NAT device between the gateways cannot map it. During
the first IKE exchange both ends send hashes of their addresses and ports.
When they do not match what arrives, a NAT device is in the path, and both
ends move IKE to UDP port 4500 and wrap ESP into UDP 4500 as well. While NAT
is present, keepalive packets keep the NAT mapping open.

**NAT Traversal** in the tunnel editor:

- **Enable** (default): UDP encapsulation is used when NAT is detected.
- **Forced**: ESP is always sent in UDP 4500, also without NAT. Use it when
  a device in the path blocks or mishandles plain ESP.

### Dead peer detection

A gateway that disappears (power loss, link failure) does not delete its
SAs. **Dead Peer Detection** finds this out: when nothing has been received
from the peer for **DPD Retry Interval** seconds, the firewall sends a
liveness check. When **DPD Retry Count** checks in a row are not answered,
the peer counts as dead and its SAs are deleted. A site-to-site tunnel is
then negotiated again immediately; a dial-up client's SAs are removed.

**On Idle** and **On Demand** both send the check only when the peer has
been silent for the retry interval; **Disable** turns the check off.

## IKEv1 and IKEv2

IKEv2 (RFC 7296) is the current version of the protocol and the default for
new tunnels. IKEv1 is still found on older gateways and some clients. The
version is selected per tunnel with **IKE**; the remote side must use the
same version.

| | IKEv2 | IKEv1 |
|---|---|---|
| Messages to bring up a tunnel | 4 (IKE_SA_INIT, IKE_AUTH) | 9 in main mode, 6 in aggressive mode |
| Phase 1 modes | None | **Main (ID protection)** or **Aggressive** |
| Phase 1 with AES-GCM or CHACHA20POLY1305 | Yes | No (not defined for IKEv1) |
| Phase 2 with CHACHA20POLY1305 | Yes | No (not defined for IKEv1) |
| Phase 2 selectors per site-to-site tunnel | Several, IPv4 and IPv6 mixed | One |
| User sign-in on dial-up tunnels | EAP (EAP-MSCHAPv2 for local users, relayed to RADIUS) | XAuth (local, LDAP and RADIUS users) |
| Address changes of a client (MOBIKE) | Yes | No |
| Renewing the IKE SA | Rekeying without a new authentication | Always a new authentication |
| Dead peer detection timing | Per firewall (see [Limitations](#limitations)) | Per tunnel |
| Client profiles offered | Windows, Apple devices | Apple devices |

### Which version to use

- **New site-to-site tunnels:** IKEv2. It needs fewer messages, carries
  IPv4 and IPv6 selectors in one tunnel, offers the authenticated encryption
  algorithms in phase 1 and rekeys without interrupting the traffic.
- **Remote gateways that support only IKEv1:** IKEv1 in main mode, with one
  phase 2 selector. If the remote side has several networks, use
  `0.0.0.0/0` on both sides when it accepts it, or a summary network.
- **Remote access with the clients built into Windows, Apple devices and
  Android:** IKEv2 with EAP.
- **Clients that offer only the IKEv1 VPN type with a group key and a user
  password** (for example the IKEv1 type of Apple devices): IKEv1 with
  XAuth.
- **Users of an LDAP directory:** IKEv1 with XAuth, or IKEv2 with EAP
  through a RADIUS server in front of the directory. EAP-MSCHAPv2 needs a
  password hash that an LDAP directory does not give out.

### Aggressive mode

IKEv1 aggressive mode needs only three messages for phase 1 and lets the
responder pick the tunnel by the identity in the first message, which main
mode with a pre-shared key cannot do for peers with changing addresses. The
price is that the identities are sent unencrypted, and the responder's answer
contains a hash of the pre-shared key that an eavesdropper can attack offline.
Use aggressive mode only when the remote side requires it, and then with a
long, random pre-shared key. IKEv2 and IKEv1 main mode do not have this
weakness.

### XAuth and EAP

Both add a user sign-in to the authentication of the gateways:

- **XAuth** (IKEv1) runs after phase 1. The firewall asks the client for
  user name and password and checks them itself, against local users and
  the LDAP and RADIUS servers of the tunnel's user group.
- **EAP** (IKEv2) is part of IKE_AUTH. The firewall authenticates itself to
  the client with its certificate or pre-shared key; the client then signs in
  with EAP-MSCHAPv2. For local users the firewall checks the password; when
  the user group has RADIUS servers, the EAP exchange is relayed to the
  RADIUS server.

See [Remote access](remote-access.md#how-users-sign-in) for the details.

## Algorithms and proposals

A **proposal** is a combination of algorithms that a gateway is willing to
use. Each side offers a list; the responder picks the first combination that
it also has. In the editor every proposal is one row (**Add proposal**), and
the **Diffie-Hellman Groups** are offered with every row. Each phase takes up
to 10 proposals.

### Phase 1

| Element | Offered |
|---|---|
| Encryption | DES, 3DES, AES128, AES192, AES256, AES128GCM, AES256GCM, CHACHA20POLY1305 |
| Authentication (integrity) | MD5, SHA1, SHA256, SHA384, SHA512 |
| Pseudo-random function, with AES-GCM and CHACHA20POLY1305 | PRFSHA1, PRFSHA256, PRFSHA384, PRFSHA512 |
| Default | AES128-SHA256, AES256-SHA256, AES128GCM-PRFSHA256, AES256GCM-PRFSHA384, CHACHA20POLY1305-PRFSHA256 |
| Recommended button | AES256-SHA256 with Diffie-Hellman group 20 |

AES-GCM and CHACHA20POLY1305 are authenticated encryption: they protect
integrity themselves, so the row names a pseudo-random function (used to
derive keys) instead of an integrity algorithm. They are available with IKEv2
only.

### Phase 2

| Element | Offered |
|---|---|
| Encryption | AES128, AES192, AES256, AES128GCM, AES256GCM, CHACHA20POLY1305 (IKEv2 only) |
| Authentication | NULL, SHA1, SHA256, SHA384, SHA512; none with AES-GCM and CHACHA20POLY1305 |
| Default | AES128-SHA1, AES256-SHA1, AES128-SHA256, AES256-SHA256, AES128GCM, AES256GCM, CHACHA20POLY1305 |

NULL authentication leaves the traffic without integrity protection; offer
it only to match a peer that requires it.

### Diffie-Hellman groups

| Groups | Type |
|---|---|
| 1 (768 bit), 2 (1024), 5 (1536) | Classic modular groups, for old peers only |
| 14 (2048), 15 (3072), 16 (4096), 17 (6144), 18 (8192) | Classic modular groups |
| 19 (P-256), 20 (P-384), 21 (P-521) | Elliptic curves (NIST) |
| 27, 28, 29, 30 | Elliptic curves (Brainpool 224, 256, 384, 512 bit) |
| 31 (Curve25519), 32 (Curve448) | Elliptic curves (Montgomery) |

Phase 1 defaults to groups 20 and 21; phase 2 with PFS to group 20.

### Post-quantum key exchange

With IKE version 2, **Post-quantum Key Exchange** adds ML-KEM-768 or
ML-KEM-1024 as an additional key exchange (RFC 9370) next to the
Diffie-Hellman groups, in phase 1 and, with PFS, in every phase 2 rekeying.
The default, **ML-KEM-768 hybrid, classical fallback**, uses it with peers that
support it and the Diffie-Hellman group alone with all others. See
[Post-quantum cryptography](../../system/certificates/post-quantum.md).

### Choosing proposals

Offer few, strong proposals that the remote side also has. One common row
on each side is enough, for example AES256-SHA256 with group 20, or
AES256GCM-PRFSHA384 with group 20 for IKEv2. More rows only lengthen the
proposal and hide which combination is really used; the
[IPsec Monitor](monitoring.md#ipsec-monitor) shows the negotiated proposal.
DES, 3DES, MD5, SHA1 in phase 1 and the groups 1, 2 and 5 are there for
old peers and should be replaced as soon as the peer allows it.

## IPv4 and IPv6

Two settings decide the IP version:

- **IP Version** in the Network section is the version of the **outer**
  addresses: the gateways' public addresses that IKE and ESP use.
- The **phase 2 selectors** (site to site) and the **client address ranges**
  (remote access) decide the version of the traffic **inside** the tunnel.

Both are independent. A tunnel between two IPv4 addresses can carry IPv6
networks and the other way round. With IKEv2, one site-to-site tunnel can
carry both: add one selector for each version. A dial-up tunnel gives each
client an IPv4 address, an IPv6 address or both, from its client address
ranges.

When an IP version is turned off for the whole firewall (**System >
Settings**, IP versions), selectors and client address ranges of that
version are not negotiated.

## IPsec and the rest of the firewall

### Firewall policies

A tunnel is an interface in the policy editor. Nothing passes a tunnel
without a [firewall policy](../../firewall-policy.md): traffic from the LAN
into the tunnel needs a policy with the tunnel as **outgoing interface**,
traffic from the remote side a policy with the tunnel as **incoming
interface**. Each direction that is allowed needs its own policy, so the two
sites can be given different rights.

For a dial-up tunnel, the policies also decide **who may connect**: a user is
admitted only when an enabled accept policy with the tunnel as incoming
interface lists the user or one of the user's groups, or lists no users at
all. See [Remote access](remote-access.md#5-allow-the-users-traffic).

Security profiles, logging, traffic shaping and schedules work on tunnel
policies as on any other policy. Leave NAT off in policies between the LAN
and a site-to-site tunnel, so that both sites see each other's real
addresses.

### Routing

A route-based tunnel carries only what is routed to its tunnel interface.
Add a [static route](../../routing.md#create-a-static-route) for each remote
network, with the tunnel as interface; no gateway address is needed.
[Policy routes](../../routing.md#policy-routes) are evaluated before the
routing table: a policy route that sends LAN traffic to a WAN link also
catches traffic for the remote site, unless a **Stop Policy Routing** route
for the remote networks is placed above it.

A dial-up tunnel adds a host route to each connected client's tunnel address
(**Add Route**, on by default), so replies and connections to the client are
routed into the tunnel.

### Local-In

IKE (UDP 500 and 4500) and ESP to the firewall are opened automatically for
every enabled tunnel, on the tunnel's outgoing interface: from the remote
gateway's address for a tunnel with a static remote gateway, from any
address for dynamic DNS and dial-up tunnels. When a dial-up tunnel gives the
firewall as DNS server, DNS from its client address ranges is opened as
well. The entries are listed read-only under *Implicit - Other* in the
[Local-In Policy](../../local-in-policy.md#implicit-services) list. No
Local-In policy needs to be created for IPsec.

A custom Local-In DENY policy above the implicit entries, or a
[Geo Blocking](../../local-in-policy.md#geo-blocking) profile on the WAN
interface, also blocks IKE and ESP from the affected addresses.

### SD-WAN

A tunnel uses one **outgoing interface**, which can be a member of an
[SD-WAN](../../sd-wan.md) zone such as port2 (WAN). The tunnel is bound to
that interface's address; it does not move to another member when the link
fails.

Firewall policies are matched from the top. Place the tunnel policies above
a general policy from the LAN to the SD-WAN zone: traffic to the remote site
is then accepted by the tunnel policy and follows the static route into the
tunnel, instead of being steered to an internet link by the SD-WAN rules.
The SD-WAN steering leaves only private address ranges and the networks of
interfaces that are not members to the routing table; remote networks with
public addresses behind a tunnel are not among them.

## The tunnel list

**VPN > IPsec Tunnels** lists all tunnels, grouped by type: custom
(site-to-site) tunnels and dial-up tunnels.

<figure markdown="span">
  ![VPN > IPsec Tunnels: the tunnel list](../../../assets/screenshots/ipsec/tunnels-list.png)
  <figcaption markdown="span">**VPN > IPsec Tunnels**: the site-to-site tunnel *Branch-Office* (group Custom) and the dial-up tunnel *Remote-Access* with one connected user</figcaption>
</figure>

| Column | Content |
|---|---|
| Tunnel | Name, and the remote gateway address or *Dialup user* |
| Interface Binding | Outgoing interface of the tunnel |
| Status | *Up* or *Down* per tunnel; for dial-up tunnels the number of connected users |
| Ref. | Number of policies and routes that use the tunnel |

Select a tunnel to edit, clone or delete it, or to bring it up or down. A
tunnel that policies or routes refer to cannot be deleted until those
references are removed.

## Why it works

### What the firewall generates

When a tunnel is saved and applied, the firewall:

1. gives a site-to-site tunnel a request ID (1000 upward, kept for the life
   of the tunnel) and creates the tunnel interface `ipsec<request ID>`,
   assigned and enabled with the tunnel and described with the tunnel name;
2. writes one IKE connection per enabled tunnel into the configuration of
   the IKE daemon, with the tunnel's proposals, identities, lifetimes, DPD
   and NAT traversal settings;
3. puts **all phase 2 selectors of a site-to-site tunnel into one child SA**
   with lists of traffic selectors. The tunnel interface sends every packet
   through the newest SA of its request ID; a second child SA with the same
   request ID would receive traffic meant for the first, and the peer would
   drop it. This is why the advanced phase 2 settings (proposal, PFS,
   lifetimes, auto-negotiate) are shared by all selectors of a tunnel, and
   why an IKEv1 tunnel, which negotiates one address pair per SA, has one
   selector;
4. opens IKE and ESP in Local-In and reloads the policies when tunnel
   interfaces were added or removed.

Only tunnels whose configuration changed are reset; the others keep running.

### Packet path of a site-to-site tunnel

From the head office LAN to the branch:

1. A client in 192.0.2.0/24 sends a packet to 198.51.100.130. Policy routes
   are checked; the routing table then finds 198.51.100.128/25 on the tunnel
   interface *Branch-Office*.
2. The firewall policy *Head office to branch* (incoming *Internal*,
   outgoing *Branch-Office*) accepts the first packet and creates a session.
3. The packet is handed to the tunnel interface. If no child SA exists yet,
   the IKE daemon negotiates one.
4. The packet is encrypted with ESP and sent from 203.0.113.2 to
   203.0.113.50, in UDP 4500 if NAT was detected. This outer packet is
   traffic of the firewall itself and follows the routing table.

From the branch to the head office, the ESP packet arrives on port2, is
admitted by the implicit Local-In entry, decrypted, and appears on the
tunnel interface as an incoming packet. The policy *Branch to head office*
(incoming *Branch-Office*) decides whether it is forwarded.

### Packet path of a dial-up tunnel

Dial-up tunnels use policy-based SAs. The client proposes its own tunnel
address as remote selector; the firewall answers with everything
(`0.0.0.0/0`, `::/0`) as local selector and sends the accessible networks
as configuration attributes, which the client installs as routes. Decrypted
packets of all dial-up tunnels arrive on one shared system interface; the
firewall tells the tunnels apart by their client address ranges, which is
why each dial-up tunnel needs its own, non-overlapping range and why the
policies see the tunnel as one interface named after it.

## Limitations

- Tunnel names have 1 to 15 characters (letters, digits, `_` and `-`,
  starting with a letter); the names `con` followed by digits are reserved.
- A tunnel uses one outgoing interface and one IP version for its outer
  addresses.
- All selectors of a site-to-site tunnel share one phase 2 proposal, PFS
  setting and lifetime; an IKEv1 site-to-site tunnel has one selector.
- Site-to-site tunnels are routed with static routes; **Add Route** applies
  to dial-up tunnels.
- With IKEv2, dead peer detection uses the retransmission timers of the IKE
  daemon, which apply to all IKEv2 tunnels: the enabled tunnel with the
  shortest **DPD Retry Count** × **DPD Retry Interval** sets them for all
  (interval between 2 and 60 seconds).
- NAT traversal can be forced but not switched off.

## Related guides

- [Site-to-site tunnels](site-to-site.md), [Remote access](remote-access.md),
  [Monitoring & troubleshooting](monitoring.md)
- [Firewall Policy](../../firewall-policy.md),
  [Static & Policy Routes](../../routing.md),
  [Local-In Policy](../../local-in-policy.md), [SD-WAN](../../sd-wan.md)
- [Certificates](../../system/certificates/index.md),
  [Post-quantum cryptography](../../system/certificates/post-quantum.md),
  [Users and groups](../../users-authentication/users-groups.md)
- [VPN monitors and VPN Map](../monitors.md)
