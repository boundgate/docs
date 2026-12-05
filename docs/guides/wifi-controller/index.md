---
description: "Boundgate WiFi Controller: manage OpenWrt access points from the firewall with central SSIDs, AP profiles, channel planning and a WiFi Clients monitor."
---

# WiFi Controller overview

**Menus:** WiFi Controller > SSIDs, AP Profiles, Managed APs; Dashboard > WiFi Clients

The WiFi controller manages access points running OpenWrt entirely from the
firewall. Access points on the firewall's networks are discovered and
adopted; from then on every wireless setting comes from the firewall: the
wireless networks (SSIDs), the radio settings of each access point, the
regulatory country and the channels. The access points are not configured on
their own web interface, which is switched off at adoption.

Each SSID is bridged to a firewall interface or VLAN. Wireless clients are
therefore ordinary clients of that interface: its firewall policies, zone,
DHCP server, user identification and captive portal apply to them, exactly as
for wired clients.

| Page | Content |
|---|---|
| WiFi Controller overview (this page) | What the controller does, how it manages the access points, requirements, topology and adoption flow |
| [Preparing access points](preparing-access-points.md) | Choosing hardware, installing OpenWrt, required packages and first-boot settings |
| [Adopting access points](adopting.md) | Discovery, host key verification and what adoption changes on the access point |
| [SSIDs](ssids.md) | Security modes, interface and VLAN, client isolation, protected management frames, roaming |
| [AP profiles and channel planning](ap-profiles.md) | Country, channel sets, presets, DFS, width, transmit power, automatic channel planning |
| [Managed APs and WiFi Clients](managed-aps-clients.md) | Per-AP overrides, status, the WiFi Clients monitor, disconnect and block |
| [Updating access point firmware](firmware.md) | Daily release check, upgrade per access point or rolling upgrade of all, maintenance window |
| [Troubleshooting](troubleshooting.md) | Discovery, adoption, SSIDs and channels; limitations |

## What the controller does

- **Adoption:** OpenWrt devices on the firewall's internal networks are
  found automatically or looked up by address. After the administrator has
  confirmed the SSH host key, the firewall takes over the access point.
- **SSIDs:** wireless networks are defined once and sent to every access
  point that broadcasts them, with WPA2, WPA2/WPA3, WPA3 or open security and
  optional fast roaming (802.11r), neighbour reports (802.11k) and BSS
  transition (802.11v).
- **AP profiles:** the radio settings of a group of access points: country,
  and per band (2.4, 5 and 6 GHz) the radio state, the channel set, the
  channel width and the transmit power.
- **Channel planning:** neighbouring access points get different channels
  from the profile's channel set, on a schedule or on demand.
- **Managed APs:** live status, channel and client count per radio, and
  per-AP overrides of the radio state, channel and transmit power.
- **Firmware:** a daily check of the OpenWrt release of every access point;
  upgrades with OpenWrt's attended sysupgrade, one access point at a time,
  on request or in a maintenance window.
- **WiFi Clients:** a dashboard monitor of every connected client with its IP
  address, device name, user, access point, band and signal; clients can be
  disconnected or blocked for ten minutes.
- **Firewall integration:** the SSID's interface decides the policies, the
  zone, the DHCP server and the captive portal of the wireless clients.

## How it works

The firewall manages each access point over SSH with a controller key of its
own and uses only OpenWrt's standard management tools on the access point:

- **uci**, OpenWrt's configuration system, for the wireless and bridge
  settings;
- **ubus** with the **iwinfo** and **hostapd** objects for the board data,
  the radio state, scans and the client lists;
- **wifi reload** to apply a new wireless configuration.

Every operation is a short SSH session: the firewall sends a shell script on
the session's input, the access point runs it and returns the result.
Passphrases never appear on a command line on the firewall.

![Topology: firewall, switch and two access points; the SSIDs Office and Guest bridged to LAN and VLAN 30](../../assets/diagrams/wifi-controller/topology.svg)

In the example, the access points have their management address on LAN. The
SSID *Office* is bridged untagged into the access points' LAN network, the
SSID *Guest* into VLAN 30, which the switch carries tagged to the access
points. On the firewall, VLAN 30 is the interface GUEST with its own DHCP
server, policies and, if required, a captive portal.

### What the firewall pushes and what the access point keeps

| Pushed by the firewall | Kept by the access point |
|---|---|
| One wireless interface per SSID and radio (`osp_` sections in the wireless configuration) | The management network `lan`: its address, gateway and DNS |
| For each SSID on a VLAN: a bridge with the tagged VLAN on the uplink port | Its hostname, time settings and installed packages |
| Per radio: band, country, channel or channel list, channel mode (width), transmit power, minimum data rates, on or off | The SSH server and the controller key installed at adoption |
| Wireless interfaces not created by the controller are switched off | |

A push only writes the controller's own sections and removes them again when
they are no longer needed. Because the management network is never changed,
a configuration push cannot cut the access point off from the firewall.

Saving an SSID, an AP profile or an access point pushes the change at once.
Status and clients are read from the access points when the Managed APs or
WiFi Clients page is shown; the Managed APs list refreshes every 30 seconds.

### Adoption flow

```mermaid
sequenceDiagram
    participant A as Administrator
    participant F as Firewall
    participant P as Access point (OpenWrt)
    F->>P: Discovery: SSH banner on TCP 22 (OpenWrt's dropbear)
    A->>F: Adopt: select the access point
    F->>P: Fetch the SSH host key
    F->>A: Show the host key fingerprint
    A->>F: Confirm fingerprint, name, AP profile, current root password
    F->>P: Log in once with the password (pinned host key)
    Note over F,P: Install controller key, set random root password,<br/>switch password logins and the web interface off
    F->>P: Second login with the controller key
    P->>F: Board, release, radios, uplink port
    Note over F: Access point saved
    F->>P: Push SSIDs and radio settings, wifi reload
```

## Requirements

- Access points running a supported OpenWrt release (24.10 or later) with
  the packages listed in [Preparing access points](preparing-access-points.md).
- Each access point is connected to a firewall network that the firewall
  reaches directly (not through a router), and has a fixed address there: a
  static address or a DHCP reservation.
- The access point's SSH server (TCP port 22) is reachable from the firewall.
- For SSIDs on VLANs: the firewall has a VLAN interface on the parent
  interface of the access points' network, and the switch ports between the
  firewall and the access points carry the VLAN tagged.
- An AP profile exists before the first adoption: every access point uses
  one.
