# DNS

**Menu:** Network > DNS; Network > DNS Servers

The firewall is a caching DNS server for its internal networks. It resolves
names itself from the root servers or forwards the queries to upstream DNS
servers, optionally encrypted. It answers names of its own: the names of the
firewall, of devices and DHCP clients, and the zones and records of its DNS
database.

Two pages hold the configuration:

- **Network > DNS** sets how the firewall resolves names (the upstream DNS
  servers and their protocols), the cache, the certificate for encrypted DNS
  service and the local domain.
- **Network > DNS Servers** sets on which interfaces the firewall answers DNS
  queries (**DNS Service on Interface**) and holds the local zones and
  records (**DNS Database**).

## Concepts

### Resolution

Every query a client sends to the firewall is answered in this order:

1. From the **DNS database**: the local zones, the names of the firewall and
   the registered devices and DHCP clients (depending on the mode and view
   of the interface).
2. From the cache, when the answer is still valid.
3. From the upstream: either recursively from the root servers or by
   forwarding to the configured DNS servers.

### DNS service per interface

The firewall answers DNS only on the interfaces listed under **DNS Service on
Interface**. On every other interface, queries to the firewall are refused.
Each entry sets:

- the **Mode**: **Recursive** answers from the DNS database first and
  resolves everything else through the upstream; **Non-Recursive** answers
  only from the DNS database and refuses other queries; **Forward to System
  DNS** always asks the upstream servers and ignores the DNS database.
- the **View**: which zones of the DNS database the clients of the interface
  see. **Shadow** zones are for internal clients and include the names of
  devices and DHCP clients; **Public** zones are for interfaces whose clients
  must see only public names.
- the protocols the firewall offers there: plain DNS, DNS over TLS and DNS
  over HTTPS.

Adding a DNS service opens the DNS ports to the firewall on that interface
automatically; no [Local-In policy](local-in-policy.md) is needed.

### DNS database

The DNS database holds zones, each for one domain, with their records.

- An **authoritative** zone owns its domain: names that are not listed do
  not exist (the answer is NXDOMAIN). Use it for an internal domain such as
  `office.example.net`.
- A **non-authoritative** zone (split DNS) answers only the names it lists;
  every other name of the domain is resolved normally. Use it to give
  internal clients a different address for a single public name, for
  example the internal address of a web server that is published through a
  [virtual IP](objects.md).

The local domain (and the system domain) holds the names of the devices and
DHCP clients. Such a zone is listed as **Dynamic** in the DNS database and is
never authoritative.

## Configure the DNS settings

1. Go to **Network > DNS**.
2. Choose how the firewall resolves names under **DNS servers**.
3. For **Specify**, enter the servers and the protocols.
4. Click **Show advanced options** in the sections for the server
   selection, cache and DNS64 settings.
5. Click **Apply**.

![DNS settings with a specified upstream server and its status](../assets/screenshots/dns/dns-settings.png)

### DNS servers

| Field | Description |
|---|---|
| DNS servers | **Root servers**: the firewall resolves names itself, starting at the root servers (recursive resolver). **ISP / WAN**: queries are forwarded to the DNS servers learned on the WAN connections and to the system DNS servers of **System > Settings**. **Specify**: queries are forwarded to the servers entered below. |
| Well-known servers | Fills in the IPv4 and IPv6 addresses and the server host names of a well-known public resolver. **Custom** keeps your own entries. |
| Primary DNS server / Secondary DNS server | IPv4 addresses of the upstream DNS servers. |
| Local domain name | Domain of the devices and DHCP clients, for example `home.arpa`. Empty: the system domain. The DHCP clients of an interface with its own DHCP **Domain** are registered in that domain instead. |

### DNS Protocols

Shown for **Specify**.

| Field | Description |
|---|---|
| DNS (UDP/53) | Plain DNS on port 53 (UDP, and TCP for large answers). |
| TLS (TCP/853) | DNS over TLS: queries are encrypted, and the server certificate is checked against the server host name. |
| HTTPS (TCP/443) | DNS over HTTPS: queries are encrypted and look like web traffic. It needs the package *dnscrypt-proxy2*; without it the switch shows that the package is missing. |
| Primary / Secondary server hostname | Shown with TLS or HTTPS for each server that is filled in (IPv4 and IPv6). The name in the server's certificate, for example `dns.example.net`, used to verify the certificate and as the web address for HTTPS. Empty: queries are encrypted, but the certificate is not verified. |
| Server selection | Advanced. **Least RTT**: the server and protocol with the lowest round-trip time; all answering servers of that protocol are used. **Failover**: in the configured order, per server first DNS, then TLS, then HTTPS; the next one is used only when the current one stops answering. |
| Timeout (seconds) | Advanced. How long a health check waits for an answer, 1-10 seconds (default 5); also the query timeout of DNS over HTTPS. |
| Retry | Advanced. Attempts per health check before a server and protocol count as failed, 1-5 (default 2). |

At least one protocol must be on. With several protocols the firewall checks
every server over each of them and uses one at a time, so choose protocols
that all servers support.

### IPv6 DNS Settings

| Field | Description |
|---|---|
| Primary DNS server / Secondary DNS server | IPv6 addresses of the upstream DNS servers, used with the IPv4 servers. |

### Upstream DNS Status

For **Specify**, a table shows each server with its host name and the result
of the last check per protocol (round-trip time, **Unreachable**, or not
checked). The line below it names the protocol and server in use. The
servers are checked every minute and after every change; **Check now** runs a
check at once. For **Root servers** and **ISP / WAN**, the field **Upstream
in use** shows the servers or the recursive resolution in use.

### DNS Cache

| Field | Description |
|---|---|
| Cache size (MB) | Advanced. Memory for cached answers, 1-1024 MB (records use twice this). Empty: 4 MB. |
| Maximum cache TTL (seconds) | Advanced. Answers are kept at most this long, even when their TTL is longer, 60-604800 seconds. Empty: 86400 (one day). |
| Cache negative responses | Keep "name does not exist" answers in the cache (on by default). Off: such names are asked again every time. |

### DNS over TLS / HTTPS Service

Settings for the interfaces that offer encrypted DNS to their clients on
**Network > DNS Servers**.

| Field | Description |
|---|---|
| SSL certificate | Server certificate presented to DNS over TLS and DNS over HTTPS clients, from **System > Certificates**. Renewed certificates are picked up automatically. Both protocols need a certificate. |
| DNS over HTTPS port | TCP port of DNS over HTTPS (path `/dns-query`), default 443. Port 443 can only be used on interfaces without HTTPS administrative access, because the web interface listens there; the page shows on which interfaces the port is in use. |

### Local Network

| Field | Description |
|---|---|
| Register devices and DHCP leases | Devices and DHCP clients resolve by name in the local domain, including reverse lookups (on by default). They appear as dynamic entries in the DNS database. |
| DNS64 | Advanced. Synthesizes AAAA records for destinations that have only IPv4 addresses, for IPv6-only clients behind a NAT64 translator. |
| DNS64 prefix | Advanced. The prefix of the NAT64 translator, with its length (usually a /96). Shown when DNS64 is on. |

## DNS service on interface

![DNS Servers page with the DNS services and the DNS database](../assets/screenshots/dns/dns-servers.png)

1. Go to **Network > DNS Servers**.
2. Under **DNS Service on Interface**, click **Create New**, or select an
   entry and click **Edit**.
3. Fill in the fields below and click **OK**. The change is applied at once.

![DNS service on the voice VLAN](../assets/screenshots/dns/dns-service.png)

| Field | Description |
|---|---|
| Interface | The interface whose clients use the firewall as DNS server. Each interface can have one entry. |
| Mode | **Recursive**, **Non-Recursive** or **Forward to System DNS**, see [DNS service per interface](#dns-service-per-interface). |
| View | **Shadow**: internal zones and the names of devices and DHCP clients. **Public**: only the public zones, for interfaces that face external clients. Not shown for **Forward to System DNS**. |
| DNS Filter | A [DNS filter](security-profiles/index.md) profile for the queries of the clients of this interface (its connected IPv4 and IPv6 networks). Clients of a firewall policy with a DNS filter profile get both profiles: a name blocked by either is blocked. The list shows the number of firewall policies with a DNS filter in addition. |
| DNS (UDP/TCP 53) | Plain DNS on this interface. |
| DNS over TLS (TCP/853) | Encrypted DNS for clients that support it, with the certificate selected on **Network > DNS**. |
| DNS over HTTPS (TCP/443) | DNS over HTTPS on the port set on **Network > DNS** (path `/dns-query`). Not available on an interface where the web interface listens on the same port; the dialog then links to the port setting and the administrative access of the interface. |

The **Protocols** column of the list shows the protocols on each interface;
a protocol that is not available there is shown crossed out.

## Create a DNS zone

1. Go to **Network > DNS Servers**.
2. Under **DNS Database**, click **Create New**.
3. Fill in the zone fields.
4. Under **DNS Entries**, click **Create New** for each record and click
   **OK** in the record dialog.
5. Click **OK** to save the zone. The DNS service restarts and answers the
   new names.

**Clone** copies a selected zone with its records, for example for a second
domain with the same layout.

![Editing the zone office.example.net with its records](../assets/screenshots/dns/zone-edit.png)

| Field | Description |
|---|---|
| Type | **Primary**: the records are kept on this firewall. Secondary zones (zone transfers from another server) are not available. |
| View | **Shadow**: answered to the interfaces with the shadow view (internal clients) and to the firewall itself. **Public**: answered only to the interfaces with the public view. |
| DNS Zone | Name of the zone in the list, up to 35 letters, digits, dots, dashes or underscores, for example `Office`. |
| Domain Name | The domain the zone answers for, for example `office.example.net`. |
| Hostname of Primary DNS | Name server of the zone for the SOA and NS records, relative to the domain (`dns`, the default) or fully qualified with a final dot. |
| Contact Email Address | Mailbox of the zone administrator for the SOA record: a name in the domain (`host`, the default) or an e-mail address. |
| TTL (seconds) | Default time clients may cache the records of the zone, 0-2147483647; default 86400. |
| Authoritative | **On**: the firewall owns the domain; names not listed do not exist. **Off** (split DNS): only the listed names are answered locally, every other name of the domain is resolved normally. The local domain is never authoritative. |
| DNS Forwarder | Shown when **Authoritative** is off. Optional servers, one per row, that resolve the unlisted names of this domain instead of the upstream DNS servers, for example the internal DNS server of a partner network. |
| Comments | Free text for your reference. |
| Status | **Enabled** or **Disabled**. A disabled zone is kept but not answered. |

### DNS entries

| Field | Description |
|---|---|
| Type | **Address (A)**, **IPv6 Address (AAAA)**, **Canonical Name (CNAME)**, **Mail Exchange (MX)**, **Name Server (NS)**, **Pointer (PTR)**, **Text (TXT)** or **Service (SRV)**. |
| Hostname | Name relative to the domain, for example `www`. Empty or `@` for the domain itself. Services use `_service._proto`, for example `_sip._tcp`. |
| Fully Qualified Domain Name (FQDN) | The resulting full name, for information. |
| IP Address | For A: the IPv4 address. For PTR: the address whose reverse lookup answers with the host name. |
| IPv6 Address | For AAAA: the IPv6 address. |
| Canonical Name | For CNAME: the name this alias points to, a host of the zone (`www`) or a fully qualified name (`www.example.org.`). |
| Mail Server | For MX: the mail server, relative or fully qualified. |
| Name Server | For NS: the name server of a delegated name. |
| Target | For SRV: the host that offers the service. |
| Preference | For MX and SRV: the order in which the targets are tried; lower values first. Default 10. |
| Weight | For SRV: the share of targets with the same preference. |
| Port | For SRV: the port of the service. |
| Text | For TXT: up to 1024 characters without quotes or backslashes. |
| TTL | **Use Zone TTL** or **Specify** the **Seconds** for this record. |
| Reverse lookup (PTR) | For A and AAAA: the reverse lookup of the address answers with this host name. |
| Status | **Enabled** or **Disabled**. |

### Registered names

The dynamic zone of the local domain (marked with a lightning icon, type
**Dynamic**) lists the names registered automatically: the firewall itself,
the devices with a DNS name and the DHCP clients. The names are read-only
here; they are changed through the
[client address rules](dhcp.md#reserve-addresses) and the DHCP clients'
host names. **View entries** shows them with their source (**Firewall**,
**Device** or **DHCP lease**).

## Examples

The demo configuration resolves through the upstream server 203.0.113.53
(**Specify**, plain DNS) and answers DNS on *port1 (LAN)*, *guest (Guest)*
and *voice (Voice)*, all in **Recursive** mode with the **Shadow** view.

### Internal domain

The zone *Office* is authoritative for `office.example.net`:

| Type | Hostname | Value |
|---|---|---|
| A | intranet | 192.0.2.130, reverse lookup on |
| AAAA | intranet | 2001:db8:0:20::130 |
| A | mail | 192.0.2.131, reverse lookup on |
| CNAME | wiki | intranet |
| MX | @ | mail, preference 10 |
| TXT | @ | `v=spf1 mx -all` |
| A | pbx | 192.0.2.195 |
| SRV | _sip._tcp | pbx, port 5060, preference 10, weight 5 |

Clients on the LAN resolve `wiki.office.example.net` to 192.0.2.130.
`nothere.office.example.net` does not exist, because the zone is
authoritative.

### Split DNS for a published web server

The web server 192.0.2.130 in the DMZ is published through the virtual IP
203.0.113.4, and the public name `www.example.org` points to that address.
Internal clients should reach the server directly at its internal address. The non-authoritative zone *Web-split* for `example.org`
holds a single A record, `www` → 192.0.2.130, with a TTL of 300 seconds.
Internal clients now get the internal address for `www.example.org`; every
other name of `example.org` is still resolved through the upstream server.

### Names of devices

With **Register devices and DHCP leases** on, the reservation *printer-1*
with the DNS name `printer1` resolves as `printer1.example.com` (the system
domain, as the local domain name is empty) to 192.0.2.40. The DHCP clients of
the voice VLAN register in its DHCP domain `voice.example.com`.

## Verification

- **Network > DNS**, **Upstream DNS Status**: each specified server shows its
  round-trip time per protocol, and the line below the table names the
  server and protocol in use. Use **Check now** after a change.
- **Network > DNS Servers**, **DNS Database**: the **# of Entries** column
  counts the records of each zone; the dynamic zone lists the registered
  names.
- **Network > Diagnostics**: the **DNS lookup** tool resolves a name from the
  firewall, for example `intranet.office.example.net`.
- From a client, query the firewall's interface address with a lookup tool;
  an interface without a DNS service refuses the query.

If clients get no answers:

1. Check that their interface has an entry under **DNS Service on
   Interface** with the protocol they use.
2. Check that the DHCP server of the interface hands out the firewall as DNS
   server (**DNS server**: **Same as Interface IP**, see [DHCP](dhcp.md)).
3. Check the **Upstream DNS Status** for unreachable servers.

## Limitations

- **Specify** takes up to two IPv4 and two IPv6 upstream servers.
- Secondary zones (zone transfers) are not available; all zones are kept on
  the firewall.
- A zone's **DNS Forwarder** applies to every client of the firewall, not
  only to one view. A domain forwarded only for a shadow zone is not resolved
  for clients of public interfaces.
- DNS over HTTPS for clients cannot share a port with the web interface on
  the same interface.
- The local domain holds the registered names and cannot be an authoritative
  zone.

## Related guides

- [DHCP](dhcp.md): DNS servers handed out to clients, device names and the
  DHCP domain.
- [Interfaces & Zones](interfaces-zones.md): administrative access and the
  web interface port.
- [Local-In Policy](local-in-policy.md): DNS services are allowed to the
  firewall automatically.
- [Security Profiles](security-profiles/index.md): DNS filter profiles.
- [Objects](objects.md): host name (FQDN) addresses resolved by the
  firewall, and virtual IPs.
