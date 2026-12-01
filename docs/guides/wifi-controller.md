# WiFi Controller

**Menu:** WiFi Controller (SSIDs, AP Profiles, Managed APs), Dashboard > WiFi Clients

The WiFi controller manages access points running OpenWrt from the firewall.
Access points on the firewall's networks are found and adopted, and from then
on every setting comes from the firewall: the wireless networks (SSIDs), the
radio settings of each access point and the channels they use. The access
points are never configured on their own web interface.

Each SSID is bridged to a firewall interface or VLAN. Wireless clients are
therefore ordinary clients of that interface: its firewall policies, zone,
DHCP server, user identification and captive portal apply to them.

## Concepts

### Managed access points

A managed access point is a device running OpenWrt that the firewall has
adopted. The firewall talks to it over SSH with its own key and changes the
access point's configuration through OpenWrt's configuration system.

- **Discovery:** devices on the firewall's internal networks that answer on
  SSH with OpenWrt's SSH server are offered for adoption. An access point
  can also be looked up by its address.
- **Host key:** before the adoption, the firewall shows the fingerprint of
  the access point's SSH host key. From then on it only talks to the access
  point with exactly this key.
- **Adoption:** the firewall logs in once with the access point's root
  password (empty on a new OpenWrt installation), installs its own key, sets
  a random root password, switches password logins off and turns the access
  point's web interface off. The access point is only saved when a second
  login with the key works.
- **Configuration:** only the controller's own wireless and bridge sections
  are written. The management network of the access point is never changed,
  so a configuration push cannot cut the access point off.

The access point keeps its own address on the network it is connected to (a
static address or a DHCP reservation is recommended). The firewall's
controller key is kept on the firewall and is not part of the configuration
backup: an access point whose controller key is no longer available is reset
to its factory settings and adopted again.

### SSIDs

An SSID is a wireless network that the access points broadcast. It defines
the network name, the security, the bands and the firewall interface of the
clients.

| Interface of the SSID | On the access point |
|---|---|
| The interface the access point is connected to | Bridged untagged into the access point's own network |
| A VLAN of that interface | Bridged into a bridge with the tagged VLAN on the access point's uplink port |

The switch ports between the firewall and the access point have to carry the
VLANs of the SSIDs tagged. An SSID whose interface is neither the access
point's network nor one of its VLANs is not sent to that access point.

Security modes: **WPA2**, **WPA2/WPA3** (mixed: older clients use WPA2,
newer ones WPA3), **WPA3** and **Open**. WPA2, WPA2/WPA3 and WPA3 use a
passphrase of 8 to 63 characters. WPA3 requires protected management frames,
and the 6 GHz band requires WPA3.

### AP profiles

An AP profile holds the radio settings shared by a group of access points:
the country, and per band (2.4 GHz, 5 GHz, 6 GHz) the radio state, the
channels, the channel width and the transmit power. Every managed access
point uses one AP profile; the radio state, channel and transmit power can be
overridden for a single access point.

### Regulatory domain

The **Country / Region** of a profile decides which channels and which
transmit power the radios may use. The channel selection only offers the
channels the country allows; DFS channels (which require radar detection) are
marked. When the country of a profile changes, channels the new country does
not allow are marked and the profile cannot be saved until they are removed.

A new profile starts with the country of the firewall's time zone
(System > Settings).

### Channels and channel planning

The channels of a band in a profile are a set:

| Channels selected | Behaviour |
|---|---|
| One | Every access point of the profile uses this channel. |
| Several | Channel planning gives neighbouring access points different channels from the set. |
| None | Each access point selects a channel itself when it starts. |

Channel planning asks every managed access point to scan its surroundings.
Access points that hear each other are treated as neighbours, other networks
as interference. The firewall then assigns each access point the channel from
the set with the least overlap with its neighbours and the other networks,
and pushes only the changes. On 2.4 GHz, channels close to each other count
as overlapping; on 5 GHz and 6 GHz, only the same channel does. Until the
first planning run, the access points choose among the channels of the set
themselves.

Planning runs daily at a set time, every few hours, or on demand with
**Optimise channels**. Scanning takes each radio off its channel for a few
seconds, which clients may notice as a short pause.

## Adopting an access point

1. Install OpenWrt on the access point and connect it to a firewall
   interface, for example LAN. Give it an address on that network that does
   not collide with the firewall, and switch off its own DHCP server.
2. Create an AP profile first (see below): every access point needs one.
3. Go to **WiFi Controller > Managed APs** and click **Create New**. The
   **Add access point** panel lists the OpenWrt devices found on the
   firewall's networks; if the access point is not listed, enter its address
   and click **Look up**.
4. Click **Adopt** next to the access point.
5. Compare the SSH host key fingerprint with the one on the access point's
   console (`dropbearkey -y -f /etc/dropbear/dropbear_ed25519_host_key`).
6. Enter a **Name**, select the **AP profile** and enter the access point's
   current root password (empty for a new installation).
7. Click **Adopt**. The adoption takes up to a minute; afterwards the
   configuration is pushed to the access point.

![WiFi Controller > Managed APs](../assets/screenshots/wifi-controller/managed-aps.png)

The list shows each access point with its status, address, the live channel
and number of clients per radio, its AP profile, model and firmware. A
planning icon next to a channel marks a channel assigned by the channel
planning. The views **By status**, **By AP profile** and **List** group the
list; **Push configuration** sends the configuration to every access point
again.

### Editing an access point

![Editing a managed access point](../assets/screenshots/wifi-controller/ap-edit.png)

| Setting | Description |
|---|---|
| Managed | Off: the firewall stops sending configuration to the access point. |
| Name, Address | Name in the controller and management address of the access point. |
| AP profile | Profile with the radio settings. |
| SSIDs | **All SSIDs** (every enabled SSID) or **Selected SSIDs**. |
| Device | Status, model, firmware, uptime and the live radios, read from the access point. Under **Advanced options**: MAC address, uplink port, adoption date and the pinned SSH host key. |
| Radio (per band) | **AP profile**, or **On** / **Off** for this access point only. |
| Channel (per band) | **AP profile** (the profile's channel set, with channel planning), **Auto** (the access point selects), or **Manual** with one channel the profile's country allows. |
| Transmit power (per band) | **AP profile**, **Auto** (the maximum the country allows) or **Specify** in dBm. |

## Creating an SSID

1. Go to **WiFi Controller > SSIDs** and click **Create New**.
2. Under **SSID**, enter a **Name** for the object and the **SSID** that
   clients see.
3. Under **Network**, select the **Interface** of the clients (the access
   points' network or one of its VLANs) and the **Bands**.
4. Under **Security**, select the **Security mode**, enter the
   **Passphrase** and leave **Protected management frames** on
   **Automatic** (optional for WPA2 and the mixed mode, required for WPA3).
5. Under **Roaming**, switch on **Fast roaming (802.11r)**, **Neighbor
   reports (802.11k)** and **BSS transition (802.11v)** as required.
6. Click **Save**. The SSID is sent to every access point that broadcasts it.

![SSID editor: SSID, network and security settings](../assets/screenshots/wifi-controller/ssid-edit.png)

| Setting | Description |
|---|---|
| Traffic mode | **Bridge**: the access points bridge the SSID to the selected firewall interface. |
| Passphrase | Never shown again after saving; leave the field empty to keep the stored passphrase. |
| Broadcast SSID | Off: the network name is not announced in beacons. |
| Block intra-SSID traffic | Clients of the SSID on the same access point cannot reach each other directly. |
| Client limit | Clients per radio; 0 uses the AP profile's setting. |
| Captive portal | Set on the interface of the SSID: Network > Interfaces > edit the interface > Security mode. |
| Fast roaming (802.11r) | Fast BSS transition between the access points of the SSID. A few older clients fail to connect with it. |

![WiFi Controller > SSIDs](../assets/screenshots/wifi-controller/ssid-list.png)

The SSID list shows the security mode, interface, VLAN, bands and the number
of access points that broadcast each SSID; the view **By interface** groups
the SSIDs by firewall interface.

## Creating an AP profile with a channel set

1. Go to **WiFi Controller > AP Profiles** and click **Create New**.
2. Enter a **Name** and check the **Country / Region**.
3. For each band, switch the **Radio** on or off and select the
   **Channel** set. **Presets** offers common sets, for example the three
   non-overlapping 2.4 GHz channels 1, 6 and 11, or the 5 GHz channels
   without DFS.
4. Select the **Channel width** and the **Transmit power** (**Auto** uses
   the maximum the country allows).
5. Under **Advanced options**, set a **Client limit** per SSID and radio, and
   the **Minimum data rates**: higher settings refuse slow, distant clients
   and shrink the cell, so clients move to a closer access point sooner.
6. Click **Save**. The profile is pushed to its access points.

![AP profile with channel sets for 2.4 GHz and 5 GHz](../assets/screenshots/wifi-controller/profile-edit.png)

A new profile uses 2.4 GHz channels 1, 6 and 11, every 5 GHz channel without
DFS and the preferred scanning channels of 6 GHz. Wider channels are faster
but overlap more; each access point uses the widest mode its hardware
supports up to the profile's width.

### Scheduling the channel planning

On **WiFi Controller > Managed APs**, **Channel planning** sets the schedule:
**Off**, **Daily** at a time, or **Every few hours**. The panel shows the last
run; **Optimise channels** starts a run at once.

![Channel planning schedule](../assets/screenshots/wifi-controller/channel-planning.png)

## Verification: WiFi Clients

**Dashboard > WiFi Clients** lists the clients connected to the managed
access points.

![Dashboard > WiFi Clients](../assets/screenshots/wifi-controller/wifi-clients.png)

The cards at the top count the clients by signal quality, band and
technology; clicking an entry filters the list. Each client is shown with its
IP address and device name (from the firewall's device detection), MAC
address, access point, SSID, the signed-in user of its address, band,
channel, bandwidth and signal. The views **By access point**, **By SSID** and
**By band** group the list.

- **Disconnect** removes the selected clients from the access point; they
  may connect again at once.
- **Block for 10 minutes** disconnects them and refuses them for ten
  minutes.

A client that is connected but has no IP address has not received an address
from the DHCP server of the SSID's interface: check the interface's DHCP
server and, for a VLAN, that the switch carries the VLAN to the access point.

## Behaviour and limits

- Access points run OpenWrt and are managed over SSH; other firmware is not
  supported. The access point's own web interface is switched off at
  adoption.
- SSIDs use personal security with a passphrase (WPA2, WPA3, mixed) or are
  open; the traffic is always bridged to a firewall interface or VLAN on the
  access point.
- Channel planning considers the primary channel; the channel width does not
  enter the overlap calculation. Transmit power is set per profile or access
  point; channel planning does not change it.
- Saving an SSID, an AP profile or an access point pushes the change at once.
  Access points that cannot be reached are listed in a banner with
  **Retry**.
