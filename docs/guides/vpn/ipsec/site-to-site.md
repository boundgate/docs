# Site-to-site tunnels

**Menus:** VPN > IPsec Tunnels; Network > Static Routes; Policy & Objects >
Firewall Policy; Dashboard > IPsec Monitor

## What it is

A site-to-site tunnel joins the networks of two locations through the
internet. The users at both sites reach each other's servers as if the
networks were connected directly, while the traffic between the two
gateways is encrypted. Each site keeps its own internet access.

On the firewall a site-to-site tunnel is **route-based**: it gets its own
tunnel interface, and the remote networks are reached through static routes
to that interface. Firewall policies between the tunnel interface and the
local interfaces decide what may pass in each direction. The concepts are
explained in the [IPsec overview](index.md).

## The example network

The examples use the demo configuration: the head office firewall and the
gateway of a branch office, connected by the tunnel *Branch-Office*.

![Site-to-site topology: head office and branch office connected by the route-based IPsec tunnel Branch-Office](../../../assets/diagrams/ipsec/site-to-site.svg)

| Object | Head office (this firewall) | Branch office (remote gateway) |
|---|---|---|
| Public address | 203.0.113.2 on port2 (WAN, ISP-A) | 203.0.113.50 |
| Networks | Office LAN 192.0.2.0/25 and DMZ 192.0.2.128/27, together 192.0.2.0/24 | Branch LAN 198.51.100.128/25 |
| Tunnel | *Branch-Office*, IKEv2, pre-shared key | The same, mirrored |
| Address objects | *Office LAN*, *DMZ Servers*, *Internal Networks*, *Branch LAN* | |

The second internet link of the head office (port3, 198.51.100.2) is not
used by this tunnel.

## How it works

Three things together make traffic flow through a site-to-site tunnel:

1. **The tunnel** authenticates the two gateways and negotiates the keys. Its
   phase 2 selectors name the networks on both sides.
2. **A static route** for each remote network, with the tunnel interface as
   interface, sends the traffic into the tunnel.
3. **Firewall policies** allow the traffic, one for each direction.

```mermaid
flowchart TD
    A(["Packet from 192.0.2.10<br/>to 198.51.100.130"]) --> R{"Route to<br/>198.51.100.128/25?"}
    R -- "default route only" --> D1["Leaves to the internet"]
    R -- "static route to Branch-Office" --> P{"Policy from Internal<br/>to Branch-Office?"}
    P -- no --> D2["Implicit deny"]
    P -- yes --> S{"Child SA up?"}
    S -- no --> N["IKE negotiates<br/>phase 1 and phase 2"]
    N --> E
    S -- yes --> E["ESP from 203.0.113.2<br/>to 203.0.113.50"]
    classDef decision stroke:#C03E14,stroke-width:2px
    class R,P,S decision
```

The tunnel comes up when the first packet is routed into it, or right after
it is saved when **Auto-negotiate** is on. Either gateway can start it.

## Configuration example

### 1. Create the tunnel: Network

Go to **VPN > IPsec Tunnels**, click **Create New** and fill in the general
settings and the **Network** section.

![Site-to-site tunnel Branch-Office: general and network settings](../../../assets/screenshots/ipsec/s2s-network.png)

| Field | Description |
|---|---|
| Name | 1 to 15 characters; also the name of the tunnel interface. Example: *Branch-Office*. |
| Comments | Free text. |
| Status | Enabled or disabled. A disabled tunnel is not negotiated, and its tunnel interface is disabled with it. |
| IP Version | IP version of the outer addresses (the gateways). The traffic inside can be IPv4, IPv6 or both, set by the phase 2 selectors. |
| Remote Gateway | **Static IP Address**: the peer has a fixed address. **Dynamic DNS**: the peer is found by its host name, which the firewall resolves when it connects. **Dialup User** creates a [remote access](remote-access.md) tunnel instead. |
| IP Address | Static IP Address: the peer's address, for example 203.0.113.50. |
| Dynamic DNS | Dynamic DNS: the peer's host name, for example `branch.example.com`. |
| Interface | Outgoing interface: IKE and ESP to the remote gateway leave and arrive here. Example: port2 (WAN). |
| Local Gateway | **Interface Address**, or **Specify** another address of the outgoing interface (**Local Address**), for example a second public address. |
| NAT Traversal | **Enable**: UDP encapsulation when NAT is detected. **Forced**: always. |
| Dead Peer Detection | **Disable**, **On Idle** or **On Demand** (default). |
| DPD Retry Count | Unanswered checks before the peer counts as dead (1 to 10, default 3). |
| DPD Retry Interval (s) | Seconds without traffic from the peer before a check is sent, and between checks (1 to 3,600, default 20). |
| IKE Fragmentation | Advanced. Splits large IKE messages (with certificates) into fragments that pass networks dropping fragmented UDP. On by default. |
| MOBIKE | Advanced, IKEv2 only. Lets the peer keep the tunnel when its address changes. On by default. |

### 2. Authentication and phase 1

![Authentication and phase 1 proposal](../../../assets/screenshots/ipsec/s2s-authentication.png)

| Field | Description |
|---|---|
| Method | **Pre-shared Key** or **Signature** (certificate). |
| Pre-shared Key | The shared secret, 6 to 128 characters. It is never shown again after saving; leave the field empty to keep the stored key. Use a long random value. |
| Certificate | Signature: this firewall's certificate, with its private key, from **System > Certificates**. |
| Peer Certificate CA | Signature: the CA that issued the remote gateway's certificate. |
| IKE | **Version 1** or **Version 2** (default). |
| Accepted Peer ID | The identity the peer must present. Empty: any identity. |
| Peer ID Type | Shown when a peer ID is entered: **Automatic**, **Name (FQDN)**, **E-mail (user@name)**, **Key ID**, **IP Address** or **Distinguished Name**. The type is compared as well as the value. |
| Encryption - Authentication | Phase 1 proposals, one per row; **Add proposal** adds a row. |
| Recommended | Sets one proposal, AES256 - SHA256, and Diffie-Hellman group 20. |
| Diffie-Hellman Groups | Groups offered with every proposal. Default: 20 and 21. |
| Key Lifetime (s) | Lifetime of the IKE SA, 120 to 172,800 seconds (default 86,400). |
| Local ID | The identity this firewall sends. Empty: the address of the outgoing interface; with **Signature**, the subject of the certificate. |
| Rekey | Advanced. Renews the IKE SA after the key lifetime. On by default. |
| Reauthenticate | Advanced. Builds a new IKE SA with a full authentication after the key lifetime instead of rekeying. Off by default. |

The settings that depend on the IKE version:

=== "IKEv2"

    - All phase 1 encryption algorithms are offered, including AES128GCM,
      AES256GCM and CHACHA20POLY1305 with a pseudo-random function
      (for example AES256GCM - PRFSHA384).
    - **MOBIKE** is available in the advanced network options.
    - Dead peer detection uses the IKEv2 retransmission timers, which are
      common to all IKEv2 tunnels of the firewall (see
      [Limitations](index.md#limitations)).

=== "IKEv1"

    - **Mode**: **Main (ID protection)** (default) or **Aggressive**. Use
      main mode unless the remote gateway requires aggressive mode; see
      [Aggressive mode](index.md#aggressive-mode).
    - Phase 1 proposals with AES-GCM or CHACHA20POLY1305 are refused when
      saving: IKEv1 has no authenticated encryption for the IKE SA. Use, for
      example, AES256 - SHA256.
    - The IKE SA is always reauthenticated when it is renewed.
    - A peer counts as dead after **DPD Retry Count** × **DPD Retry
      Interval** seconds without an answer, per tunnel.

### 3. Phase 2 selectors

![Phase 2 selectors of Branch-Office](../../../assets/screenshots/ipsec/s2s-phase2.png)

Each selector names a local and a remote network. Click **Create New** to add
a selector, or the pencil icon to edit one. For *Branch-Office*: local
192.0.2.0/24, remote 198.51.100.128/25.

| Field | Description |
|---|---|
| Name | 1 to 35 characters; defaults to the tunnel name. |
| Local Address / Remote Address | An IPv4 or IPv6 subnet, a range (`a-b`) or a host. `0.0.0.0/0` or `::/0` stands for everything. Both sides of a selector must be of the same IP version. |
| Phase 2 Proposal | Encryption and authentication, one row per proposal. |
| Enable replay detection | Drops packets that arrive twice or far out of order. On by default. |
| Enable perfect forward secrecy (PFS) | A new Diffie-Hellman exchange at every phase 2 rekeying. On by default, with its own **Diffie-Hellman Groups** (default 20). The remote gateway must use PFS with a common group as well. |
| Protocol | **All** (default), or one protocol, for example TCP, UDP, ICMP, ICMPv6 or SCTP. |
| Local Port / Remote Port | With TCP, UDP or SCTP: limit the selector to one port; 0 means all ports. |
| Auto-negotiate | Brings the phase 2 up as soon as the tunnel is applied, and again whenever the peer closes it, without waiting for traffic. |
| Autokey Keep Alive | Sets the phase 2 up again at once when the peer closes it, instead of waiting for the next packet. |
| Key Lifetime | **Seconds** (120 to 172,800, default 43,200), **Kilobytes** (at least 5,120) or **Both**. |
| Comments | Free text. |

The advanced settings (from **Phase 2 Proposal** to **Key Lifetime**) are
shared by all selectors of a tunnel, because they are negotiated together;
saving refuses selectors whose advanced settings differ.

=== "IKEv2"

    Add as many selectors as needed; they are negotiated together as one
    pair of SAs. To carry IPv6 as well, add a second selector, for example
    local 2001:db8:0:10::/64, remote 2001:db8:0:80::/64. CHACHA20POLY1305
    can be used in the phase 2 proposal.

=== "IKEv1"

    A tunnel takes **one** selector: IKEv1 negotiates one address pair per
    SA and the tunnel interface uses a single SA. If the remote side has
    several networks, use a summary network or `0.0.0.0/0` on both sides
    when the remote gateway accepts it; the routes and policies still decide
    what passes. CHACHA20POLY1305 is refused in the phase 2 proposal.

Click **Save**. The tunnel is applied, and the tunnel interface is created
and appears in **Network > Interfaces** under the outgoing interface. The
panel next to the editor sums up what is still needed: routes and policies.

![Information panel of a route-based tunnel](../../../assets/screenshots/ipsec/s2s-route-info.png)

### 4. Route the remote networks

Go to **Network > Static Routes**, click **Create New** and add a route for
each remote network, with the tunnel as **Interface**:

| Field | Value |
|---|---|
| Destination | Subnet, 198.51.100.128/25 |
| Interface | Branch-Office |
| Gateway Address | Dynamic (no address needed for a tunnel interface) |
| Comments | Branch office network through Branch-Office |

![Static route to the branch network](../../../assets/screenshots/ipsec/static-routes.png)

If **policy routes** send LAN traffic to a WAN link, add a policy route
with the action **Stop Policy Routing** for the destination *Branch LAN*
above them, so that branch traffic follows the routing table. See
[Static & Policy Routes](../../routing.md#route-to-a-network-behind-a-tunnel).

### 5. Allow the traffic

Go to **Policy & Objects > Firewall Policy** and create a policy for each
direction that is allowed:

| Policy | Incoming interface | Outgoing interface | Source | Destination | Service | NAT |
|---|---|---|---|---|---|---|
| Head office to branch | Internal | Branch-Office | Office LAN | Branch LAN | ALL | Off |
| Branch to head office | Branch-Office | Internal, port4 (DMZ) | Branch LAN | Internal Networks, DMZ Servers | ALL | Off |

Place both above the general internet policy (*LAN to Internet*, to the zone
*SD-WAN*), so that branch traffic is accepted by the tunnel policies. IKE and
ESP to the firewall itself are allowed automatically for configured tunnels;
no Local-In policy is needed.

### 6. Configure the remote gateway

The remote gateway is configured as the mirror image:

| Setting | Head office (this firewall) | Branch office |
|---|---|---|
| Remote gateway address | 203.0.113.50 | 203.0.113.2 |
| Pre-shared key | The same key on both sides | |
| Identities | Local ID empty (sends 203.0.113.2) | Accepts 203.0.113.2, or any |
| Phase 1 | One common proposal, for example AES256-SHA256 with DH group 20 | The same |
| Local network | 192.0.2.0/24 | 198.51.100.128/25 |
| Remote network | 198.51.100.128/25 | 192.0.2.0/24 |
| Phase 2 | One common proposal, PFS with DH group 20 | The same |
| Routing | Static route 198.51.100.128/25 to *Branch-Office* | Route 192.0.2.0/24 into its tunnel |

=== "IKEv2"

    | Setting | Both sides |
    |---|---|
    | IKE version | 2 |
    | Selectors | Any number of network pairs; the networks must be the same on both sides, mirrored |
    | Phase 1 proposal | Any of the phase 1 algorithms, for example AES256GCM-PRFSHA384 with group 20 |

=== "IKEv1"

    | Setting | Both sides |
    |---|---|
    | IKE version | 1 |
    | Mode | Main mode on both sides (or aggressive mode on both sides) |
    | Selectors | One network pair, mirrored |
    | Phase 1 proposal | A cipher with an integrity algorithm, for example AES256-SHA256 with group 20 |

### Optional: certificates instead of a pre-shared key

With **Method** **Signature**, both gateways authenticate with certificates
instead of a shared secret:

1. Create or import this firewall's certificate in **System > Certificates**
   (see [Certificates](../../system/certificates.md)), and import the CA that
   issued the remote gateway's certificate.
2. In the tunnel, set **Method** to **Signature**, select the **Certificate**
   and the **Peer Certificate CA**.
3. Leave **Local ID** empty to send the certificate's subject
   (distinguished name), or enter another identity contained in the
   certificate, for example a DNS name of its subject alternative names. Set
   **Accepted Peer ID** to the identity of the remote gateway's certificate,
   or leave it empty to accept any certificate of the selected CA.

The peer must present a certificate issued by the selected CA. Certificates
avoid distributing a secret and allow each gateway to be identified by its
own name.

### Optional: addresses on the tunnel interface

A tunnel interface works without addresses. To give it a point-to-point
address pair, for example for monitoring or to use the remote end as the
gateway of routes, edit the tunnel interface in **Network > Interfaces**
and set **IP** and **Remote IP/Netmask** (and the IPv6 equivalents). With a
remote IP set, static routes to the tunnel can use it as gateway.

## Result

After the tunnel is applied and traffic flows (or with **Auto-negotiate**):

- **Dashboard > IPsec Monitor** shows *Branch-Office* with phase 1 and the
  phase 2 selector up, and the bytes received and sent.

![Dashboard > IPsec Monitor with a site-to-site tunnel and a connected user](../../../assets/screenshots/ipsec/ipsec-monitor.png)

- **Network > Interfaces** shows the tunnel interface *Branch-Office* with
  the status up, under port2 (WAN).
- The **Bytes** and **Hits** counters of the policies *Head office to
  branch* and *Branch to head office* increase.
- **Log & Report > Events**, type VPN Events, shows *IPsec tunnel up* with
  the peer address.

## Why it works

### Routes decide, selectors must agree

The tunnel interface hands every packet routed to it to the tunnel's SA,
whatever its addresses. The selectors are what the two gateways agreed to
carry. A policy-based remote gateway checks each decrypted packet against
the selectors and drops packets outside them; it also uses its selectors to
decide what it sends into the tunnel. The selectors must therefore cover all
networks that are routed into the tunnel on either side. Between two
route-based gateways, `0.0.0.0/0` to `0.0.0.0/0` (and `::/0` to `::/0`) is a
common choice: routes and policies then decide alone.

When the two sides propose different selectors, IKEv2 lets the responder
narrow them to the overlap; if there is none, the phase 2 fails with
*TS_UNACCEPTABLE*. IKEv1 requires the selectors to match exactly.

### One SA pair per tunnel

All selectors of a tunnel are negotiated as one child SA with lists of
traffic selectors, named after the first selector. The tunnel interface
always uses the newest SA of its tunnel; separate SAs per selector would
compete for the same interface. This is why the selectors share their
advanced settings and why **Bring Up** and **Bring Down** of a single
selector act on the tunnel's child SA as a whole.

### Bringing the tunnel up and keeping it up

Without **Auto-negotiate**, the firewall waits for traffic: the first packet
routed into the tunnel interface makes the IKE daemon negotiate the SAs. The
remote side can start the tunnel in the same way. With **Auto-negotiate**,
negotiation starts when the tunnel is applied; if it fails, traffic still
triggers new attempts. When the peer deletes the phase 2, **Auto-negotiate**
and **Autokey Keep Alive** set it up again immediately. When dead peer
detection declares the peer dead, the tunnel is negotiated again at once and
retried until the peer answers.

### Identities and the pre-shared key

Each side sends an identity in IKE_AUTH (or the last main mode messages).
With a pre-shared key, an empty **Local ID** sends the address of the
outgoing interface. The
pre-shared key is stored for the pair of identities: the local ID (or
address) and the accepted peer ID (or, with a static remote gateway, its
address). If the peer sends a different identity than expected, for example
a host name instead of its address, the key is not found and the
authentication fails; set **Accepted Peer ID** to what the peer really
sends.

### Remote gateways with a dynamic address

With **Dynamic DNS**, the firewall resolves the host name when it starts a
negotiation, and IKE and ESP are opened in Local-In from any address on the
outgoing interface. When the tunnel comes up, the tunnel interface is updated to the addresses actually
used, so a change of the peer's address is followed at the next negotiation.
The tunnel can be started from both sides as long as the name resolves.

## Verification

1. **Dashboard > IPsec Monitor**: *Branch-Office* shows *Up*, phase 1 and
   the phase 2 selector up. The detail panel shows the negotiated proposals,
   the identities and the time to the next rekey.
2. **Network > Diagnostics**, tab **Route Lookup**: the destination
   198.51.100.130 resolves to *Branch-Office*, with the tunnel state.
3. **Network > Diagnostics**, tab **Debug Flow**, mode **Trace**: a packet
   from 192.0.2.10 to 198.51.100.130 is *Allowed by policy Head office to
   branch*; with incoming interface *Branch-Office*, a packet from
   198.51.100.130 to 192.0.2.10 is allowed by *Branch to head office*.
4. **Network > Diagnostics**, tab **Ping & Traceroute**: ping a branch host
   with **Source** port1 (LAN), so that the ping is sent from an address
   inside the selectors.
5. **Log & Report > Forward Traffic**: sessions of the tunnel policies, when
   they log their traffic.

See [Monitoring & troubleshooting](monitoring.md) for the monitor, the
events and a step-by-step troubleshooting chart.

## Troubleshooting

| Symptom | Likely cause | What to check |
|---|---|---|
| Events show *IPsec peer not responding* | IKE does not reach the peer, or the answer does not come back | Remote gateway address; UDP 500 and 4500 open on both sides; a Local-In DENY or Geo Blocking profile; the peer has a tunnel for this firewall's address |
| *IPsec negotiation failed* with *NO_PROPOSAL_CHOSEN* in phase 1 | No common phase 1 proposal or Diffie-Hellman group, or different IKE versions | Set one identical proposal and group on both sides (for example AES256-SHA256, group 20); check **IKE** |
| *IPsec negotiation failed* with an authentication failure | Pre-shared key differs, or the identities do not match | Enter the key again on both sides; compare **Local ID** and **Accepted Peer ID** with what the other side sends and expects; with certificates, the CA and the identity in the certificate |
| *IPsec negotiation failed (no matching tunnel)* | The peer connects from another address or with another identity than configured | The peer's real public address (NAT in front of it); **Accepted Peer ID**; IKE version and mode |
| Phase 1 up, phase 2 fails with *NO_PROPOSAL_CHOSEN* | Phase 2 proposals or PFS differ | Same proposal on both sides; PFS on both sides with a common group, or off on both |
| Phase 1 up, phase 2 fails with *TS_UNACCEPTABLE* | Selectors do not match | Local and remote networks mirrored exactly; with IKEv1 one selector on each side |
| Tunnel up, no traffic | Missing route or policy, or traffic outside the selectors | Static route to the tunnel interface; policies in both directions above the internet policy; Debug Flow trace; the remote side's route back |
| Tunnel up, traffic in one direction only | Policy or route missing on one side | The policy for the other direction; the route on the remote gateway |
| Phase 1 and phase 2 up, but no packets arrive (received bytes stay 0) | A device in the path blocks plain ESP | Set **NAT Traversal** to **Forced** on both sides |
| Small packets pass, large transfers stall | Packets with the encryption overhead exceed the path MTU, and the messages that report it are blocked | Ping a remote host with growing **Packet size**; allow ICMP *fragmentation needed* and ICMPv6 *packet too big* on the path; lower the MTU of the hosts or the remote tunnel |
| Tunnel fails at the first phase 2 rekeying | PFS is on at one side only: with IKEv2 the first phase 2 is created without a Diffie-Hellman exchange, so the difference shows only at the rekeying | PFS on both sides with a common group, or off on both |
| Large IKE messages with certificates do not arrive | Fragmented UDP is dropped on the path | **IKE Fragmentation** on |

ESP adds about 50 to 80 bytes to each packet (new IP header, ESP header,
initialisation vector, padding, integrity check, and 8 bytes of UDP with NAT
traversal); a 1,500-byte packet from the LAN does not fit unchanged into a
1,500-byte internet link.

## Limitations

- A tunnel uses one outgoing interface; it does not move to another
  internet link when that link fails.
- All selectors of a tunnel share one phase 2 proposal, PFS setting and
  lifetime; an IKEv1 tunnel has one selector.
- Remote networks are routed with static routes; routes are not added from
  the selectors.
- NAT traversal can be forced but not switched off.

## Related guides

- [IPsec overview](index.md), [Remote access](remote-access.md),
  [Monitoring & troubleshooting](monitoring.md)
- [Static & Policy Routes](../../routing.md),
  [Firewall Policy](../../firewall-policy.md),
  [Interfaces & Zones](../../interfaces-zones.md)
- [Certificates](../../system/certificates.md)
- [Network Diagnostics](../../diagnostics.md)
