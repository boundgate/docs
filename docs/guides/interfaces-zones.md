# Interfaces & Zones

**Menu:** Network > Interfaces

The Interfaces page brings together everything that carries traffic on the
firewall: physical ports, VLANs, aggregates, bridges, loopback interfaces,
IPsec tunnel interfaces, zones and SD-WAN zones. Each interface is created,
addressed and given its administrative access, DHCP and DNS settings in one
editor; the interface is ready when it is saved.

## Concepts

### Names, aliases and devices

Every interface has three identities:

| Identity | Example | Use |
|---|---|---|
| Name | `port1`, `guest` | Short name shown everywhere in the GUI. Physical ports are named `port1`, `port2`, ... by hardware address and can be renamed. |
| Alias | `LAN`, `Guest` | Description shown next to the name, for example *port1 (LAN)*. |
| Device | `vtnet0`, `vlan01` | Operating system device. It never changes, even when the interface is renamed. |

### Roles

The **Role** (LAN, WAN, DMZ or Undefined) states what the interface connects
to. It is used to suggest suitable defaults in policies and services, and it
decides whether device detection is on by default: on for LAN, off for DMZ
and Undefined, never on WAN.

### Zones

A zone groups interfaces so that firewall policies, Central SNAT rules and
traffic shaping policies can select the group like a single interface. A
policy from the zone *Internal* covers traffic arriving on every member of
the zone, and adding a new VLAN to the zone extends the existing policies to
it without editing them.

- An interface belongs to one zone at most, and a zone member cannot be an
  SD-WAN member.
- Once an interface is in a zone, policies use the zone instead of the
  interface. Routes and virtual IPs keep using the interface itself.
- **Block intra-zone traffic** (on by default) means traffic between two
  members of the same zone needs a policy like any other traffic. When it is
  off, such traffic passes without a policy; policies between the members
  are still checked first.

SD-WAN zones appear in the list as well. They are created and edited under
[SD-WAN](sd-wan.md).

## The interface list

![Network > Interfaces grouped by type](../assets/screenshots/interfaces-zones/interfaces-list.png)

The **Ports** panel at the top shows each physical port with its name and
alias; the colour of the port shows its link state.

The list below groups the interfaces by type. VLANs are shown under their
parent port, and IPsec tunnel interfaces under the port they use. The
grouping button offers **Group by type**, **Group by role**, **Group by
status**, **Group by zone** and **No grouping**.

![Network > Interfaces grouped by zone](../assets/screenshots/interfaces-zones/interfaces-by-zone.png)

| Column | Content |
|---|---|
| Name | Name, alias and device |
| Type | Physical, VLAN with its ID, Aggregate, Bridge, Loopback, IPsec tunnel, Zone, SD-WAN Zone |
| Members | Members of an aggregate, bridge, zone or SD-WAN zone |
| IP/Netmask, IPv6 Address | Addresses of the interface |
| Admin. Access | Management services open on the interface, per IP version |
| DHCP Server | DHCP status, address range and IPv6 client addressing; **Configure** opens the DHCP section of the editor |
| Status | Link state and speed |
| LLDP neighbours | Neighbours received by LLDP |
| Ref. | Number of references (policies, routes, services); **Show references...** in the row menu lists them |

### Deleting interfaces

An interface that is in use cannot be deleted: the firewall lists the
policies, routes and services that refer to it, and they have to be changed
first. Physical ports, tunnel interfaces and SD-WAN zones cannot be deleted
on this page. Deleting a VLAN, aggregate, bridge or loopback interface
removes its assignment and the device in one step.

## Edit an interface

Click an interface and choose **Edit**. The editor has the sections
Interface, Address, Administrative Access, DHCP Server, DHCPv6 Server and
Router Advertisements, Network, Traffic Shaping and Miscellaneous; the panel
on the right shows the link status, device,
identifier, MAC address, the references and the LLDP neighbours.

![Editing port1 (LAN): interface, address and administrative access](../assets/screenshots/interfaces-zones/interface-edit.png)

### Interface

| Setting | Description |
|---|---|
| Name | Up to 15 letters, digits, dots, dashes or underscores. |
| Alias | Description shown next to the name; letters, digits and underscores. |
| Type | Physical Interface, VLAN, Aggregate, Bridge or Loopback; set when the interface is created. |
| Role | LAN, WAN, DMZ or Undefined. |

### Address

| Setting | Description |
|---|---|
| Addressing mode | IPv4: **None**, **Manual** (static address) or **DHCP** (DHCP client). |
| IP/Netmask | Static IPv4 address with prefix length, for example `192.0.2.1/25`. |
| Secondary IP address | Further IPv4 addresses on the same interface, each with its own administrative access. |
| IPv6 addressing mode | **None**, **Static**, **Routed prefix** (a prefix routed to the firewall plus a fixed host part), **SLAAC**, **DHCPv6** (DHCPv6 client, optionally requesting a prefix for delegation) or **Delegated** (a /64 from the prefix another interface receives; follows prefix changes). |
| IPv6 Address/Prefix | Static IPv6 address with prefix length, for example `2001:db8:0:10::1/64`. |
| Additional IPv6 address | Further IPv6 addresses on the same interface. |

### Administrative Access

Administrative access opens a management service of the firewall on the
interface: the service listens on the interface and is allowed there. It is
set separately for IPv4 and IPv6.

| Service | Description |
|---|---|
| HTTPS | Web interface and API |
| HTTP | Redirects to HTTPS; requires HTTPS |
| SSH | Command line access |
| PING | ICMP echo (IPv4) or ICMPv6 echo request (IPv6) to the firewall |
| SNMP | SNMP agent (System > SNMP) |

A change that would cut off the web session it is made from is refused.
Changes take effect when the interface is saved; sessions of services that
were removed are closed. Further rules for traffic to the firewall are
configured as [Local-In Policy](local-in-policy.md#opening-and-restricting).

### DHCP Server

![DHCP server settings of port1 (LAN)](../assets/screenshots/interfaces-zones/interface-dhcp.png)

| Setting | Description |
|---|---|
| DHCP status | **Enabled** or **Disabled**. |
| Mode | **Server**, or **Relay** to forward requests to another DHCP server. |
| Address range | Range of addresses handed out, for example `192.0.2.100-192.0.2.119`. |
| Default gateway | **Same as Interface IP** or a specified address. |
| DNS server | **Same as System DNS**, **Same as Interface IP** or specified addresses. |
| Lease time (s) | Validity of a lease in seconds. |
| IPv6-only preferred | Sends DHCP option 108 (RFC 8925) to clients that ask for it; see [IPv6-only preferred](#ipv6-only-preferred-dhcp-option-108). |
| IPv6-only wait time (s) | How long such a client stays without IPv4 before it asks again, 300 to 86400 seconds (default 1800). |
| Client Address Rules | Fixed addresses for known clients. **Add from Current Leases** creates a rule from a current lease. The implicit last rule assigns addresses from the range to unknown clients. |

The leases are shown under **Dashboard > DHCP Monitor**. All DHCP settings,
options and reservations are described in [DHCP](dhcp.md).

### DHCPv6 Server and Router Advertisements

| Setting | Description |
|---|---|
| Client addressing | **Off**, **SLAAC**, **SLAAC + DNS** or **DHCPv6**. |
| Mode | **Server** or **Relay**. |
| Also allow SLAAC | With DHCPv6: clients may also form their own address. |
| Range start / Range end | Host part of the DHCPv6 range within the interface prefix. |
| DNS server | **Same as System DNS**, **Same as Interface IP** or specified addresses. |
| Advertised flags | The router advertisement flags that result from the settings. |

The settings apply to the current prefix of the interface, also when it
changes (delegated prefixes).

**Advanced options** in the DHCP sections add the NTP servers and domain
handed to clients, further DHCP options and, for IPv6, the domain search
list and the router advertisement priority, interval, lifetime and MTU.

### Network, Traffic Shaping and Miscellaneous

| Setting | Description |
|---|---|
| Device detection | Detects the devices on the interface (MAC address, addresses, vendor) for the device lists, the address picker and the DHCP monitor. Not available on WAN interfaces. |
| Security mode | **Captive Portal** turns the interface into a captive portal network; see [Captive Portal](captive-portal.md). |
| Receive LLDP / Transmit LLDP | Follow the global LLDP setting, or enable or disable LLDP on this interface. |
| Outbound / Inbound shaping profile | [Traffic shaping](traffic-shaping.md) profiles for the interface (existing interfaces only). |
| Status | Enables or disables the interface. The interface that carries the current management session cannot be disabled. |
| MTU | Advanced option; empty uses the device default (usually 1500). |

## IP versions

**Menu:** System > Settings, section **System Operation Settings**

![IP versions in System > Settings](../assets/screenshots/interfaces-zones/ip-versions.png)

The firewall runs IPv4 and IPv6 side by side. **IP versions** turns one of
them off for the whole firewall; interfaces listed under **Keep for the
firewall itself** keep the turned off version for the firewall's own traffic.
The fields are described in [Settings](system/settings.md#ip-versions).

The turned off version:

- is dropped before any policy, in both directions. On a kept interface,
  traffic to and from the firewall itself passes; traffic of that version is
  never forwarded, also not between two kept interfaces;
- gets no addresses on the interfaces, except on the kept ones. The address
  settings stay and are configured again when the version is turned back on;
- is not served by DHCP, DHCPv6 or router advertisements. The DHCP settings
  of the interfaces stay;
- is not negotiated by IPsec tunnels (client address pools and traffic
  selectors of that version are left out). In WireGuard and OpenVPN tunnels
  its traffic is dropped;
- is hidden on the configuration pages: sections of that version show a note
  instead of their settings, and the policy editor offers only what applies;
- can not be used in new address objects, virtual IPs and IP pools. An IPv4
  pool for NAT64 is still accepted with IPv6 only.

Existing policies and objects of that version are kept unchanged and apply
again when the version is turned back on.

A change is refused when it would end the current web session (turning off
the IP version the session uses, unless the interface it arrives on is kept)
or leave an interface with administrative access without any access. Every
change is applied with a 60 second rollback, see
[Settings](system/settings.md#ip-versions).

### IPv6 only with IPv4 destinations

Clients on IPv6-only networks reach servers that only have IPv4 through NAT64
and DNS64:

1. In [Firewall Policy](firewall-policy.md), create an ACCEPT policy from the
   internal interfaces to the internet uplink with **NAT64** (NAT46 / NAT64 in
   Central SNAT mode, NAT type with policy-based NAT). The settings page shows
   how many NAT64 policies exist.
2. In **System > Settings**, select **IPv6 only**, add the internet uplink to
   **Keep for the firewall itself** (NAT64 leaves through its IPv4 address) and
   switch **DNS64** on. Add the management interface as well while
   administrators still connect over IPv4.
3. The clients use the firewall as DNS server (the default of the DHCPv6 and
   router advertisement settings).

### IPv6-only preferred (DHCP option 108)

**IPv6-only preferred** in the DHCP Server section of an interface is a
middle ground for networks that still have IPv4 clients. The firewall sends
DHCP option 108 to clients that ask for it. Devices that can work with IPv6
alone, translating their remaining IPv4 traffic themselves (464XLAT), then
give up their IPv4 address and use IPv6 with NAT64; all other devices still
get an IPv4 address from the same DHCP server. The network needs IPv6, a
NAT64 policy and DNS64. The option is independent of the IP versions setting
and is available while IPv4 is on.

## Create a VLAN

1. Go to **Network > Interfaces** and choose **Create New > VLAN**.
2. Enter a **Name** (for example `printers`) and an **Alias**.
3. Select the parent **Interface** that carries the tagged traffic and enter
   the **VLAN ID**.
4. Choose the **Role**.
5. Under **Address**, choose the addressing mode and enter the address, for
   example `198.51.100.65/27`.
6. Choose the administrative access and, if the network needs it, enable the
   DHCP server.
7. Click **Save**. The VLAN device is created, assigned and brought up.

![Creating a VLAN](../assets/screenshots/interfaces-zones/vlan-new.png)

![The Create New menu](../assets/screenshots/interfaces-zones/interfaces-create-menu.png)

| Type | Additional settings |
|---|---|
| VLAN | **Interface** (parent port or aggregate; a VLAN as parent stacks VLANs, QinQ) and **VLAN ID** |
| Aggregate | **Members** (unassigned physical ports) and **Protocol**: LACP (needs a matching switch configuration), failover, load balance, round robin or none |
| Bridge | **Members**: interfaces to bridge; members usually carry no addresses of their own |
| Loopback | No link layer settings |

## Create a zone

1. Go to **Network > Interfaces** and choose **Create New > Zone**.
2. Enter a **Name**, for example *Internal*.
3. Leave **Block intra-zone traffic** on unless traffic between the members
   should pass without policies.
4. Add the **Interface members**, for example *port1 (LAN)* and *voice*.
5. Optionally enter **Comments**, then click **OK**.

![Editing the zone Internal](../assets/screenshots/interfaces-zones/zone-edit.png)

An interface that a policy uses on its own cannot join a zone; the editor
names the policies. Change those policies to use the zone (once it exists)
or remove the interface from them, then add the interface to the zone.

## Example: office, voice and guest networks

The demo configuration uses one LAN port with two VLANs and two zones:

| Interface | Type | Address | Zone |
|---|---|---|---|
| port1 (LAN) | Physical | 192.0.2.1/25, 2001:db8:0:10::1/64 | Internal |
| voice | VLAN 20 on port1 | 192.0.2.193/27, 2001:db8:0:40::1/64 | Internal |
| guest | VLAN 30 on port1 | 192.0.2.161/27, 2001:db8:0:30::1/64 | Untrusted |
| port4 (DMZ) | Physical | 192.0.2.129/27, 2001:db8:0:20::1/64 | none |
| port2 (WAN), port3 (WAN2) | Physical | 203.0.113.2/28, 198.51.100.2/28 | SD-WAN zone *SD-WAN* |

Policies are written for *Internal*, *Untrusted*, *port4 (DMZ)* and
*SD-WAN*; see the examples in [Firewall Policy](firewall-policy.md#examples).

## Verification

- The **Status** column and the Ports panel show the link state of each
  interface; the editor's status panel shows link speed and MAC address.
- **Ref.** lists every policy, route and service that uses an interface.
- **Dashboard > DHCP Monitor** lists the DHCP leases per interface.
- **Group by zone** shows which interfaces each zone contains.

## Limitations

- An interface can be a member of one zone only, and zone members cannot be
  SD-WAN members.
- Interface names are limited to 15 characters.
- HTTP administrative access only redirects to HTTPS and requires HTTPS on
  the same interface.

## Related guides

- [DHCP](dhcp.md) and [DNS](dns.md): address assignment and name resolution on an interface
- [Routing](routing.md) and [SD-WAN](sd-wan.md): routes and WAN links
- [Firewall Policy](firewall-policy.md) and [Local-In Policy](local-in-policy.md): traffic through and to the firewall
- [Diagnostics](diagnostics.md): checking connectivity from an interface
