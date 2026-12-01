# Monitoring & troubleshooting

**Menus:** Dashboard > IPsec Monitor; Log & Report > Events; Network >
Diagnostics; Dashboard > Firewall User Monitor

This page shows where the state of IPsec tunnels is visible, what the IPsec
events mean, and how to find the cause when a tunnel does not come up or
carries no traffic. The configuration is described in
[Site-to-site tunnels](site-to-site.md) and [Remote access](remote-access.md).

## IPsec Monitor

**Dashboard > IPsec Monitor** shows every tunnel with its live state: phase 1,
the phase 2 selectors, traffic and uptime, and for dial-up tunnels the
connected users. The columns, summary cards and actions are described in
[VPN monitors and VPN Map](../monitors.md#ipsec-monitor).

<figure markdown="span">
  ![Dashboard > IPsec Monitor with a site-to-site tunnel and a connected user](../../../assets/screenshots/ipsec/ipsec-monitor.png)
  <figcaption markdown="span">**Dashboard > IPsec Monitor**: *Branch-Office* up, and *Remote-Access* expanded with the connected user *alice*</figcaption>
</figure>

For troubleshooting, three parts of the monitor are the most useful:

- **Status** combines the phases: *Up* (phase 1 and all selectors up),
  *Partially up* (some selectors down), *Phase 1 up* (no phase 2),
  *Connecting*, *Down* or *Disabled*. A dial-up tunnel without users shows
  *Waiting for users*.
- The **detail panel** of a tunnel shows what was really negotiated: the
  IKE version, the authentication type, the local and peer identities, the
  local and remote addresses and ports (port 4500 means NAT traversal is in
  use), the phase 1 and phase 2 proposals, and the time to the next rekey.
- **Bring Up** and **Bring Down** start or end the negotiation of a tunnel
  at once, without waiting for traffic. **Show matching logs** opens the
  tunnel's events of the last 24 hours.

Connected remote access users are also listed in **Dashboard > Firewall
User Monitor**, with the source *IPsec* and the method, for example *EAP
(Local)*.

## Events

**Log & Report > Events**, type **VPN Events**, records the IPsec events. The
**VPN Tunnel** column names the tunnel.

| Event | Meaning | Next step |
|---|---|---|
| IPsec tunnel up | Phase 1 established with the peer address shown | None |
| IPsec tunnel down | Phase 1 deleted, by either side, by dead peer detection, or by a configuration change | If unexpected, check the peer and the events before it |
| IPsec tunnel brought up / down by an administrator | **Bring Up** or **Bring Down** in the monitor, with the administrator | None |
| IPsec peer not responding | No answer to IKE after all retransmissions | Address of the peer, UDP 500 and 4500 on both sides, the peer's configuration |
| IPsec negotiation failed | The peer refused a proposal (*NO_PROPOSAL_CHOSEN*), the selectors (*TS_UNACCEPTABLE*) or the authentication, or this firewall refused the peer's authentication | Compare the item named in the message with the peer |
| IPsec negotiation failed (no matching tunnel) | A peer connected whose address, identity or IKE version matches no enabled tunnel | The peer's public address and identity, **Accepted Peer ID**, IKE version |
| Dial-up user connected | A remote access user signed in and was admitted, with tunnel and public address | None |
| Dial-up user disconnected | The user's SA ended | None |
| Dial-up user disconnected by an administrator | **Disconnect** in the monitor | None |
| Dial-up user refused | The sign-in succeeded but the admission failed; the message gives the reason | Group membership of the user; a policy from the tunnel that lists the user or a group |

For IKEv1 tunnels with XAuth, the type **User Events** records each password
check as *User authentication successful* or *User authentication failed*
(object *IPsec XAuth*), with the reason of a failure.

Routine messages of the IKE daemon are recorded as debug events only when
**Record debug events** is on in the log settings, and shown with the type
**Debug Events**.

## Diagnostics tools

**Network > Diagnostics** (see [Network Diagnostics](../../diagnostics.md))
helps with the parts outside the tunnel itself:

| Tool | Use for IPsec |
|---|---|
| Route Lookup | Shows the route of a destination; for a route through a tunnel, whether the tunnel is up |
| Debug Flow, mode Trace | Shows which policy admits or denies a packet into or out of a site-to-site tunnel, and every policy checked before it |
| Ping & Traceroute | Pings a remote host from an internal **Source**, so that the packet matches the selectors; **Packet size** finds MTU problems |
| Packet Capture | On the outgoing interface with the peer's address as **Host**: shows whether IKE (UDP 500, 4500) and ESP leave and arrive |

## Troubleshooting step by step

Work from the outside in: first the connection between the gateways, then
phase 1, phase 2, and finally routing and policies.

```mermaid
flowchart TD
    A(["Tunnel not working"]) --> Q1{"Events: IPsec peer<br/>not responding?"}
    Q1 -- yes --> X1["Peer address, UDP 500 and 4500,<br/>Local-In DENY, Geo Blocking;<br/>capture on the outgoing interface"]
    Q1 -- no --> Q2{"IPsec Monitor:<br/>phase 1 up?"}
    Q2 -- no --> X2["NO_PROPOSAL_CHOSEN: IKE version,<br/>phase 1 proposal and DH group.<br/>Otherwise: pre-shared key, Local ID,<br/>Accepted Peer ID, certificates"]
    Q2 -- yes --> Q3{"Phase 2<br/>selector up?"}
    Q3 -- no --> X3["TS_UNACCEPTABLE: mirror the selectors<br/>(IKEv1: one selector).<br/>Otherwise: phase 2 proposal, PFS group"]
    Q3 -- yes --> Q4{"Route Lookup:<br/>destination in the tunnel?"}
    Q4 -- no --> X4["Static route to the tunnel interface;<br/>Stop Policy Routing<br/>above policy routes"]
    Q4 -- yes --> Q5{"Debug Flow: allowed<br/>by a tunnel policy?"}
    Q5 -- no --> X5["Policy for this direction,<br/>above the internet policy"]
    Q5 -- yes --> Q6{"Monitor: bytes<br/>received increase?"}
    Q6 -- no --> X6["Remote side: route, policy, selectors;<br/>ESP blocked: NAT Traversal Forced"]
    Q6 -- yes --> X7["Large packets fail only:<br/>MTU on the path"]
    classDef decision stroke:#C03E14,stroke-width:2px
    class Q1,Q2,Q3,Q4,Q5,Q6 decision
```

For remote access, start with the events: *Dial-up user refused* and the
XAuth user events name the reason directly. See the troubleshooting tables of
[Site-to-site tunnels](site-to-site.md#troubleshooting) and
[Remote access](remote-access.md#troubleshooting).

## Why it works

The monitor reads the state of the IKE daemon: every IKE SA with its child
SAs, counters and negotiated algorithms. A site-to-site tunnel's selectors
are one child SA, so they are up or down together. A dial-up tunnel has one
IKE SA per connected user; the monitor matches it with the user identity
that the admission check recorded, which adds the groups and the sign-in
method.

The events come from the messages of the IKE daemon and of the dial-up
admission. The firewall classifies these messages into the event types,
combines repeated messages into one entry, and links them to the tunnel by
its name. IKE messages that the peer sends as error notifications, such as
*NO_PROPOSAL_CHOSEN* or *AUTHENTICATION_FAILED*, report the peer's view;
when only this firewall logs a failure, the peer usually reported the
problem in its own log.

## Related guides

- [IPsec overview](index.md), [Site-to-site tunnels](site-to-site.md),
  [Remote access](remote-access.md)
- [VPN monitors and VPN Map](../monitors.md)
- [Logs and reports](../../../monitoring/logs.md),
  [Network Diagnostics](../../diagnostics.md),
  [Firewall User Monitor](../../../monitoring/firewall-user-monitor.md)
