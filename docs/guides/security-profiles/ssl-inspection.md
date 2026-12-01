# SSL/SSH and Certificate Inspection

**Menu:** Security Profiles > SSL/SSH Inspection (proxy-based policies),
Security Profiles > Certificate Inspection (flow-based policies)

Most web traffic is encrypted with TLS. Without help, the firewall sees only
the addresses, the server name the client announces and, up to TLS 1.2, the
server's certificate. Inspection profiles decide how much of an encrypted
connection the other security profiles of a policy can see:

- **Certificate inspection** checks the server name and the certificate
  without decrypting anything. Web filtering then works on host names, and
  the profile itself can block or record connections by server name and
  reject bad certificates.
- **Full SSL inspection** (also called deep inspection) decrypts HTTPS on the
  firewall, so the web filter sees complete URLs, the AntiVirus and File
  Filter profiles see the files and blocked pages get a block page. The
  clients must trust the firewall's inspection CA.

The setting is chosen per [firewall policy](../firewall-policy.md) under
**Security Profiles > SSL/SSH Inspection**. Which profiles the field offers
depends on the policy's inspection mode:

| Inspection mode | Profiles offered | Page |
|---|---|---|
| Flow-based | Certificate inspection profiles | Security Profiles > Certificate Inspection |
| Proxy-based | SSL/SSH inspection profiles: no inspection, certificate inspection or full SSL inspection | Security Profiles > SSL/SSH Inspection |

Full SSL inspection decrypts traffic and therefore needs a proxy-based
policy; it is not offered in flow-based policies.

## Concepts

### Certificate inspection

When a client opens a TLS connection, it sends the name of the server it
wants to reach (Server Name Indication, SNI) in clear text. Up to TLS 1.2 the
server's certificate is also visible. Certificate inspection uses both:

- The server name is matched against block, monitor and exemption lists.
- The certificate is compared with a list of certificates known to belong to
  malware and botnet servers, and checked for expiry.
- Outdated protocol versions and connections without a server name can be
  blocked or recorded.

Nothing is decrypted, so no certificate has to be installed on the clients.
QUIC (HTTP/3) connections carry the server name as well and are checked the
same way.

### Full SSL inspection

With full SSL inspection the proxy terminates the client's HTTPS connection
and opens its own connection to the server. It verifies the server's
certificate, then presents the client with a certificate for the same server
name that is signed by the **inspection CA** of the firewall. The traffic in
between is available in clear text to the web filter, AntiVirus, File Filter,
Application Control and IPS profiles of the policy.

Clients accept these certificates only if the inspection CA is installed as
a trusted root certificate on them. Without it, browsers show a certificate
warning for every HTTPS site.

Some applications do not accept any certificate other than their own
(certificate pinning), and some connections should not be decrypted for
privacy reasons, such as banking or health services. These are listed as
**exemptions**: the proxy passes them through without decrypting them and
checks only their server name.

### The inspection CA

The firewall generates its own CA certificate for full SSL inspection:

| Property | Value |
|---|---|
| Name | *Policy Inspection CA (hostname)* |
| Key | RSA 2048 bit, SHA-256 signature |
| Validity | 10 years |

The CA is stored with the other certificate authorities in **System >
Certificates**. Instead of the generated CA, a profile can use any other CA
from **System > Certificates** that has a private key, for example a
subordinate CA issued by your organisation's own certificate authority. Its
certificates are then trusted wherever your organisation's root is trusted.

### Untrusted server certificates

With full SSL inspection the firewall, not the client, validates the
server's certificate. If it cannot be verified (expired, self-signed, wrong
name or unknown issuer), the setting **Untrusted SSL certificates** decides:

- **Block:** the client receives an error page from the firewall.
- **Allow:** the connection continues, and the client receives a certificate
  that it will not trust either, so the user still sees a warning.

## Configure SSL/SSH inspection (proxy-based policies)

### The SSL/SSH Inspection page

![SSL/SSH inspection profiles with the inspection CA](../../assets/screenshots/ssl-inspection/ssl-list.png)

The **Inspection CA** card shows the CA used by default, its expiry date
(**Valid until**) and its **SHA-256 fingerprint**. **Download** saves the CA
certificate for installation on the clients. On a new firewall the card
shows **Generate CA certificate** instead; full SSL inspection is not
possible until a CA exists. The **Inspection engine** card shows whether the
proxy is running.

The predefined profiles are:

| Profile | Inspection method | Editable |
|---|---|---|
| certificate-inspection | SSL Certificate Inspection | No (lock icon) |
| deep-inspection | Full SSL Inspection | No |
| custom-deep-inspection | Full SSL Inspection | Yes |
| no-inspection | No Inspection | No |

Read-only profiles can be viewed and cloned. The full inspection profiles
start with the categories *Banking*, *Finance* and *Software Updates* and a
list of well-known services that pin their certificates as exemptions.

### Create an SSL/SSH inspection profile

1. If the **Inspection CA** card shows **Generate CA certificate**, click it
   (or select your own CA in the profile).
2. Click **Create New**, or select *custom-deep-inspection* and choose
   **Clone**.
3. Enter a **Name** and choose the **Inspection method**.
4. For **Full SSL Inspection**, choose the **CA certificate**, the handling
   of **Untrusted SSL certificates** and the **SSL Inspection Exemptions**.
5. Click **OK**.
6. Open the policy in **Policy & Objects > Firewall Policy**, set the
   **Inspection mode** to **Proxy-based**, switch on **SSL/SSH Inspection**
   under **Security Profiles** and select the profile.
7. Install the CA certificate on the clients (see below).

![SSL/SSH inspection profile with full SSL inspection](../../assets/screenshots/ssl-inspection/ssl-edit.png)

| Field | Description |
|---|---|
| Name | Up to 35 letters, digits, dots, dashes and underscores; unique. |
| Comments | Free text shown in the list. |
| Inspection method | **SSL Certificate Inspection** checks the server name of HTTPS connections without decryption. **Full SSL Inspection** decrypts HTTPS. **No Inspection** passes HTTPS through unchecked. |
| CA certificate | Full SSL inspection: **Inspection CA of this firewall** or another CA with a private key from System > Certificates. Signs the certificates shown to the clients. **Download** saves the selected CA. |
| Untrusted SSL certificates | Full SSL inspection: **Block** (default) shows an error page; **Allow** passes the connection with a certificate the client will not trust. |
| Inspected ports | Information: HTTP 80, HTTPS 443. |
| Web categories | Under **SSL Inspection Exemptions**, full SSL inspection: connections to sites of these web categories (from the web category database) are never decrypted, for example banking and health. |
| Addresses | Under **SSL Inspection Exemptions**, full SSL inspection: host names or `*.domain` wildcards, one per line, that are never decrypted. Use it for applications that pin their certificates. |

### Install the CA certificate on the clients

1. On **Security Profiles > SSL/SSH Inspection**, click **Download** in the
   **Inspection CA** card. The file is a PEM certificate (`.crt`). It holds
   the public certificate only; the private key never leaves the firewall.
2. Compare the **SHA-256 fingerprint** shown in the card with the
   fingerprint of the downloaded file before you distribute it.
3. Install it as a trusted root certification authority on the clients:
   - **Managed computers:** distribute it with your directory group policy
     or device management system into the computer's trusted root store.
   - **Single computers:** import it into the operating system's trusted
     root store (on Windows *Trusted Root Certification Authorities*, on
     macOS the System keychain with *Always Trust*, on Linux the
     distribution's CA bundle).
   - **Browsers with their own certificate store** must trust it as well,
     either by importing it there or by enabling the browser's option to
     use the operating system's roots.
   - **Mobile devices:** install the profile or certificate and enable full
     trust for it in the device settings.
4. Open an HTTPS site through the policy and check the certificate in the
   browser: it is issued by the inspection CA.

Guests and devices you do not manage cannot be given the CA. Use
certificate inspection for them, or full inspection only with the
categories and hosts they need exempted.

## Configure certificate inspection (flow-based policies)

### The Certificate Inspection page

![Certificate inspection profiles](../../assets/screenshots/ssl-inspection/cert-list.png)

| Column | Description |
|---|---|
| Name | Profile name. |
| Server names | Number of blocked, monitored and exempt server names. |
| Certificate checks | Actions of the certificate checks, such as *Malicious: Block* and *Expired: Block*. |
| Status | State of the inspection instance running the profile, with its port and memory, or *Not used by a policy*. |
| Comments | Description. |
| Ref. | Number of firewall policies that use the profile. |

The predefined profile *certificate-inspection* blocks malicious and
expired certificates and has no server name lists.

### Create a certificate inspection profile

1. Go to **Security Profiles > Certificate Inspection** and click **Create
   New**, or clone a profile.
2. Enter a **Name** and set the **Certificate Inspection Options**.
3. Under **Server Name Filter**, enter the host names to block, monitor or
   exempt, one per line.
4. Under **Advanced**, choose **When the inspection is unavailable**.
5. Click **Save**.
6. Open a flow-based policy, switch on **SSL/SSH Inspection** under
   **Security Profiles** and select the profile.

![Certificate inspection profile Office-TLS](../../assets/screenshots/ssl-inspection/cert-edit.png)

| Field | Description |
|---|---|
| Name | Up to 35 letters, digits, dots, dashes and underscores; unique. |
| Comments | Free text shown in the list. |
| Inspection method | Information: SSL certificate inspection (no decryption). |
| Malicious certificates | **Allow**, **Monitor** or **Block** (default) servers presenting a certificate on the abuse.ch SSL Certificate Blacklist (botnet and malware servers). |
| Expired certificates | **Allow**, **Monitor** or **Block** (default) servers with a certificate past its validity date. Only visible for TLS 1.2 and older. |
| Outdated SSL/TLS versions | **Allow** (default), **Monitor** or **Block** SSL 2.0, SSL 3.0, TLS 1.0 and TLS 1.1 connections. |
| Connections without server name | **Allow** (default), **Monitor** or **Block** TLS connections that announce no server name, such as connections to bare IP addresses. |
| QUIC (HTTP/3) | **Inspect** (default): server names of QUIC connections are checked too. **Block**: QUIC is dropped and browsers fall back to TLS over TCP. |
| Block | Host names whose connections are blocked. |
| Monitor | Host names whose connections are allowed and recorded as events. |
| Exempt from inspection | Host names that are neither blocked by these lists nor inspected by the IPS profile of the same policy, for example banking or video conferencing. |
| When the inspection is unavailable | **Pass traffic (fail open)** (default) or **Block traffic (fail closed)**; see [Intrusion Prevention](intrusion-prevention.md#when-an-instance-is-unavailable). |

Host name patterns:

| Pattern | Matches |
|---|---|
| `example.com` | The domain and all its subdomains. |
| `*.example.com` | Only the subdomains. |
| `ads*.example.com` | Names whose first label starts with *ads*, for example `ads1.example.com`. |

The profile runs in the inspection instance of the policy, together with
its IPS and application control profiles.

## Examples

### Certificate checks for the office

In the demo configuration, the flow-based policy *LAN to Internet* uses the
certificate inspection profile *Office-TLS*:

| Setting | Value |
|---|---|
| Block | `remote-desktop.example.net` |
| Monitor | `video.example.com` |
| Malicious certificates, Expired certificates | Block |

When a client opens `https://remote-desktop.example.net/`, the connection
is dropped and **Log & Report > Security** records *Blocked by certificate
inspection 'Office-TLS': ... remote-desktop.example.net*. Connections to
`video.example.com` pass and are recorded as monitored. No certificate is
installed on the clients.

### Full inspection for guest web traffic

In the demo configuration, the proxy-based policy *Guest internet* uses the
SSL/SSH inspection profile *Guest-Deep*:

1. The inspection CA was generated with **Generate CA certificate**.
2. *Guest-Deep* was cloned from *custom-deep-inspection*: **Full SSL
   Inspection**, CA **Inspection CA of this firewall**, **Untrusted SSL
   certificates** **Block**, the exempt categories *Banking*, *Finance* and
   *Software Updates*, and the addresses `secure.example.org` and
   `*.pay.example.com`.
3. The policy uses the web filter profile *Guest*, so with decryption the
   web filter sees the complete URL of HTTPS requests and blocked pages show
   a block page.

On devices that do not trust the inspection CA, decrypted sites show a
certificate warning. For a guest network this is usually acceptable only
with a captive portal that offers the CA for download; otherwise prefer
certificate inspection.

### Exempting an application that pins its certificate

If an application stops working after full SSL inspection was enabled (for
example its log shows certificate or handshake errors), find its server
names in **Log & Report > Forward Traffic** and add them under **SSL
Inspection Exemptions > Addresses**, for example `*.sync.example.com`.

## Verification

- **Certificate in the browser:** with full inspection, the certificate of
  an HTTPS site is issued by the inspection CA; with exemptions or
  certificate inspection it is the server's own certificate.
- **Events:** **Log & Report > Security** (view *SSL inspection*) lists
  blocked and monitored server names and certificate checks with the policy
  and profile. The **Security** dashboard counts them.
- **Status:** a certificate inspection profile shows **Running** with its
  instance port; the **Inspection Instances** tab of **Security Profiles >
  Intrusion Prevention** shows all instances. The **Inspection engine** card
  of the SSL/SSH Inspection page shows the proxy state.
- **Lookup:** **Security Profiles > Diagnostics** shows whether a host name
  is blocked, monitored or exempt in each profile; see
  [Diagnostics](diagnostics.md).

## Limitations

- Full SSL inspection needs a proxy-based policy and covers HTTP on port 80
  and HTTPS on port 443. Other TLS services and SSH are not decrypted; SSH
  connections can be recognised and controlled with
  [Application Control](application-control.md).
- Clients must trust the inspection CA. Devices that cannot be configured
  show certificate warnings for decrypted sites.
- Applications that pin their certificates fail with full inspection unless
  they are exempted.
- Certificate inspection depends on the server name sent by the client.
  Connections with Encrypted Client Hello hide it, and TLS 1.3 encrypts the
  certificate, so the expiry and certificate checks apply to TLS 1.2 and
  older only.
- In proxy-based policies that use a web filter or full SSL inspection, QUIC
  is blocked so that browsers use TLS over TCP, which the proxy can handle.

## Related

- [Security Profiles](index.md)
- [Web Filter](web-filter.md)
- [AntiVirus](antivirus.md)
- [Intrusion Prevention](intrusion-prevention.md)
- [Firewall Policy](../firewall-policy.md)
