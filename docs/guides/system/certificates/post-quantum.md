---
description: "Post-quantum cryptography in Boundgate: hybrid ML-KEM key exchange for IPsec, the web interface, SSH and OpenVPN, and pre-shared keys for WireGuard. What is protected, the defaults and how older peers are handled."
---

# Post-quantum cryptography

**Menus:** VPN > IPsec Tunnels; System > Settings (Administration Settings);
VPN > OpenVPN; VPN > WireGuard; Dashboard > IPsec Monitor, WireGuard Monitor

Boundgate protects the key exchange of its encrypted connections against
attacks with a future quantum computer. It combines the established
(classical) key exchange with **ML-KEM**, the post-quantum key encapsulation
mechanism standardised in FIPS 203. This combination is called a **hybrid**
key exchange. Peers and clients that support it use it automatically; all
others use the classical key exchange as before, so existing connections keep
working.

## What it is

Encrypted connections start with a key exchange: both ends agree on a secret
session key without sending it. Today's key exchanges (Diffie-Hellman,
elliptic curves such as X25519 and P-384) rely on mathematical problems that
a sufficiently large quantum computer could solve. Traffic that is recorded
today could then be decrypted later. This is known as **harvest now, decrypt
later**, and it is the reason to protect the key exchange now.

A **hybrid key exchange** runs a classical exchange and ML-KEM side by side and
derives the session key from both results. The connection stays secure as long
as at least one of the two is unbroken: ML-KEM protects against quantum
computers, the classical exchange protects against any weakness that might
still be found in the newer algorithm.

Authentication (certificates, signatures, SSH host keys) is checked only while
a connection is set up and can not be attacked afterwards from a recording.
Symmetric encryption with 256-bit keys (AES-256, ChaCha20) is considered
sufficient against quantum computers. Both therefore stay as they are.

### What is protected

| Connection | Mechanism | Default |
|---|---|---|
| IPsec (IKEv2) | ML-KEM-768 as additional key exchange next to the Diffie-Hellman group (RFC 9370), phase 1 and phase 2 rekeying | On, with classical fallback |
| Web interface (HTTPS) and REST API | TLS 1.3 hybrid groups X25519MLKEM768, SecP256r1MLKEM768, SecP384r1MLKEM1024 | On |
| SSH | Key exchange mlkem768x25519-sha256 (also sntrup761x25519-sha512) | On |
| OpenVPN | TLS 1.3 hybrid groups on the control channel, from which the data channel keys are derived | On (per instance) |
| WireGuard | Pre-shared key per peer, mixed into every handshake | Generated for new remote access devices |
| Captive portal, DNS over TLS and DNS over HTTPS, web proxy and SSL inspection | TLS 1.3 hybrid group X25519MLKEM768 | Always offered |
| Certificates | RSA and ECDSA | Unchanged |

## How it works

### TLS 1.3: web interface, OpenVPN, portal, DNS, proxy

In TLS 1.3 the client lists the key exchange groups it supports and sends a
key share for its preferred ones. The firewall picks a hybrid group when the
client offers one, otherwise a classical group:

| Client | Result |
|---|---|
| Current browsers (Chrome, Edge, Firefox, Safari), curl and other clients with OpenSSL 3.5 or later | X25519MLKEM768 |
| Clients without hybrid groups, and every TLS 1.2 connection | X25519 or an ECDHE curve, as before |

The TLS 1.3 handshake is signed as a whole, so an attacker can not remove the
hybrid group to force a classical exchange when both sides support it.

### SSH

OpenSSH clients from version 10.0 offer `mlkem768x25519-sha256` first
(version 9.9 supports it when selected), and the firewall's SSH server prefers
it as well. Older clients agree on `curve25519-sha256` or an ECDH curve.

### IPsec

IKEv2 keeps the Diffie-Hellman group in the first exchange (IKE_SA_INIT) and
runs ML-KEM in an additional exchange (IKE_INTERMEDIATE, RFC 9242) before the
peers authenticate. The keys of the IKE SA are derived from both exchanges.

```mermaid
sequenceDiagram
    participant I as Initiator
    participant R as Responder
    I->>R: IKE_SA_INIT: proposals (DH group + ML-KEM-768), DH public value
    R->>I: IKE_SA_INIT: chosen proposal, DH public value
    Note over I,R: keys from the DH exchange
    I->>R: IKE_INTERMEDIATE: ML-KEM-768 public key (encrypted)
    R->>I: IKE_INTERMEDIATE: ML-KEM-768 ciphertext (encrypted)
    Note over I,R: keys from DH and ML-KEM
    I->>R: IKE_AUTH: identity, authentication (covers all earlier messages)
    R->>I: IKE_AUTH: identity, authentication, first child SA
```

With the default setting each proposal is offered twice: first with ML-KEM,
then without it. A peer that supports RFC 9370 picks the hybrid proposal. A
peer without it does not know the additional transform, skips those
proposals and picks the classical one.

Child SAs (phase 2) take their first keys from the IKE SA, which is already
hybrid. With perfect forward secrecy (PFS) on, every rekeying runs the
Diffie-Hellman group and ML-KEM again.

### WireGuard

The WireGuard protocol has no post-quantum key exchange. It does mix an
optional **pre-shared key** (256 bit) into every handshake. An attacker who
later breaks the X25519 key exchange still needs the pre-shared key, so
recorded traffic stays protected. This holds as long as the pre-shared key
itself is never sent over a classically protected connection: it reaches a
device only in the QR code or configuration file shown on the firewall, or is
typed on both sides.

## Configuration example

All settings below are on by default. These steps show where they are and how
to change them.

### IPsec tunnel

1. Go to **VPN > IPsec Tunnels** and open the tunnel, here *Branch-Office*.
2. In **Phase 1 Proposal**, **Post-quantum Key Exchange** is set to
   **ML-KEM-768 hybrid, classical fallback**.

    ![Phase 1 proposal with the post-quantum key exchange setting](../../../assets/screenshots/post-quantum/ipsec-phase1.png)

    *Phase 1 proposal of the tunnel Branch-Office: the post-quantum key
    exchange below the Diffie-Hellman groups.*

3. In **Phase 2 Selectors**, open the selector. With **Enable perfect forward
   secrecy (PFS)** on, **Post-quantum Key Exchange** sets ML-KEM for each
   rekeying. All selectors of a tunnel share this setting.

    ![Phase 2 selector with PFS and the post-quantum key exchange](../../../assets/screenshots/post-quantum/ipsec-phase2.png)

    *Selector Branch-Office: PFS with group 20 and ML-KEM-768 for the rekeying.*

4. Click **Save**. The tunnel is renegotiated with the new proposals.

| Setting | Effect |
|---|---|
| Off (classical key exchange only) | Only the Diffie-Hellman groups. |
| ML-KEM-768 hybrid, classical fallback | Default. Hybrid with peers that support it, classical with all others. |
| ML-KEM-768 hybrid, required | Only hybrid proposals: peers without ML-KEM can not connect. |
| ML-KEM-1024 hybrid, classical fallback / required | As above with ML-KEM-1024 (larger keys, higher security level). |

The setting is available with IKE version 2. IKE version 1 has no additional
key exchanges; the field is hidden for it. Use **required** only when every
peer supports ML-KEM: the VPN clients built into Windows, macOS, iOS and
Android connect only with the fallback setting, and the client profile
download refuses tunnels set to required.

### Web interface and SSH

**System > Settings**, section **Administration Settings**:
**Post-quantum Key Exchange** (on by default) applies to the web interface and
to SSH.

![Administration settings with the post-quantum key exchange switch](../../../assets/screenshots/system/settings-admin.png)

*System > Settings, Administration Settings.*

Switched off, both offer only the classical key exchange. **Apply** restarts
the web interface and the SSH service.

### OpenVPN

**VPN > OpenVPN**, instance editor, section **Connection**:
**TLS Key Exchange**.

![OpenVPN instance with the TLS key exchange setting](../../../assets/screenshots/post-quantum/openvpn-tls.png)

*Instance SSL-Users, section Connection.*

| Setting | Effect |
|---|---|
| Hybrid ML-KEM, classical fallback | Default. X25519MLKEM768 with clients and servers that support it (OpenVPN 2.6 or later with OpenSSL 3.5 or later), X25519 or ECDHE with all others. |
| Classical only | X25519, P-256 or P-384. |

The setting applies to the instance on the firewall only. Downloaded client
configurations do not contain it, so older clients can always read them.
Only TLS 1.3 connections use a hybrid group; a client that negotiates
TLS 1.2 stays classical.

### WireGuard

**VPN > WireGuard**, **Add device** or **Create New** with type **Remote access
device**: **Pre-shared Key** is set to **Generate**. The key becomes part of
the QR code and the configuration file of the device.

![New WireGuard peer with a generated pre-shared key](../../../assets/screenshots/post-quantum/wireguard-peer-keys.png)

*New remote access device: key pair and pre-shared key generated on the firewall.*

For a **site-to-site** peer the other side needs the same pre-shared key, and
the firewall does not show a stored key again. Choose **Enter**, type the same
key on both firewalls (for example one created with `wg genpsk`), and save.

## Result

| Where | What you see |
|---|---|
| Dashboard > IPsec Monitor | A **PQ** label next to the phase 1 name and next to a selector when the SA was negotiated with ML-KEM; the tooltip names the method (for example ML-KEM-768). The column **Post-quantum Key Exchange** (hidden by default, column menu) lists it for every tunnel, *None (classical)* for classical SAs. The phase 1 and phase 2 proposals end with ML_KEM_768. |
| Dashboard > WireGuard Monitor, VPN > WireGuard | A **PSK** label next to every peer with a pre-shared key; the column **Pre-shared Key** (hidden by default) lists it. |
| Browser | The connection details of the browser name the key exchange, for example *X25519MLKEM768* in the security panel of the developer tools. |
| OpenVPN log | `Control Channel: TLSv1.3, ... key agreement: X25519MLKEM768` for each connection. |

From a computer with OpenSSL 3.5 or later and OpenSSH 9.9 or later:

```sh
# web interface: hybrid group
echo | openssl s_client -connect 192.0.2.1:443 -groups X25519MLKEM768 2>/dev/null | grep "Negotiated TLS1.3 group"
#   Negotiated TLS1.3 group: X25519MLKEM768

# SSH: hybrid key exchange
ssh -v -o KexAlgorithms=mlkem768x25519-sha256 admin@192.0.2.1 2>&1 | grep "kex: algorithm"
#   debug1: kex: algorithm: mlkem768x25519-sha256
```

## Why it works

### Hybrid groups in TLS 1.3

X25519MLKEM768 is one TLS "group" that carries two key shares: an X25519
public value and an ML-KEM-768 encapsulation key (together 1216 bytes from the
client). The server answers with its X25519 value and the ML-KEM ciphertext,
and both sides concatenate the two shared secrets as input to the TLS key
schedule. The web interface lists its groups in two preference levels: the
hybrid groups first, then X25519, P-256, X448, P-384 and P-521. When a client
supports a hybrid group, the server takes it, also when the client sent its
first key share for X25519 only; the client then sends the hybrid share in a
second ClientHello. A client without hybrid groups gets a classical group in
the same round trip as before.

The OpenVPN instances use the same mechanism with the groups
X25519MLKEM768 and SecP256r1MLKEM768 first. As a client, an instance sends key
shares for X25519MLKEM768 and X25519 together, so a classical server needs no
extra round trip.

### Additional key exchange in IKEv2

RFC 9370 adds the transform types *Additional Key Exchange 1* to *7* to the
IKEv2 proposal. The firewall puts ML-KEM into *Additional Key Exchange 1*
(transform ID 36 for ML-KEM-768, 37 for ML-KEM-1024). RFC 7296 requires a
responder to reject a proposal that contains a transform type it does not
know, so a peer without RFC 9370 rejects the hybrid proposals and accepts the
classical copies that follow them; this is why the fallback setting sends
both. As responder the firewall prefers its own order and therefore chooses
the hybrid proposal whenever the peer offered it.

The ML-KEM keys are exchanged in IKE_INTERMEDIATE, which is already encrypted
with the keys of the classical exchange and may be fragmented (IKE
fragmentation, RFC 7383). The large ML-KEM values therefore never enlarge the
unencrypted first message. The IKE_AUTH signature or MAC covers IKE_SA_INIT
and all IKE_INTERMEDIATE messages, so removing the hybrid proposal in transit
makes authentication fail instead of silently downgrading the tunnel.

For phase 2, the first child SA derives its keys from the IKE SA. Each later
rekeying with PFS runs a new Diffie-Hellman exchange and, through
IKE_FOLLOWUP_KE, a new ML-KEM exchange, so every child SA generation has fresh
hybrid keys.

### Pre-shared keys in WireGuard

WireGuard's Noise handshake mixes the pre-shared key into the chaining key
after the ephemeral and static X25519 exchanges. The transport keys depend on
it, so recording the handshake and later solving X25519 is not enough to
recover them. The protection depends on how the key travelled: the QR code or
file is shown on the firewall over its own HTTPS connection, which itself uses
the hybrid key exchange.

### SSH

`mlkem768x25519-sha256` concatenates the ML-KEM-768 shared secret and the
X25519 shared secret and hashes them into the exchange hash. The exchange hash
is signed by the host key, so a client and server that both support it can not
be pushed to a weaker method.

## Interoperability

| Peer or client | IPsec | TLS (web interface, OpenVPN) | SSH |
|---|---|---|---|
| Supports the hybrid method | Hybrid | Hybrid | Hybrid |
| Does not support it | Classical (fallback) | Classical | Classical |
| Setting "required" (IPsec only) and peer without ML-KEM | No connection | - | - |

## Limitations

- IKE version 1 tunnels use the classical key exchange only.
- IPsec clients built into the operating systems and most third-party IPsec
  peers without RFC 9370 support connect classically.
- WireGuard pre-shared keys of site-to-site peers are entered by hand on both
  sides.
- DNSCrypt servers use their own protocol with X25519 only;
  DNS over HTTPS upstreams use the hybrid group when the server supports it.
- Certificates remain RSA or ECDSA, because browsers and VPN clients do not
  accept post-quantum certificates.

## Related guides

- [Certificates](index.md)
- [IPsec overview](../../vpn/ipsec/index.md),
  [IPsec monitoring](../../vpn/ipsec/monitoring.md)
- [WireGuard](../../vpn/wireguard.md), [OpenVPN](../../vpn/openvpn.md)
- [Settings](../settings.md): administration settings
- [SSL/SSH Inspection](../../security-profiles/ssl-inspection.md)
