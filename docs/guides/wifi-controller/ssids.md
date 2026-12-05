---
description: "Create SSIDs in the Boundgate WiFi Controller: security modes, interface and VLAN, client isolation, protected management frames and roaming."
---

# SSIDs

**Menu:** WiFi Controller > SSIDs

An SSID is a wireless network that the managed access points broadcast. It
defines the network name, the security, the bands and the firewall interface
that the wireless clients belong to.

## How SSIDs reach the clients' interface

Every SSID uses the traffic mode **Bridge**: the access points bridge the
SSID's traffic to the selected firewall interface. Wireless clients get their
address from that interface's DHCP server, and the interface's policies,
zone, user identification and captive portal apply to them.

| Interface of the SSID | On the access point |
|---|---|
| The interface the access point is connected to | Bridged untagged into the access point's management network |
| A VLAN of that interface | Bridged into a bridge with the tagged VLAN on the access point's uplink port |
| Any other interface | Not sent to this access point |

The firewall finds the access point's interface from its address: the
interface whose network contains it. For a VLAN interface, the VLAN's parent
must be that interface's device, and the switch ports between the firewall
and the access point must carry the VLAN tagged.

![WiFi Controller > SSIDs](../../assets/screenshots/wifi-controller/ssid-list.png)

*The SSID list shows the security mode, interface, VLAN, bands and the number
of access points that broadcast each SSID; the view **By interface** groups
the SSIDs by firewall interface.*

## Configuration example: staff and guest networks

The example uses the topology of the [overview](index.md): LAN
192.0.2.0/24 with the access points, and the VLAN interface GUEST (VLAN 30 on
LAN, 198.51.100.1/24) with its own DHCP server.

**SSID Office** (staff, on LAN):

1. Go to **WiFi Controller > SSIDs** and click **Create New**.
2. Under **SSID**, enter the **Name** `Office` and the **SSID** `Office`.
3. Under **Network**, select the **Interface** `LAN` and the **Bands**
   2.4 GHz and 5 GHz.
4. Under **Security**, select **WPA2/WPA3**, enter the **Passphrase** and
   leave **Protected management frames** on **Automatic**.
5. Under **Roaming**, switch on **Neighbor reports (802.11k)** and
   **BSS transition (802.11v)**; switch on **Fast roaming (802.11r)** if the
   clients support it.
6. Click **Save**.

**SSID Guest** (on VLAN 30):

1. Create a second SSID `Guest` with the **Interface** `GUEST`.
2. Select **WPA2** or **WPA2/WPA3** with a guest passphrase, or **Open** with
   a captive portal on the GUEST interface.
3. Switch on **Block intra-SSID traffic**, so guests cannot reach each other
   on the same access point.
4. Click **Save**.

A firewall policy from GUEST to WAN allows the guests' internet access; no
policy from GUEST to LAN keeps them out of the internal network.

![SSID editor: SSID, network and security settings](../../assets/screenshots/wifi-controller/ssid-edit.png)

*The SSID editor with the sections SSID, Network and Security.*

## Settings

| Setting | Description |
|---|---|
| Status | Off: the SSID is removed from all access points. |
| Name, SSID | Name of the object in the controller, and the network name that clients see. |
| Traffic mode | **Bridge**: bridged to the selected firewall interface on the access points. |
| Interface | Firewall interface of the wireless clients: the access points' network or one of its VLANs. |
| Bands | 2.4 GHz, 5 GHz and 6 GHz: the radios that broadcast the SSID. |
| Security mode | **WPA2**, **WPA2/WPA3**, **WPA3** or **Open**; see below. |
| Passphrase | 8 to 63 characters. It is never shown again after saving; leave the field empty to keep the stored passphrase. |
| Protected management frames | **Automatic**, **Disabled**, **Optional** or **Required**; see below. |
| Broadcast SSID | Off: the network name is not announced in beacons; clients must know it. |
| Block intra-SSID traffic | Clients of the SSID on the same access point cannot reach each other directly. |
| Client limit | Clients per radio; 0 uses the AP profile's client limit. |
| Captive portal | Set on the SSID's interface: Network > Interfaces > edit the interface > Security mode. See [Captive Portal](../captive-portal.md). |
| Fast roaming (802.11r) | Fast BSS transition between the access points of the SSID. A few older clients fail to connect with it. |
| Neighbor reports (802.11k) | Clients can ask the access point for a list of nearby access points. |
| BSS transition (802.11v) | The access point can suggest a better access point to a client. |

## Security modes

| Mode | On the access point | Clients |
|---|---|---|
| WPA2 | WPA2-PSK with AES (CCMP) | All current clients |
| WPA2/WPA3 | WPA3-SAE and WPA2-PSK on the same SSID | Newer clients use WPA3, older ones WPA2 |
| WPA3 | WPA3-SAE only | Clients with WPA3 support |
| Open | No encryption | All clients; combine with a captive portal on the interface |

The 6 GHz band requires WPA3: an SSID with another security mode cannot be
saved with the 6 GHz band.

### Protected management frames

Protected management frames (802.11w) protect disconnect and other
management frames against forgery.

| Setting | Effect |
|---|---|
| Automatic | Optional for WPA2 and WPA2/WPA3, required for WPA3, off for Open. |
| Disabled | Not used. Not allowed with WPA3. |
| Optional | Used by clients that support it. |
| Required | Clients without support cannot connect. |

## Why it works

- **One wireless interface per SSID and radio:** for each SSID and each radio
  of a matching band, the access point gets one wireless interface in its
  wireless configuration, attached to the management network (untagged) or
  to the VLAN bridge. The wireless clients' frames leave the access point on
  the uplink port, untagged or with the VLAN tag, and reach the firewall
  interface like the frames of a wired client.
- **Roaming:** with fast roaming, all access points of the SSID share a
  mobility domain derived from the SSID object, so a client that moves between them
  reuses its keys instead of authenticating again. Fast transition runs over
  the air. For WPA2, each access point derives the roaming keys locally from
  the passphrase, so no key exchange between the access points is needed.
- **Push on save:** saving sends the SSID to every access point that
  broadcasts it: all managed access points, or those that selected it under
  [Managed APs](managed-aps-clients.md).
