# DHCP

**Menu:** Network > Interfaces (edit an interface: **DHCP Server** and
**DHCPv6 Server and Router Advertisements** sections); Dashboard > DHCP Monitor

The firewall hands out addresses and network settings to the clients of its
internal networks. DHCP is not a separate configuration tree: each interface
carries its own DHCP server, IPv6 router advertisements and address
reservations, in the same editor as its addresses and administrative access.
The **DHCP Monitor** lists the leases of all interfaces and the usage of each
address pool.

## Concepts

### One DHCP server per interface

Every interface with the role **LAN** or **Undefined** and a manual IPv4
address can run a DHCPv4 server. The server answers only on that interface
and hands out addresses from its own range. VLAN interfaces have their own
server, so a voice VLAN and a guest VLAN can have different ranges, lease
times and options.

Interfaces with the role **WAN** or **DMZ** do not offer a DHCP server or
router advertisements. When the role of an interface changes to WAN or DMZ,
saving turns them off on that interface; the settings and the address
client address rules are kept and come back when the role is set to LAN or
Undefined again.

### What a client receives

| Item | DHCPv4 | IPv6 |
|---|---|---|
| Address | From the **Address range**, or the reserved address | By SLAAC from the advertised prefix, and/or from the DHCPv6 range |
| Netmask / prefix | The netmask of the interface | The prefix of the interface |
| Default gateway | The interface address, or a specified gateway | The firewall, through router advertisements |
| DNS servers | The interface address, the system DNS servers or a list | RDNSS in router advertisements and DHCPv6 option 23 |
| Domain | The DHCP domain | DNSSL in router advertisements and DHCPv6 option 24 |
| NTP servers | Optional (option 42) | – |
| Further options | **Additional DHCP Options** | **Additional DHCPv6 Options** |

When the DNS server is **Same as Interface IP**, the clients use the DNS
service of the firewall on that interface. The interface then needs a DNS
service on **Network > DNS Servers**; see [DNS](dns.md#dns-service-on-interface).

### IPv6 client addressing

The **Client addressing** setting decides how IPv6 clients get their
addresses. It sets the flags of the router advertisements the firewall sends:

| Client addressing | M flag | O flag | A flag | Result |
|---|---|---|---|---|
| Off | – | – | – | No router advertisements from this interface |
| SLAAC | 0 | 0 | 1 | Clients form their own address from the prefix; DNS servers and the search domain are announced in the advertisement |
| SLAAC + DNS | 0 | 1 | 1 | As SLAAC, and clients also ask the stateless DHCPv6 server for DNS servers and the search domain |
| DHCPv6 | 1 | 1 | 1 or 0 | Clients take an address from the DHCPv6 range; with **Also allow SLAAC** they may additionally form their own address |

The advertised prefix is always the current prefix of the interface. When
the interface gets its prefix by delegation from an upstream router, the
advertisements and the DHCPv6 range follow the prefix when it changes: the
range is entered as *host parts*: a double colon followed by the host bits,
which the firewall combines with the current prefix. With the prefix
2001:db8:0:10::/64, the host parts 1000 and 2000 give the range
2001:db8:0:10::1000 to 2001:db8:0:10::2000, and the same entries follow a new
prefix automatically.

### Reservations and devices

A **client address rule** ties a client, identified by its MAC
address (IPv4) or by its DUID or MAC address (IPv6), to a fixed address, or
blocks it. Each rule is stored as a *device*. A device with a reserved IPv4
address:

- always receives the same address;
- can get a DNS name, which resolves to its reserved addresses in the local
  domain (see [DNS](dns.md));
- gets an address object named `dev_<name>` (for example `dev_printer_1`)
  that covers every IPv4 and IPv6 address seen for its MAC address, including
  SLAAC and temporary addresses, for use in
  [firewall policies](firewall-policy.md).

The implicit last rule of every interface, **Unknown MAC Addresses**, assigns
addresses from the range to every client without a rule.

Reserved addresses may lie inside or outside the address range. A reserved
address outside the range is never handed out to another client, which makes
the range easier to plan.

### DHCP relay

Instead of serving addresses itself, the firewall can relay the requests of
an interface to one or more DHCP servers elsewhere in the network, for
example a central DHCP server in a data centre. In relay mode the DHCP server
of the firewall does not answer on that interface. DHCPv4 and DHCPv6 relay
are set separately.

## Configure a DHCPv4 server

1. Go to **Network > Interfaces** and edit the interface, for example
   *port1 (LAN)*.
2. Check that **Role** is **LAN** or **Undefined** and that the IPv4
   **Addressing mode** is **Manual** with an address. Without a manual IPv4
   address the section shows *A DHCPv4 server needs a manual IPv4 address on
   this interface*.
3. In the **DHCP Server** section, set **DHCP status** to **Enabled** and
   **Mode** to **Server**.
4. Enter the **Address range** and check the other settings in the table
   below.
5. Click **Show advanced options** in the section for the NTP server, the
   domain and additional options.
6. Click **Save**. The interface and its DHCP settings are saved and applied
   at once.

![DHCP Server section of the LAN interface with the client address rules](../assets/screenshots/dhcp/dhcp-server.png)

| Field | Description |
|---|---|
| DHCP status | **Enabled** runs a DHCP server (or relay) on this interface. **Disabled** turns it off; the settings are kept. |
| Mode | **Server**: the firewall hands out addresses. **Relay**: requests are forwarded to other DHCP servers (see [Configure a DHCP relay](#configure-a-dhcp-relay)). |
| Address range | First and last address handed out, written as `first-last`, for example `192.0.2.100-192.0.2.119`. Both must be inside the interface network and must not be the interface address. |
| Netmask | The netmask of the interface address, shown for information. |
| Default gateway | **Same as Interface IP** hands out the interface address as default router. **Specify** hands out the **Gateway** address entered below it, for example another router on the same network. |
| DNS server | **Same as System DNS**: the DNS servers of **System > Settings** (shown in the help). **Same as Interface IP**: the DNS service of this firewall on this interface (the default). **Specify**: the **DNS servers** list, one address per row. When no system DNS servers are configured, **Same as System DNS** also hands out the interface address. |
| Lease time (s) | How long a lease is valid, 120 seconds to one year; default 86400 (one day). It is also the valid lifetime of the advertised IPv6 prefix. |
| IPv6-only preferred | Sends DHCP option 108 (RFC 8925) to clients that ask for it. Devices that can work with IPv6 alone (through NAT64 / 464XLAT) give up their IPv4 address and use IPv6; other devices still get an IPv4 address. Use it only on networks with IPv6, NAT64 and DNS64. Off by default. |
| IPv6-only wait time (s) | Shown when **IPv6-only preferred** is on. How long a client stays IPv6-only before it asks for IPv4 again, 300-86400 seconds; default 1800. |
| NTP server | Advanced. **None** sends no time server. **Local** sends the interface address: the time service of the firewall. **Specify** sends the **NTP servers** list, one address per row. |
| Domain | Advanced. Domain name handed out by DHCPv4 and announced as IPv6 search domain. The DHCP clients of this interface register their names in this domain; empty means the local domain of [DNS](dns.md#configure-the-dns-settings). |
| Additional DHCP Options | Advanced. Further DHCP options, see [Add DHCP options](#add-dhcp-options). |
| Client Address Rules | Reservations and blocked clients of this interface, see [Reserve addresses](#reserve-addresses). |

## Reserve addresses

The **Client Address Rules** list is part of the DHCP Server section
of an interface that already exists. It shows the reservations and blocked
clients of the interface and, as its last line, the implicit rule for
unknown MAC addresses.

To add a reservation for a client that already has a lease:

1. In the rules list, click **Add from Current Leases**.
2. Select one or more clients without a rule and click **Reserve IP(s)**.
   Each client keeps the address it currently has.
3. Click **Save** on the interface.

To add a rule by hand:

1. In the rules list, click **Create New**.
2. Fill in the fields below and click **OK**.
3. Click **Save** on the interface. Changes to the rules are staged in the
   page and written together with the interface; **Cancel** discards them.

![Editing the reservation of a printer](../assets/screenshots/dhcp/assignment-rule.png)

| Field | Description |
|---|---|
| Type | **MAC Address**: the client is identified by its hardware address. |
| Description | Free text for your reference, up to 255 characters. |
| MAC address | Hardware address of the client, for example `00:00:5e:00:53:10`. A MAC address can only have one rule. |
| Action type | **Reserve IP** always gives this client the address in **IP**. **Block** never answers this client: it gets no address from this interface. |
| IP | The reserved address. It must be inside the interface network and must not be the interface, network or broadcast address. An address can only be reserved once. |
| Device name | Name of the device entry that keeps the reservation, up to 27 letters, digits, `_` and `-`, starting with a letter. Empty: a name is generated. The name cannot be changed later. |

The reservation also sets the DNS name and the address object of the device.
A device with the DNS name `printer1` resolves as `printer1.<domain>`, where
the domain is the DHCP domain of the interface or the local domain.

### IPv6 address assignment rules

When the IPv6 **Client addressing** is **DHCPv6** and the DHCPv6 server
runs on the firewall, the **DHCPv6 Server and Router Advertisements** section
has a second list, **IPv6 Address Assignment Rules**, with the same actions.

| Field | Description |
|---|---|
| Type | **DUID**: the DHCPv6 client identifier; works for every DHCPv6 client, also behind a relay. **MAC Address**: only for clients on this link whose MAC address the server can learn (directly connected, or behind a relay that sends it). Use the DUID where possible. |
| Description | Free text for your reference. |
| DUID | The client DUID as colon-separated hexadecimal bytes, for example `00:01:00:01:2a:...`. Shown when **Type** is DUID. |
| MAC address | Hardware address of the client. Shown when **Type** is MAC Address. |
| Action type | **Reserve IP** or **Block**, as for IPv4. |
| IP | A host part (a double colon followed by the host bits), combined with the current prefix of the interface and following prefix changes, or a full address inside the prefix. |
| Device name | As for IPv4. A client can have only one rule: to reserve an IPv6 address for a client that already has a rule by its MAC address, edit that rule and match it by DUID. |

**Add from Current Leases** offers the DHCPv6 clients of the interface that
have no rule yet.

### Device list

**Menu:** Network > Devices

All reservations and blocked clients of all interfaces are kept in one device
list, which also holds devices that only need a DNS name. It opens from
**Network > Devices**, and from **Devices** under **Related pages** of a DNS
zone on **Network > DNS Servers**. Devices seen on the network can be added
from the **Dashboard > DHCP Monitor** page (see
[Monitor leases](#monitor-leases)). Each device is edited in a dialog;
changes are applied when the dialog is saved.

| Field | Description |
|---|---|
| Name | Unique name, up to 27 letters, digits, `_` and `-`, starting with a letter. The address object of the device is named after it (`dev_` followed by the name, with `-` written as `_`). |
| Interface | The network the device lives on, or **Any**. Needed when the IPv6 reservation is a host part. |
| MAC address | Hardware address, used for the DHCP reservations and to find all addresses of the device. |
| IPv4 reservation | Fixed IPv4 address handed out by DHCP. Empty: the device gets a dynamic address. |
| IPv6 reservation | A full IPv6 address, or a host part combined with the current prefix of the interface. Handed out by DHCPv6 (client addressing **DHCPv6**) and used for the AAAA record. |
| DUID | Advanced. DHCPv6 client identifier, needed when the IPv6 reservation does not work by MAC address, for example behind a relay. |
| DNS name | Host name in the local domain (a single label of letters, digits and hyphens). It resolves to the reserved addresses (A and AAAA). Empty: no DNS records. |
| Address object | Shown in the list: the address object for policies. Only devices with a MAC address and a reserved IPv4 address get one. |
| Description | Free text for your reference. |

The device list has no **Action type** field: a device created there reserves
its addresses. Blocking a client is set in the client address rules of the
interface.

## Add DHCP options

Options that are not covered by a dedicated field are added in **Additional
DHCP Options** (IPv4) and **Additional DHCPv6 Options** (IPv6), under
**Show advanced options** of the respective section.

1. In the options list, click **Create New**.
2. Select the **Code**. Well-known options are listed by name with their
   fixed value format; **Other (option code)** accepts any code.
3. Enter the value(s) and click **OK**.
4. Click **Save** on the interface.

![Additional DHCP options of the voice VLAN](../assets/screenshots/dhcp/dhcp-options.png)

| Field | Description |
|---|---|
| Code | The option. Well-known DHCPv4 options: 4 Time server, 43 Vendor specific information, 44 NetBIOS name server (WINS), 46 NetBIOS node type, 60 Vendor class identifier, 66 TFTP server name, 67 Boot file name, 119 Domain search list, 150 TFTP server address, 252 WPAD URL. Well-known DHCPv6 options: 22 SIP server addresses, 31 SNTP servers, 56 NTP server. |
| Option code | The number of an option chosen with **Other (option code)**: 1-254 for DHCPv4, 1-150 for DHCPv6. |
| Type | Value format of a custom option: **Hexadecimal** (bytes such as `01:02:0a` or `01020a`), **String** (printable text without quotes or backslashes, up to 255 characters), **IP** (one or more addresses) or **FQDN** (one or more domain names). Well-known options have a fixed format; option 46 takes the node type (B, P, M or H node). |
| Value | One value per row. Hexadecimal and string options take a single value. |
| Always send | Send the option even when the client does not ask for it. Phones and boot clients often need this for options 43, 66, 67 and 150, which have it on by default. |
| Description | Free text for your reference. |

Options that the DHCP server sets from its own fields or that belong to the
protocol cannot be added: for DHCPv4 these include 1 (subnet mask),
3 (default gateway), 6 (DNS server), 12 (host name), 15 (domain),
42 (NTP server), 51 (lease time) and 82 (relay agent information); for
DHCPv6 these include 23 (DNS servers) and 24 (domain search list). Each code
can be listed once per interface.

### Captive portal URI (option 114)

When an interface runs a [captive portal](captive-portal.md) with HTTPS, the
firewall announces the captive portal API to the clients of that interface
automatically: DHCP option 114 for IPv4 and DHCPv6 option 103 for IPv6.
Clients that support the API (RFC 8908 / RFC 8910) then show the sign-in
page without waiting for a blocked web request. The option is not entered in
**Additional DHCP Options**.

## Configure IPv6 router advertisements and DHCPv6

The **DHCPv6 Server and Router Advertisements** section is shown when the
interface role is LAN or Undefined and the interface has an IPv6 addressing
mode other than **None**.

1. Edit the interface in **Network > Interfaces**.
2. In **DHCPv6 Server and Router Advertisements**, select the **Client
   addressing**.
3. For **DHCPv6**, enter the **Range start** and **Range end**.
4. Click **Show advanced options** for the search domain and the
   advertisement timers.
5. Click **Save**.

![IPv6 router advertisements and DHCPv6 of the LAN interface](../assets/screenshots/dhcp/ipv6-ra.png)

| Field | Description |
|---|---|
| Client addressing | **Off**, **SLAAC**, **SLAAC + DNS** or **DHCPv6**, see [IPv6 client addressing](#ipv6-client-addressing). |
| Mode | For SLAAC + DNS and DHCPv6: **Server** answers DHCPv6 on the firewall; **Relay** forwards DHCPv6 to other servers (see [Configure a DHCP relay](#configure-a-dhcp-relay)). |
| Also allow SLAAC | For DHCPv6: **Clients may also pick their own address (A flag)** or **Addresses only from the DHCPv6 range**. |
| Range start / Range end | For DHCPv6: host parts of the first and last address, combined with the current prefix (see [IPv6 client addressing](#ipv6-client-addressing)). |
| DNS server | **Same as System DNS** (the IPv6 DNS servers of **System > Settings**), **Same as Interface IP** (this firewall) or **Specify** (the **DNS servers** list). Announced as RDNSS and DHCPv6 option 23. |
| Advertised flags | The M, O and A flags that result from the settings above, for information. |
| Lease time (s) | In the DHCP Server section; also the valid lifetime of the advertised prefix. |
| Domain search list | Advanced. **Same as DHCPv4 domain** or **Specify** a list of **Domains**, one per row. Announced as DNSSL and DHCPv6 option 24. |
| Router preference | Advanced. **Low**, **Medium** (default) or **High**: which router clients prefer when several routers advertise on the same network. |
| RA interval (s) | Advanced. Maximum time between unsolicited advertisements, 4-1800 seconds; empty uses 600. |
| Router lifetime (s) | Advanced. How long clients use the firewall as default router, 0-9000 seconds; 0 announces the prefix without being a default router. Empty uses 1800. |
| Advertised MTU | Advanced. MTU announced to clients, 1280-65535; empty announces the interface MTU. |
| Additional DHCPv6 Options | Advanced. Further DHCPv6 options, see [Add DHCP options](#add-dhcp-options). |
| IPv6 Address Assignment Rules | For DHCPv6 served by the firewall, see [IPv6 address assignment rules](#ipv6-address-assignment-rules). |

## Configure a DHCP relay

1. Edit the interface in **Network > Interfaces**.
2. For IPv4: set **DHCP status** to **Enabled** and **Mode** to **Relay**.
   For IPv6: set **Client addressing** to **SLAAC + DNS** or **DHCPv6** and
   **Mode** to **Relay**.
3. Enter the **DHCP server IP** addresses, one per row.
4. Under **Show advanced options**, decide on **Relay agent information**.
5. Click **Save**.

| Field | Description |
|---|---|
| DHCP server IP | The DHCP (or DHCPv6) servers the requests of this interface are relayed to. The firewall's own server does not answer on this interface. |
| Relay agent information | Advanced. **Enabled** (default) adds DHCP option 82 (IPv4) or the DHCPv6 interface ID, so the server can tell the client networks apart. |

In IPv6 relay mode the firewall still sends the router advertisements for the
interface, with the flags for DHCPv6. The firewall policies must allow the
relayed traffic from the firewall to the DHCP servers if those are behind
another interface; replies return as part of the same exchange.

## Monitor leases

**Dashboard > DHCP Monitor** lists the DHCPv4 and DHCPv6 leases of all
interfaces, refreshed every 30 seconds. Above the list, one ring per
interface shows the usage of its address pool: leased and reserved addresses
against the pool size, or the mode when the interface has no pool (SLAAC,
SLAAC + DNS, relay or off). Clicking a ring shows only the leases of that
interface.

![DHCP Monitor with the leases of the LAN and Guest interfaces](../assets/screenshots/dhcp/dhcp-monitor.png)

| Column | Description |
|---|---|
| Device | Host name the client sent, and the device name of its reservation. |
| IP | Leased address. |
| Interface | Interface the lease belongs to. |
| Status | **Leased**, **Reserved** or **Expired**. |
| MAC | Hardware address of the client. |
| DUID | DHCPv6 client identifier (hidden by default; shown with the column chooser). |
| Reserved | The reservation of the client, linked to the interface editor. |
| Expires | End of the lease. |

The filter bar accepts field filters such as `interface:LAN`,
`status:leased`, `ip:192.0.2.0/25`, `mac:00:00:5e:*` or `expires<1h`, and
the list can be grouped by interface or IP version.

| Action | Description |
|---|---|
| Reserve | Creates a client address rule for the selected lease, which keeps its current address. Select one lease that is not reserved yet. |
| Revoke | Releases the selected leases. The DHCP server restarts for a moment; the client gets a refusal at its next renewal and asks for a new lease at once. A reserved client gets its reserved address again. |
| DHCP settings (gear) | **Authoritative DHCP server**: the firewall is the only DHCP server on its networks, so requests for unknown or released leases are refused at once and clients get a valid lease immediately, for example after a revoke or when they move between networks. Turn it off when another DHCP server serves the same network segment. |

The **DHCP and Devices** widget on **Dashboard > Status** shows the number of
leases and devices and links to the monitor.

## Examples

The demo configuration used for the screenshots has three DHCP servers.

### Office LAN with reservations

*port1 (LAN)*, 192.0.2.1/25, hands out 192.0.2.100-192.0.2.119 with the
default lease time of one day and the firewall as DNS server. IPv6 uses
**DHCPv6** with the range 2001:db8:0:10::1000 to 2001:db8:0:10::2000 (host
parts 1000 and 2000), and clients may also use SLAAC.

Two client address rules reserve addresses:

| Device name | MAC address | IP | IPv6 | DNS name |
|---|---|---|---|---|
| printer-1 | 00:00:5e:00:53:10 | 192.0.2.40 | 2001:db8:0:10::40 (host part 40) | printer1 |
| sales-laptop | 02:00:00:00:02:00 | 192.0.2.100 | – | sales-laptop |

The printer's address lies outside the range, so no other client can get it.
Policies can use the address object `dev_printer_1` to match all addresses
of the printer, IPv4 and IPv6. A third rule, *old-tablet*, blocks the
MAC address 00:00:5e:00:53:66: that device gets no address on the LAN.

### Voice VLAN for IP phones

*voice (Voice)*, VLAN 20 with 192.0.2.193/27, hands out
192.0.2.200-192.0.2.220 with a lease time of 28800 seconds (eight hours).
Under the advanced options:

- **NTP server** is **Local**, so the phones take their time from the
  firewall.
- **Domain** is `voice.example.com`; the phones register their names there.
- Two additional options, both with **Always send**: 66 (TFTP server name)
  `tftp.example.com` and 150 (TFTP server address) `192.0.2.135`, which the
  phones use to load their configuration.

IPv6 uses **SLAAC** on 2001:db8:0:40::/64.

### Guest network

*guest (Guest)*, VLAN 30, hands out 192.0.2.175-192.0.2.189 with a two-hour
lease and no IPv6 service. Short leases free the addresses of visitors
quickly.

## Verification

- **Dashboard > DHCP Monitor**: new clients appear with the status
  **Leased**; reserved clients show **Reserved** and their device name. The
  pool rings show how full each range is.
- **Network > DNS Servers**: with **Register devices and DHCP leases** on,
  the DHCP clients and devices appear as dynamic entries of the local domain
  in the **DNS Database** (see [DNS](dns.md#verification)).

If a client gets no address:

1. Check that the interface role is LAN or Undefined and **DHCP status** is
   **Enabled**.
2. Check that the client's MAC address has no **Block** rule.
3. Check the pool ring in the DHCP Monitor: a full range hands out no new
   leases until old ones expire or are revoked.
4. On a network with another DHCP server, turn off **Authoritative DHCP
   server**.

## Limitations

- A DHCPv4 server needs a manual IPv4 address on the interface. Interfaces
  that get their own address by DHCP or have no IPv4 address cannot serve
  DHCPv4.
- Each interface has one address range for DHCPv4 and one for DHCPv6.
- WAN and DMZ interfaces never run a DHCP server or send router
  advertisements.
- DHCPv6 reservations by MAC address only work for clients whose MAC address
  is visible to the server; DUID reservations work in every case.
- The address object of a device is created only for reservations with an
  IPv4 address.

## Related guides

- [Interfaces & Zones](interfaces-zones.md): interface roles, addresses and
  VLANs.
- [DNS](dns.md): the DNS service the DHCP clients use and the names of
  devices and leases.
- [Captive Portal](captive-portal.md): announced to clients with DHCP
  option 114.
- [Firewall Policy](firewall-policy.md): using device address objects.
- [Local-In Policy](local-in-policy.md): DHCP is allowed to the firewall
  automatically on interfaces that run a DHCP server.
