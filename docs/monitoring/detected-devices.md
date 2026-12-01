# Detected Devices

**Menu:** Dashboard > Detected Devices

Detected Devices lists the devices on the internal networks with their
operating system, device type, addresses and recent activity. Detection is
passive: the firewall learns from what the devices send anyway (DHCP
requests, announcements, connections) and sends nothing to them, unless the
optional SNMP probe is turned on.

![Dashboard > Detected Devices](../assets/screenshots/monitoring/detected-devices.png)

## Turn detection on

1. **Network > Interfaces**: edit each internal interface and turn on
   **Device detection** (LAN-role interfaces).
2. **System > Settings > Device Detection**: turn on **Passive OS and device
   detection** and choose the sources and the list window; see
   [Settings](../guides/system/settings.md#device-detection). **Detection
   settings** on this page opens that section.

### What the detection uses

- DHCP and DHCPv6 requests (requested options, vendor class, host name);
- mDNS, NetBIOS, SSDP, LLDP and CDP announcements;
- TCP connection fingerprints (one in eight new connections, when enabled);
- HTTP user agents and TLS client fingerprints from the intrusion prevention
  logs (when enabled);
- contacted domains, controller traffic and the vendor of the MAC address;
- SNMP system information (only with the active SNMP probe).

Each observation suggests an operating system or device type with a weight;
the combined result is shown with a **Confidence** value.

## The device list

| Column | Content |
|---|---|
| Device | Host name, or the MAC address when no name is known |
| OS | Operating system family, for example Windows, Apple OS, Linux, Android, Embedded Linux, Printer firmware or Network OS; *Not identified* when the evidence is not conclusive |
| Device type | For example Computer, Laptop, Phone, Tablet, Printer, IP phone, IP camera, Access point, Switch, Server, IoT device, Media player / TV, Game console or Virtual machine |
| Confidence | How certain the detection is, in percent |
| IP Address | Current addresses |
| Interface | Interface the device was seen on |
| Status | *Online* (in the ARP / neighbour table or holding a lease now) or *Offline* |
| DHCP | *Lease* or *Reserved* with the address |
| Last seen | Last time the device was seen |

The filter field accepts terms such as `os:windows`, `type:printer`,
`status:online`, `interface:LAN`, `ip:192.0.2.0/25` or `last_seen<1h`. The
views group the list by interface, OS or device type. Devices not seen within
the list window of the detection settings (default 24 hours) are left out.

## Device details

Select a device and click **Details**, or double-click it.


| Section | Content |
|---|---|
| Identity | Host names, MAC address and vendor, reservation, DHCP and DHCPv6 leases, DUID, and the DHCP fingerprint seen. |
| Addresses | Current addresses (DHCP lease, reserved, static, SLAAC, temporary) with their state, and previous addresses within the list window. |
| Detection | The recorded observations with source, what they suggest and their weight. |
| Neighbour information | For devices that announce themselves: LLDP or CDP system name, description, chassis ID, port, VLAN, capabilities and management address, and the firewall port they are connected to. |
| Policies & objects | The simulated policy match for the device's internet traffic, the policies it actually used in the last 24 hours with bytes, and the address objects that contain it. |
| Security | Security events of the device in the last 24 hours per engine, and the latest events. |
| DNS | Top queried and top blocked domains of the last 24 hours. |
| Traffic (24 h) | Sent and received bytes, sessions, denied sessions, traffic per hour, top applications, destinations and outgoing interfaces. |

**View logs** opens the device's entries in **Log & Report**; **Look up in
Security Diagnostics** checks a destination with every security engine.

## Actions

| Action | Effect | Needs |
|---|---|---|
| Reserve | Creates a DHCP reservation (IP address assignment rule) for the selected device with its current IPv4 address. | Network Read/Write |
| Address object | Creates a MAC address object that covers all addresses of the device, for use in policies. | Policy & Objects Read/Write |
| Delete | Deletes the identity data of the selected devices and hides them until they are seen again. Online devices reappear within a minute or two. Devices with a DHCP reservation cannot be deleted; delete the reservation first. | Network Read/Write |

## Example

The guest client *visitor-phone* (192.0.2.189 on the Guest network) is listed
with *Embedded Linux*, *IoT device* and 90 % confidence, its DHCP lease, and
its traffic of the last 24 hours. To give it a fixed address, select it and
click **Reserve**.

## Verification

1. Connect a new device to a network with device detection: it appears after
   its first DHCP request or announcement.
2. The details of a known device show observations from several sources and a
   matching OS.

## Limitations

- Detection runs on interfaces with device detection only, usually the
  internal ones.
- Results are estimates; devices that send little traffic stay *Not
  identified*.
- IPv6 temporary addresses change daily; older ones are listed as previous
  addresses.

## Related pages

- [Settings: Device Detection](../guides/system/settings.md#device-detection)
- [Monitors](monitors.md): DHCP Monitor
- [Firewall Policy](../guides/firewall-policy.md)
