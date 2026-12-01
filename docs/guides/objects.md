# Objects

**Menu:** Policy & Objects > Addresses, Internet Service Database, Services,
IP Pools, Virtual IPs (**DNAT & Virtual IPs** in Central SNAT mode)

Policies refer to named objects instead of raw addresses and ports. An object
is defined once and used by any number of
[firewall policies](firewall-policy.md), [Local-In policies](local-in-policy.md)
and [Central SNAT rules](central-snat.md); changing the object changes every
policy that uses it. This guide describes each object type, its settings and
where it is used.

## Concepts

| Object | Menu | Used as |
|---|---|---|
| [Address](#addresses) and [address group](#address-groups) | Policy & Objects > Addresses | Source and destination of policies and Central SNAT rules |
| [Internet service](#internet-service-database) | Policy & Objects > Internet Service Database | Destination (or source) of firewall policies, with its own ports |
| [Service](#services) and [service group](#service-groups) | Policy & Objects > Services | Protocols and ports of policies |
| [Schedule](#schedules) | Firewall: Schedules | Times at which a policy applies |
| [IP pool](#ip-pools) | Policy & Objects > IP Pools | Translated source addresses (source NAT) |
| [Virtual IP](#virtual-ips) | Policy & Objects > Virtual IPs | Published servers (destination NAT) |
| [Threat feed](#threat-feeds) | Policy & Objects > Threat Feeds | Source or destination of policies |

### Creating objects from a policy

The pickers of the policy editors offer a **Create** entry for the object
type being selected. The new object is created in its own editor and selected
in the policy when it is saved, so a policy can be written without leaving
the editor.

### References

Each object list has a **Ref.** column with the number of policies, rules and
groups that use the object. Click the number to see the references and open
them. An object that is still referenced cannot be deleted; remove it from
the policies and groups first.

### Names

Address objects have a display name of up to 79 letters, digits, spaces and
`- _ .` characters, and an internal name that is generated when the address is
created and never changes. Policies refer to the internal name, so renaming
an address is always safe. The internal name appears in logs and is shown in
the address editor under **Advanced options**.

## Addresses

**Policy & Objects > Addresses** has the tabs **Address** and **Address
Group**. The list can be grouped **By Type** or shown **By Name**.

![Address list grouped by type](../assets/screenshots/objects/address-list.png)

| Column | Content |
|---|---|
| Name | Display name with colour dot; tags *predefined* or *managed* |
| Type | Address type, see below |
| Interface | Interface the address is bound to, or empty |
| Details | The addresses, ranges, names or countries |
| IP version | IPv4, IPv6 or both |
| Comments | Description |
| Ref. | Number of references |

### Address types

| Type | Content |
|---|---|
| Subnet | Addresses or networks, IPv4 and IPv6, one per line: `192.0.2.0/25`, `192.0.2.0 255.255.255.128` (stored as `192.0.2.0/25`) or `2001:db8:0:10::/64`. A single address is a host. |
| IP Range | First and last address, for example `192.0.2.50-192.0.2.59`, one range per line. |
| FQDN | Host names, for example `update.example.com`, one per line. The names are resolved periodically and the object follows their addresses. |
| Geography | Countries and regions. Type to filter by name or ISO code; pick a continent heading to add all of its countries. Requires the GeoIP database (System > Firmware & Updates). |
| MAC Address | Full or partial MAC addresses (`00:11:22:33:44:55` or `00:11:22`), one per line. The object matches the addresses the devices use. |
| Dynamic IPv6 Host | The host part (interface identifier) of an IPv6 address, one per row, combined with the delegated prefix of the selected interface. The object follows prefix changes. |
| ASN | Autonomous system numbers, one per line. The object holds the networks the systems announce. |
| Feed (URL) | Lists downloaded from http or https URLs, one address or network per line. |

The following types are maintained by the firewall and cannot be edited on
this page:

| Type | Content |
|---|---|
| Interface Subnet | The network of an interface |
| DHCP Reservation | Created by a DHCP reservation of an interface; it matches every IPv4 and IPv6 address of the device's MAC address, including temporary IPv6 addresses. Edit or delete it with the reservation. |
| System Table | Tables the firewall fills itself, such as locked-out hosts |
| Predefined | *Private_IPv4_Ranges* (the RFC 1918 ranges) and *Public_IPv4_Ranges* (every IPv4 address except bogons, following the bogon list updates). Predefined addresses are available in every address selection; *Private_IPv4_Ranges* can be cloned for an editable copy. |

Addresses tagged *managed* are kept up to date by another page, for example
the threat feeds or the host names entered directly as policy destination.

### Create an address

1. Go to **Policy & Objects > Addresses**, tab **Address**.
2. Click **Create New**.
3. Enter a name, select the type and enter the content.
4. Click **Save**.

![Editing the address Web Server](../assets/screenshots/objects/address-edit.png)

| Field | Description |
|---|---|
| Name | Display name, up to 79 characters. |
| Color | Optional colour, shown as a dot next to the name in lists and pickers. |
| Interface | Optional. When set, the address is offered only for policies whose matching side includes this interface: the incoming interface for sources, the outgoing interface for destinations. |
| Type | One of the address types above. |
| Feed format | Feed (URL) only: **URL (IPs)** (a list loaded once), **URL table** (a list refreshed periodically) or **URL table (JSON)**. |
| IP/Netmask, IP Range, FQDN, Country/Region, MAC Address, Interface ID, AS Number, URL | The content, depending on the type. |
| Prefix interface | Dynamic IPv6 Host only: the interface whose delegated prefix is used. |
| IP version | Geography and ASN only: **IPv4**, **IPv6** or **Both**. |
| JSON path | URL table (JSON) only: the expression that selects the addresses, for example `.[].prefix`. |
| Refresh (days) | URL table formats: how often the list is downloaded again. |
| Comments | Optional description. |
| Status | **Enabled** or **Disabled**. |
| Statistics | Advanced: **Count matches** keeps counters for the addresses of the object. |
| Internal name | Advanced, read only: the name policies refer to. |

An object can hold IPv4 and IPv6 addresses together. A policy limited to one
IP version uses only the addresses of that version, and the pickers hide
objects without an address of the policy's IP version.

### Address groups

An address group combines addresses and other groups.

1. Go to **Policy & Objects > Addresses**, tab **Address Group**.
2. Click **Create New**.
3. Enter a name and select the members.
4. Click **Save**.

| Field | Description |
|---|---|
| Name | Display name, up to 79 characters. |
| Color | Optional colour dot. |
| Members | Addresses and groups of any IP version. A policy limited to IPv4 or IPv6 ignores the members of the other version. A group cannot contain itself. |
| Comments | Optional description. |
| Status | **Enabled** or **Disabled**. |

The demo configuration has the groups *Internal Networks* (Office LAN and
the voice network) and *DMZ Servers* (Web Server and Mail Server).

## Internet Service Database

An internet service is the set of addresses, protocols and ports of a
well-known online service, for example *Microsoft-Office365.Teams* or
*GitHub-Git*. The firewall downloads the address lists that the providers
publish and keeps them current, so a policy for a cloud service does not
need address objects that age. The catalogue, its updates and its use by
the security profiles are described in
[Internet Service Database](security-profiles/internet-service-database.md).

The page has four tabs:

| Tab | Content |
|---|---|
| Internet Service | The predefined services, grouped **By Vendor** or listed **By Name** |
| Internet Service Group | Groups of internet services of one direction |
| Custom Internet Service | Services defined on this firewall |
| Sources | The download sources with their state, cadence, last change and terms |

![Internet Service Database](../assets/screenshots/objects/isdb-list.png)

| Column | Content |
|---|---|
| Name | Service name; select it for the details panel with its entries and status |
| Direction | **Destination** (the service is the server side), **Source** (the service connects to you, for example webhooks or crawlers) or **Both** |
| Protocols / Ports | The protocols and ports the service uses |
| Total IP Ranges | Number of address ranges currently loaded |
| Source | **Vendor** (published by the provider and downloaded by this firewall), **Curated** (from the provider's documentation) or **Custom** |
| Last Update | When the data last changed |
| Ref. | Number of policies and groups that use the service |

### Using internet services in policies

The source and destination pickers of a firewall policy have an **Internet
Service** tab. Addresses and internet services are not combined on one side
of a policy.

- **As destination**, the internet service brings its own protocols and
  ports. The **Service** field of the policy shows *Defined by internet
  service* and is not used. An internet service only allows the ports listed
  for it, never any port.
- **As source**, a source-direction service identifies the peer; the
  **Service** field of the policy decides protocol and ports.

A service whose data has not been downloaded yet, or whose source is
disabled, holds no addresses: a policy using it matches nothing until the
data is available. The editor shows the status of each selected service.

### IP Address Lookup

**IP Address Lookup** shows which internet services an IPv4 or IPv6 address
belongs to, with the autonomous system that announces it and the matching
prefix. Use it to check why a connection did or did not match a policy.

### Updates

**Automatic updates** checks the sources every hour, each at its own cadence.
**Update Now** downloads all sources at once; rate-limited sources keep their
minimum interval. On the **Sources** tab a source can be disabled; its
services are then empty. The data comes from the providers' public lists;
none of it is part of the software.

### Create a custom internet service

A custom internet service combines addresses with the protocols and ports
they use, for example the servers of a partner.

1. Go to **Policy & Objects > Internet Service Database**, tab **Custom
   Internet Service**.
2. Click **Create New**.
3. Enter a name and select the direction.
4. Add one entry per protocol and port combination.
5. Click **Save**.

![Custom internet services](../assets/screenshots/objects/isdb-custom.png)

| Field | Description |
|---|---|
| Name | Up to 63 characters; must differ from the predefined services. |
| Direction | **Destination**, **Source** or **Both**. |
| Comments | Optional description. |
| Entries | One row per combination of **Protocol** (TCP, UDP, TCP/UDP, ICMP, or *Policy service* for source services), destination **Ports** (numbers or ranges such as `80,443,8000-8080`; required for TCP and UDP) and **Addresses** (addresses or networks, up to 1024 per entry). |

Example: *Partner-SFTP* with direction **Destination** and the entries TCP
22 and TCP 443 to 203.0.113.96/28. A policy from *Internal* to the SD-WAN
zone with *Partner-SFTP* as destination allows exactly these ports to these
servers.

### Create an internet service group

1. Go to the tab **Internet Service Group** and click **Create New**.
2. Enter a name, select the direction and add the members.
3. Click **Save**.

| Field | Description |
|---|---|
| Name | Up to 63 characters. |
| Direction | **Destination**, **Source** or **Both**. Members must have a matching direction. |
| Members | Predefined and custom internet services. |
| Comments | Optional description. |

Example: *Collaboration* with *Microsoft-Office365.Teams*, *Zoom-Meeting* and
*Webex-Media*, used as destination of a policy that gives video conferencing
traffic its own [traffic shaping](traffic-shaping.md) or
[SD-WAN](sd-wan.md) handling.

## Services

A service names a protocol and its ports. **Policy & Objects > Services** has
the tabs **Service** and **Service Group**; services are grouped **By
Category** or listed **By Name**.

![Service list grouped by category](../assets/screenshots/objects/service-list.png)

### Predefined services

| Kind | Services |
|---|---|
| General | *ALL* (any protocol), *ALL_TCP*, *ALL_UDP*, *ALL_ICMP* |
| Built-in management services | *ADMIN-HTTPS*, *ADMIN-HTTP*, *ADMIN-SSH*, *ADMIN-SNMP*: their port follows the management port configured in **System > Settings**, so policies using them keep matching after a port change |
| Common services | For example *HTTP*, *HTTPS*, *QUIC*, *DNS*, *NTP*, *SSH*, *RDP*, *SMTP*, *IMAPS*, *LDAPS*, *IKE*, *WIREGUARD*, sorted into categories such as Web Access, Email and Remote Access |

The name, protocol and ports of a predefined service cannot be changed and it
cannot be deleted; its category and comments can be edited. The built-in
management services cannot be edited at all: **Clone as static service**
creates an editable copy with the current port.

### Create a service

1. Go to **Policy & Objects > Services**.
2. Click **Create New**.
3. Enter a name, select the protocol and enter the ports.
4. Click **Save**.

![Editing the service Web-Admin](../assets/screenshots/objects/service-edit.png)

| Field | Description |
|---|---|
| Name | Unique, up to 32 letters, digits, spaces and `_ . -` characters. |
| Category | Optional category that groups the service in the list, for example *Web Access*. |
| Protocol | **TCP**, **UDP**, **TCP/UDP**, **ICMP**, **ICMPv6** or **IP**. |
| Destination Port | TCP and UDP: one port or range per row, for example `443` or `8000-8080`. Empty matches any port. |
| Source Port | Advanced, TCP and UDP: source ports or ranges, one per row. Usually left empty. |
| ICMP type | ICMP and ICMPv6: one type, such as Echo Request, or *any*. |
| IP protocol number | IP only: the protocol number, for example 47 for GRE or 50 for ESP. Empty matches any protocol. |
| Comments | Optional description. |

The demo service *Web-Admin* is TCP port 8443 in the category Web Access, the
administration interface of the web server.

### Service groups

1. Click **Create New** on the **Service Group** tab.
2. Enter a name and select the member services.
3. Click **Save**.

| Field | Description |
|---|---|
| Name | Unique; a service group cannot have the name of a service. |
| Members | Services contained in the group. |
| Comments | Optional description. |

The predefined group *Web Access* holds HTTP, HTTPS and QUIC. The demo group
*Mail* holds SMTP, SMTPS, SUBMISSION and IMAPS.

## Schedules

A schedule limits a policy to certain times, for example working hours.
Outside its times the policy does not match, and the next policy in the list
decides. A policy without a schedule shows *always*.

Schedules are defined on the **Firewall: Schedules** page with a name and one
or more time ranges (days of the week or dates, start and end time). They are
selected in the **Schedule** field of firewall and Local-In policies.

## IP pools

An IP pool is a set of public addresses used to translate the source of
outgoing traffic, instead of the address of the outgoing interface. In
policy-based NAT mode a firewall policy selects pools under **IP pool
configuration**; in Central SNAT mode a Central SNAT rule selects a pool as
translation (see [NAT](central-snat.md)).

The page has the tabs **IP Pool** (IPv4) and **IPv6 IP Pool**.

![IP pool list](../assets/screenshots/objects/ip-pools.png)

| Type | Behaviour |
|---|---|
| Overload | Many sources share the pool addresses; ports are translated. Default. |
| One-to-One | One external address per source, without port translation. The pool is exhausted when every address is in use. |
| Fixed Port Range | Every internal address gets a fixed external address and a fixed block of ports (IPv4). |
| One-to-One (1:1) | IPv6: every internal address gets its own external address, mapped by position (prefix translation). |

### Create an IP pool

1. Go to **Policy & Objects > IP Pools** and select the tab for the IP
   version.
2. Click **Create New**.
3. Enter a name, select the type and enter the external range.
4. Click **Save**.

![Editing the IP pool Outbound-Pool](../assets/screenshots/objects/ip-pool-edit.png)

| Field | Description |
|---|---|
| Name | Up to 63 characters. |
| Comments | Optional description. |
| Type | See the table above. *Port Block Allocation* is listed but cannot be selected. |
| External IP Range: first / last | The addresses the sources are translated to. Addresses that are not addresses of the firewall must be routed to it by the provider, or answered with ARP Reply. |
| Internal IP Range: first / last | Fixed Port Range only: the internal addresses mapped to the external range (at most 256). |
| Port range: first / last | Fixed Port Range only: the ports divided into the blocks. |
| Internal address/range, External address/range | IPv6 One-to-One (1:1) only: an address, a range or a network on each side, of equal size, mapped by position. The translation is stateful: only sessions started from the inside are translated; inbound sessions need a virtual IP and a policy. |
| Associated interface | Optional. The pool translates only towards this outgoing interface, for example one pool per SD-WAN member with the addresses of that member. Empty: every outgoing interface. |
| NAT64 | IPv4 pools, Overload and One-to-One: the pool is the source of NAT64 policies (IPv6 clients translated to these IPv4 addresses). |
| NAT46 | IPv6 pools: the pool is the source of NAT46 policies. A /96 range embeds the IPv4 address of the client. |
| ARP Reply | IPv4: answers ARP requests for pool addresses that are not addresses of the firewall, on connected networks. On by default. |

For a Fixed Port Range pool, the editor of a saved pool shows the port
mapping of each internal address.

Example: *Outbound-Pool*, type Overload, 203.0.113.8 to 203.0.113.11,
associated interface WAN. Office traffic leaving through WAN is translated
to these four addresses instead of the interface address.

## Virtual IPs

A virtual IP publishes an internal server under an external address: traffic
to the external address (and port) is forwarded to the mapped address.

The menu entry and the way virtual IPs apply depend on the NAT mode
([NAT](central-snat.md)):

| NAT mode | Menu entry | How a virtual IP applies |
|---|---|---|
| Policy-based NAT (default) | **Virtual IPs** | Only when a firewall policy uses it as destination. The policy matches traffic to the external address and forwards it to the mapped address. |
| Central SNAT | **DNAT & Virtual IPs** | Every enabled virtual IP applies on its own. Firewall policies match the mapped (internal) address. |

The page has the tabs **Virtual IP** (IPv4) and **IPv6 Virtual IP**.

![Virtual IP list](../assets/screenshots/objects/vip-list.png)

### Create a virtual IP

1. Go to **Policy & Objects > Virtual IPs** (**DNAT & Virtual IPs**) and
   select the tab for the IP version.
2. Click **Create New**.
3. Enter a name, the external address and the mapped address.
4. For a port forward, switch **Port Forwarding** on and enter the ports.
5. Click **Save**.

![Editing the virtual IP Web-Server-VIP](../assets/screenshots/objects/vip-edit.png)

| Field | Description |
|---|---|
| Name | Up to 63 characters. |
| Comments | Optional description. |
| Status | Central SNAT mode only: a disabled virtual IP is not applied. |
| Interface | Interface the traffic arrives on, or *any*. |
| External IP address/range | The address clients connect to, for example an address of the WAN interface; a range (first-last) or a network. A network maps to a network of the same length, keeping the host bits. |
| Map to IPv4 address/range (Map to IPv6 address/range) | The real address of the server. A range must have the size of the external range, a network the length of the external network. |
| Map to IPv6 / IPv4 address/range (other version) | Optional: the server address of the other IP version, used only by firewall policies with NAT46 or NAT64 that name this virtual IP as destination. |
| ARP Reply | Advanced, IPv4: answers ARP requests for the external address when it is not an address of the firewall. On by default. |
| Source addresses | Advanced, under Optional filters: only these sources are translated; empty for all. |
| Port Forwarding | Off: all traffic to the external address is forwarded. On: only the selected protocol and port. |
| Protocol | **TCP**, **UDP** or **SCTP**. |
| External service port | The port clients connect to, for example `8080`. |
| Map to port | The port of the server; empty for the same port as the external port. |

The demo configuration has *Web-Server-VIP* (203.0.113.4 on WAN to the web
server 192.0.2.130) and *Mail-Server-VIP* (203.0.113.5 to the mail server
192.0.2.131). The [Firewall Policy](firewall-policy.md#publishing-a-web-server-in-the-dmz)
guide shows the policy that publishes the web server in both NAT modes.

## Threat feeds

Threat feeds are lists of addresses known for attacks, spam or scanning,
kept up to date by the firewall. Feeds are enabled under **Policy & Objects >
Threat Feeds** (see [Threat Feeds](security-profiles/threat-feeds.md)). An
enabled feed is offered on the **Threat feeds** tab of the source and
destination pickers of firewall and Local-In policies, typically as source of
a DENY policy. Feeds are maintained by their page and are not edited under
Addresses.

## Verification

- The **Ref.** column of each list shows where an object is used; an object
  with no reference has no effect.
- The address list shows the loaded content of FQDN, feed and ASN objects in
  the details; the editor's info panel lists the loaded entries and the last
  update.
- **IP Address Lookup** on the Internet Service Database page shows which
  internet services an address belongs to.
- The **Sources** tab shows the state of every internet service download.
- **Policy Test** on the Firewall Policy page shows which policy a
  connection with a given source, destination and port would match.

## Limitations

- FQDN objects follow DNS: a host name that has just started using a new
  address is matched once the firewall has resolved it again.
- Geography objects require the GeoIP database; addresses without a country
  match no country.
- Internet services and feeds hold no addresses until their data has been
  downloaded.
- IP pools of the type Port Block Allocation are not available.
- In Central SNAT mode, policies cannot use virtual IPs or IP pools directly,
  except virtual IPs with an address of the other IP version for NAT46 and
  NAT64 policies.

## Related guides

- [Firewall Policy](firewall-policy.md): using objects in policies
- [Local-In Policy](local-in-policy.md): objects in policies for traffic to the firewall
- [NAT](central-snat.md): NAT modes, Central SNAT rules
- [Interfaces & Zones](interfaces-zones.md): interface networks and DHCP reservations
- [Geo Blocking](security-profiles/geo-blocking.md): country profiles
- [Load Balancing](load-balancing.md): virtual servers, which publish several real servers on one address
- [DNS](dns.md#split-dns-for-a-published-web-server): internal names for a published server
- [Traffic Shaping](traffic-shaping.md): internet services in shaping policies
