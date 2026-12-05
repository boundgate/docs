---
description: "Managed APs and the WiFi Clients monitor in Boundgate: access point status, per-AP radio overrides, connected clients, disconnect and block."
---

# Managed APs and WiFi Clients

**Menus:** WiFi Controller > Managed APs; Dashboard > WiFi Clients

## Managed APs

**WiFi Controller > Managed APs** lists the adopted access points with their
live state, read from the access points and refreshed every 30 seconds.

![WiFi Controller > Managed APs](../../assets/screenshots/wifi-controller/managed-aps.png)

*Each access point with its status, address, the live channel and number of
clients per radio, its AP profile, model and firmware.*

| Column | Content |
|---|---|
| Status | Online, or offline when the access point cannot be reached over SSH (the reason in the tooltip). |
| Name, Address | Name in the controller and management address. |
| Radios | Per radio: band, current channel and clients. A planning icon marks a channel assigned by the channel planning. |
| Clients | Number of clients; links to WiFi Clients. |
| AP profile | The profile with the radio settings. |
| Model, Firmware | Board name and OpenWrt release, read from the access point. The firmware column marks an available update, a running upgrade and a failed upgrade; see [Updating access point firmware](firmware.md). |

The views **By status**, **By AP profile** and **List** group the list. The
toolbar has **Refresh**, **Optimise channels**, **Channel planning** (see
[AP profiles and channel planning](ap-profiles.md#channel-planning)),
**Firmware** (the release of each access point and the upgrades, see
[Updating access point firmware](firmware.md)) and **Push configuration**,
which sends the configuration to every access point again. **Create New** opens the [Add access point](adopting.md) panel.

### Editing an access point

![Editing a managed access point](../../assets/screenshots/wifi-controller/ap-edit.png)

*The access point editor with the device information and the per-band
overrides.*

| Setting | Description |
|---|---|
| Managed | Off: the firewall stops sending configuration to the access point. |
| Name, Address | Name in the controller and management address of the access point. |
| AP profile | Profile with the radio settings. |
| SSIDs | **All SSIDs** (every enabled SSID) or **Selected SSIDs**. |
| Device | Status, model, firmware, uptime and the live radios. Under **Advanced options**: MAC address, uplink port, adoption date and the pinned SSH host key. |
| Radio (per band) | **AP profile**, or **On** / **Off** for this access point only. |
| Channel (per band) | **AP profile** (the profile's channel set, with channel planning), **Auto** (the access point selects), or **Manual** with one channel the profile's country allows. |
| Transmit power (per band) | **AP profile**, **Auto** (the maximum the country allows) or **Specify** in dBm. |

An override applies to this access point only; channel planning leaves a
radio with a channel override out. The channel a radio uses is decided in
this order:

1. the access point's override (**Manual** channel or **Auto**);
2. the profile's channel, if its set has one channel;
3. the channel planning's choice, if it is in the set;
4. until the first planning run: the access point's own selection among the
   set's channels;
5. no channels in the set: the access point's own selection among all
   channels the country allows.

### Pushing configuration

Saving an SSID, an AP profile or an access point pushes the change at once to
the access points concerned. When an access point cannot be reached, a
banner lists it with **Retry**. An access point that was offline receives the
current configuration with **Push configuration** or the next change.

## WiFi Clients

**Dashboard > WiFi Clients** lists the clients connected to the managed
access points.

![Dashboard > WiFi Clients](../../assets/screenshots/wifi-controller/wifi-clients.png)

*The summary cards count the clients by signal quality, band and technology;
the list below shows each client.*

Clicking an entry in a summary card filters the list. Each client is shown
with:

| Column | Source |
|---|---|
| IP address, Device | The firewall's device detection: the client's current address and device name for its MAC address. |
| MAC address | The access point; the manufacturer in the tooltip. |
| User | The signed-in user of the client's address (user identification, captive portal). |
| Access point, SSID, Band, Channel | The access point the client is connected to. |
| Bandwidth, Signal, Standard, Association time | The access point's client list. |

The views **By access point**, **By SSID** and **By band** group the list.
Hidden columns (column chooser) add the signal quality, data rate and
protected management frames.

### Disconnect and block

Select one or more clients, then:

- **Disconnect** removes the clients from their access point. They may
  connect again at once, for example to a closer access point.
- **Block for 10 minutes** disconnects them and refuses them on that access
  point for ten minutes.

The access point sends the client a deauthentication and, for a block,
refuses its connection attempts for the block time.

### Why the list combines several sources

The access points know the clients only by MAC address, signal and
connection data. The firewall adds what it knows: the IP address and device
name from its device detection, and the user from its identity store. A
client that is connected but has no IP address has not received an address
from the DHCP server of the SSID's interface; see
[Troubleshooting](troubleshooting.md).
