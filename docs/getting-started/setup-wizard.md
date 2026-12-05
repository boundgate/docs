---
description: "The Boundgate setup wizard: runs once on the first sign-in after installation and sets the host name, time zone, administrator password, WAN and LAN addressing, the LAN DHCP server, DNS and time servers."
---

# Setup wizard

The setup wizard runs once, on the first sign-in to the web interface after
the installation. It collects the settings a new firewall needs to reach the
internet and serve the internal network, shows them for review and applies
them in one step. It has no menu entry: once it is finished or skipped, it
does not open again, and every setting is changed on its own page instead.

## How it works

The wizard opens instead of the dashboard while the installation's first
boot marker is set. Finishing or skipping the wizard clears the marker.

Each step shows the current values of the configuration, so a step that
needs no change can be left as it is. **Finish** sends all steps together;
the firewall writes only the settings whose values differ from the current
configuration and leaves everything else untouched. The host settings, the
password and DNS are applied immediately. The WAN, LAN and DHCP settings
are applied a few seconds later, so that the answer reaches the browser
before an address it is connected to changes.

## Steps

### System

| Field | Description |
|---|---|
| Host name | Name of the firewall: letters, digits and hyphens, for example `fw-office`. |
| Domain | Optional, for example `example.com`. Empty uses `internal`. |
| Time zone | Time zone for the clock, logs and schedules. |

### Administrator

Sets the password of the administrator account `root`, used to sign in to
the web interface and over SSH. While `root` still has the factory password
`boundgate`, the step asks for a new one. Enter it in **New password** and
**Confirm password**; the factory password is not accepted. Leaving both
empty keeps the current password.

### WAN

How the firewall connects to the internet provider, for IPv4 and IPv6:

| Field | Options |
|---|---|
| IPv4 addressing mode | **DHCP** (default), **Manual** with **IP/Netmask** and **Default gateway** (the provider's router, used for the default route), or **PPPoE** with **User name** and **Password**. |
| IPv6 addressing mode | **None**, **DHCPv6**, **SLAAC** or **Manual** with **IPv6 address/prefix** and **Default gateway**. |
| Request prefix for LAN | With DHCPv6: the prefix length to request from the provider (prefix delegation): **/64**, **/60**, **/56**, **/48**, or **Do not request a prefix**. |

### LAN

The address of the firewall in the internal network and the addresses it
hands out there:

| Field | Description |
|---|---|
| IP/Netmask | The LAN address. Devices use it as gateway and DNS server. Changing it suggests a matching DHCP range. |
| DHCP server | On: devices receive an address from **First address** to **Last address**, with the firewall as default gateway and DNS server. |
| IPv6 addressing mode | **None**, **Delegated from WAN** (a network from the prefix WAN requests; offered when WAN uses DHCPv6 with a requested prefix) or **Manual**. |
| IPv6 for clients | **Off**, **SLAAC** (devices choose their own address), **SLAAC + DNS** or **DHCPv6** (addresses from a first and last address). Needs an IPv6 addressing mode on LAN. |

When you are connected through the LAN address and change it, the step warns
that the firewall moves to the new address: after **Finish**, reconnect the
device to the new network (renew its DHCP lease) and sign in there.

### DNS & Time

| Field | Description |
|---|---|
| DNS servers | **Root servers**: the firewall resolves names itself. **ISP / WAN**: queries go to the DNS servers learned on the WAN connection and the system DNS servers. **Specify**: queries go to the **Servers** entered, one per row. |
| DNS Protocols | With **Specify**: **DNS (UDP/53)**, **TLS (TCP/853)** (DNS over TLS) and **HTTPS (TCP/443)** (DNS over HTTPS, needs the package dnscrypt-proxy2). |
| NTP servers | **Default (pool.ntp.org)** or **Specify** with the time servers, one per row. |

### Review

Lists every setting that changes with its new value; nothing else is
touched. When nothing differs, the page says so and **Finish** goes to the
dashboard. After **Finish** the settings are active and the dashboard opens.

## Skipping

- **Skip this step** keeps the current values of the step and moves on.
- **Skip setup** ends the wizard without changing anything and opens the
  dashboard. The wizard does not open again.

A new installation works without the wizard: WAN requests its address by
DHCP, LAN has its fixed address with a DHCP server, and the firewall can be
managed from the LAN. Change the factory password `boundgate` in any case.

## Changing the settings later

Every value of the wizard has its own page:

| Setting | Page |
|---|---|
| Host name, domain, time zone, NTP servers | System > Settings, see [Settings](../guides/system/settings.md) |
| Password of `root` | System > Administrators, see [Administrators & Admin Profiles](../guides/system/administrators.md) |
| WAN and LAN addressing | Network > Interfaces, see [Interfaces & Zones](../guides/interfaces-zones.md#address) |
| LAN DHCP server and IPv6 for clients | The interface's DHCP sections, see [DHCP](../guides/dhcp.md) |
| DNS servers and protocols | Network > DNS, see [DNS](../guides/dns.md#dns-servers) |

## Related

- [Install overview](install/index.md)
- [Firewall Policy](../guides/firewall-policy.md)
- [Local-In Policy](../guides/local-in-policy.md)
