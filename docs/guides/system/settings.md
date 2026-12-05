# Settings

**Menu:** System > Settings

**System Settings** holds the firewall-wide settings on one page: name and
time, access to the management interfaces, login lockout, outgoing e-mail,
certificate requests from Let's Encrypt, language, the NAT mode and IP
versions, LLDP and device detection. Changes are made in the form and become
active with **Apply** at the bottom of the page.

Some sections hide rarely changed fields behind **Advanced options**. The
panel on the right holds the [API Preview](api.md#finding-the-endpoint-for-a-task)
and links to related pages.

![Administration Settings](../../assets/screenshots/system/settings-admin.png)

## Host name and domain

| Field | Description |
|---|---|
| Host name | Name of the firewall, up to 63 characters. Shown in the header of the web interface and in the logs. |
| Domain | Advanced option. Completes the firewall's name (*host name.domain*) for the local DNS zone, the GUI certificate and syslog, and is the default domain of DHCP clients on interfaces that set none. Empty uses *internal*. |

## System Time

| Field | Description |
|---|---|
| Current system time | The firewall's clock, for reference. |
| Time zone | Time zone of the clock, the logs and schedules. |
| Set Time | **NTP**: the clock follows time servers. **Manual settings**: the clock is set once to **Date** and **Time** when you apply; NTP synchronisation is turned off. |
| Select server | **Default**: the public NTP pool. **Custom**: the servers in **NTP servers**. |
| NTP servers | Host names or addresses, one per row, up to ten. |
| Serve time to local clients (NTP server) | Answer NTP requests of other devices. The firewall synchronises its own clock either way. |
| Listen on Interfaces | Interfaces that answer NTP. None selected: all internal interfaces. WAN interfaces answer only when selected; the page then warns that every source on that interface is answered, so restrict the sources with a [Local-In policy](../local-in-policy.md). |

## Administration Settings

| Field | Description |
|---|---|
| HTTPS port | Port of the web interface (default 443). After **Apply** the web interface restarts on the new port and the page moves there. The service ADMIN-HTTPS of the Local-In policies follows the port. |
| Redirect HTTP to HTTPS | Answer HTTP on port 80 with a redirect to the HTTPS port. |
| HTTPS server certificate | Certificate of the web interface, from [Certificates](certificates/index.md). |
| SSH port | Port of the SSH service (default 22). The service ADMIN-SSH follows it. |
| Idle timeout | Minutes (1 to 1440) of inactivity before a web interface session ends. Default 240. |
| Post-quantum Key Exchange | On (default): the web interface, the REST API and SSH offer the hybrid key exchange (X25519 with ML-KEM-768) to clients that support it; other clients use the classical key exchange. Off: classical only. Apply restarts the web interface and SSH. See [Post-quantum cryptography](certificates/post-quantum.md). |

Which interfaces and addresses reach the web interface and SSH is decided by
the administrative access of the interfaces and the
[Local-In policies](../local-in-policy.md); who may sign in is decided by the
[administrators](administrators.md).

## Login Lockout

![Login Lockout and Locked-out Addresses](../../assets/screenshots/system/settings-lockout.png)

| Field | Description |
|---|---|
| Lock out failed logins | A source address with repeated failed SSH or web interface sign-ins is blocked from the SSH and web interface ports of every interface. Off: no address is blocked. |
| Never lock out | Address objects, groups and addresses that are never locked out, however many sign-ins fail. Locked-out addresses in this list are unlocked when the setting is applied. |
| Failed logins | Advanced option. Failed sign-ins of one address within the time window that lock it out. Default 6. |
| Time window (minutes) | Advanced option. Failed sign-ins are counted for this long (default 60). A successful sign-in or an unlock restarts the count. |
| Lockout duration (minutes) | Advanced option. How long an address stays locked out (default 60). 0 keeps it locked out until it is unlocked or the firewall restarts. |

**Locked-out Addresses** lists the blocked addresses with their country, the
service (SSH or Web GUI), the number of failed sign-ins, the user names that
were tried, and the time of the lockout and of its end. Select addresses and
click **Unlock**, or **Unlock all**. Locks and unlocks are recorded in
**Log & Report > Events** (System Events, category *login*).

## Email Service

The mail server for alerts the firewall sends, such as service check alerts.

| Field | Description |
|---|---|
| SMTP Server | Host name or address of the mail server. |
| Port | Port of the mail server, for example 25, 587 or 465. |
| Authentication | Sign in to the mail server with **Username** and **Password**. A stored password is kept when the field is left empty. |
| Security Mode | **STARTTLS**: encryption is used whenever the server offers it. **SMTPS**: TLS from the start of the connection (usually port 465). |
| Verify server certificate | Advanced option. Check the mail server's certificate. |
| Send test email | Sends a test message to the **Recipient** with the applied settings; apply changes first. The result is shown next to the button. |

## ACME / Let's Encrypt

Settings for certificates requested from Let's Encrypt on
[Certificates](certificates/index.md#request-a-certificate-from-lets-encrypt).
The section is shown when the ACME client is installed.

| Field | Description |
|---|---|
| CA environment | **Production** issues trusted certificates. **Staging (test)** issues untrusted test certificates with high rate limits; use it to try a setup, then switch to production and renew the certificates. |
| Account email | Contact address of the ACME account, for expiry notices. Optional. |
| ACME interface | Interfaces that answer the HTTP-01 challenge. The certificate's domain names must resolve to their address. |
| Default key type | Advanced option. Preselected key type of new certificates: ECDSA P-256 (smaller and faster) or RSA for old clients. |
| Renew days before expiry | Advanced option. Certificates with automatic renewal are renewed this many days before they expire (default 30, at most a third of their lifetime). The update scheduler of [Firmware & Updates](firmware-updates.md) runs the renewals. |

HTTP-01 validation needs TCP port 80 of the ACME interface reachable from the
internet only while a certificate is requested: port 80 is then redirected to
the challenge responder, which serves only `/.well-known/acme-challenge/`, and
the redirect is removed right after. The web interface is never exposed by
it. Credentials for DNS-01 validation are stored per certificate.

## View Settings

| Field | Description |
|---|---|
| Language | Language of the web interface. |

## System Operation Settings


### NAT mode

| Field | Description |
|---|---|
| Central SNAT | **Off** (default): policy-based NAT. Every [firewall policy](../firewall-policy.md) has its own NAT settings (outgoing interface address or IP pools), and virtual IPs are applied by the policies that name them as destination. **On**: source NAT is configured in the [Central SNAT](../central-snat.md) table, and enabled virtual IPs apply on their own; firewall policies match the mapped, real address. |

Central SNAT can only be turned on while no firewall policy uses a virtual IP
or an IP pool. The panel on the right then lists those policies with links.
When you return to policy-based NAT, the Central SNAT rules are kept but hidden
and not applied; the page shows how many there are.

### IP versions

| Field | Description |
|---|---|
| IP versions | **IPv4 + IPv6** (default), **IPv6 only** or **IPv4 only**. When a version is turned off, the firewall drops its traffic before any policy, configures none of its addresses on the interfaces (except the kept ones), serves no DHCP or router advertisements for it, IPsec does not negotiate it, and its settings are hidden on the configuration pages. Objects of that version stay in the configuration and work again when it is turned back on. |
| Keep for the firewall itself | Interfaces that keep their addresses of the turned-off version for the firewall's own traffic: management (the Local-In policies decide), the firewall's own connections such as updates and DNS resolution, and with IPv6 only the IPv4 side of NAT64 (keep the internet uplink). Traffic of that version is never forwarded there. |
| DNS64 | IPv6 only. The DNS service answers AAAA queries for IPv4-only destinations with an address in the NAT64 prefix, so IPv6-only clients reach them through NAT64 policies. The same setting as on **Network > DNS**. |
| DNS64 prefix | Prefix of the synthesised addresses, also used by NAT64 policies. Empty: the well-known NAT64 prefix (RFC 6052). |

A note under the fields shows which IP version your own session uses and,
with IPv6 only, how many firewall policies translate IPv6 to IPv4 (NAT64).

An IP version change is applied with a rollback: a banner asks you to
**Confirm** within 60 seconds. The page confirms automatically when the
browser still reaches the firewall afterwards; otherwise the change is rolled
back, and the page reports what was restored. **Revert** undoes the change at
once.

## LLDP

| Field | Description |
|---|---|
| Receive LLDP | Learn neighbouring devices from their LLDP announcements. |
| Transmit LLDP | Announce the firewall with LLDP. |

These are the defaults for interfaces whose LLDP setting is *Use global
setting* in **Network > Interfaces**. Each interface can turn receiving and
transmitting on or off on its own; see
[SNMP and LLDP](snmp-lldp.md#lldp).

## Device Detection

Global settings of [Detected Devices](../../monitoring/detected-devices.md).
Detection runs on the interfaces with device detection turned on in
**Network > Interfaces**.

| Field | Description |
|---|---|
| Passive OS and device detection | Listens, without scanning, for DHCP, DHCPv6, mDNS, NetBIOS, SSDP, LLDP and CDP packets and identifies operating systems and device types. |
| TCP fingerprints | Samples one in eight new TCP connections of the clients (TTL, window size, option layout). |
| Use IPS logs | Reads HTTP user agents and TLS client fingerprints of the clients from the intrusion prevention logs. |
| List devices seen within (hours) | List window, 1 to 720 hours (default 24). Devices and addresses not seen for longer are left out of the device lists and of MAC address objects; their identity data is kept. |
| Forget devices offline for (days) | Identity data of devices not seen for longer is deleted, checked hourly (default 30). 0 keeps it. |
| Active SNMP probe | Advanced option, off by default. Queries the SNMP system group of devices on detection interfaces, at most every six hours per device; identified computers and phones are skipped. This sends packets to the devices. |
| SNMP version, Community, SNMP user, Security level, Authentication protocol / passphrase, Privacy protocol / passphrase | Advanced options. Credentials of the probe: a community for v2c, a user with its security level and keys for v3. Stored secrets are kept when the fields are left empty. |

## Example

Set the demo firewall to the time zone Europe/London with the time server of
the demo network, and serve time to the office network:

1. **Time zone**: *Europe/London*.
2. **Set Time**: *NTP*; **Select server**: *Custom*; **NTP servers**:
   203.0.113.53.
3. Turn on **Serve time to local clients (NTP server)** and select *port1
   (LAN)* in **Listen on Interfaces**.
4. Click **Apply**.

## Verification

1. **Current system time** shows the expected time after the page reloads.
2. After a port change, the web interface opens on the new port and the
   Local-In policy with ADMIN-HTTPS or ADMIN-SSH lists the new port.
3. **Send test email** reports *Sent*.
4. **Log & Report > Events** lists the configuration change with your user
   name.

## Limitations

- The web interface and SSH ports apply to every interface.
- Manual time setting turns NTP synchronisation off until NTP is selected
  again.

## Related guides

- [Administrators and admin profiles](administrators.md)
- [Certificates](certificates/index.md)
- [NAT](../central-snat.md)
- [Local-In Policy](../local-in-policy.md)
