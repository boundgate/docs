---
description: "AP profiles in the Boundgate WiFi Controller: country and regulatory domain, channel sets, DFS, channel width, transmit power and automatic channel planning."
---

# AP profiles and channel planning

**Menus:** WiFi Controller > AP Profiles; WiFi Controller > Managed APs > Channel planning

An AP profile holds the radio settings shared by a group of access points:
the country and, per band (2.4 GHz, 5 GHz, 6 GHz), the radio state, the
channel set, the channel width and the transmit power. Every managed access
point uses one AP profile. The radio state, channel and transmit power can be
overridden for a single access point under
[Managed APs](managed-aps-clients.md).

## Country and regulatory domain

The **Country / Region** of a profile decides which channels and which
transmit power the radios may use. The firewall carries the regulatory
database that OpenWrt uses (wireless-regdb) as a table of the 20 MHz channels
each country allows per band, with the channels that require radar detection
(DFS) and those for indoor use only.

- The channel selection only offers the channels the country allows. DFS
  channels are marked; the tooltip shows indoor-only channels.
- When the country of a profile changes, selected channels the new country
  does not allow are marked and struck through. The profile cannot be saved
  until they are removed.
- A new profile starts with the country of the firewall's time zone
  (System > Settings).
- The country is set on every radio of the access point, so the access
  point's driver applies the country's channel and power limits.

**DFS channels** are 5 GHz channels shared with radar systems. Before using
one, the access point listens for radar for about a minute, and it leaves the
channel when it detects radar. Profiles without DFS channels avoid these
pauses; profiles with them have more channels to spread the access points
over.

## Channel sets

The channels of a band in a profile are a set:

| Channels selected | Behaviour |
|---|---|
| One | Every access point of the profile uses this channel. |
| Several | Channel planning gives neighbouring access points different channels from the set. Until the first planning run, each access point selects among the channels of the set itself. |
| None | Each access point selects a channel itself when it starts, from all channels the country allows. |

**Presets** fills the set with a common plan:

| Preset | Channels |
|---|---|
| Three channels (1, 6, 11) | The three 2.4 GHz channels that do not overlap |
| Four channels (1, 5, 9, 13) | Four 2.4 GHz channels with little overlap, where the country allows channel 13 |
| Without DFS | Every 5 GHz channel of the country that needs no radar detection |
| Preferred scanning channels | The 6 GHz channels that clients scan first |
| All, Clear | Every allowed channel, or none |

A new profile uses 2.4 GHz channels 1, 6 and 11, every 5 GHz channel without
DFS and the preferred scanning channels of 6 GHz.

## Configuration example

1. Go to **WiFi Controller > AP Profiles** and click **Create New**.
2. Enter the **Name** `Office`, and check the **Country / Region**.
3. **2.4 GHz:** switch the **Radio** on, select **Presets > Three channels
   (1, 6, 11)**, **Channel width** 20 MHz, **Transmit power** Auto.
4. **5 GHz:** switch the **Radio** on, select **Presets > Without DFS**,
   **Channel width** 80 MHz, **Transmit power** Auto.
5. **6 GHz:** switch the **Radio** off if the access points have no 6 GHz
   radio or no WPA3 SSID is used.
6. Under **Advanced options**, set the **Client limit** and the **Minimum
   data rates** if required (see the table below).
7. Click **Save**. The profile is pushed to its access points.

![AP profile with channel sets for 2.4 GHz and 5 GHz](../../assets/screenshots/wifi-controller/profile-edit.png)

*The AP profile editor: country, and per band the radio switch, channel set
with presets, channel width and transmit power.*

## Settings

| Setting | Description |
|---|---|
| Name, Comments | Name of the profile and a free text. |
| Country / Region | Two-letter country code of the site; decides the allowed channels and transmit power. |
| Radio (per band) | On or off for the access points of this profile. |
| Channels (per band) | The channel set; see above. |
| Channel width | 2.4 GHz: 20 or 40 MHz. 5 GHz and 6 GHz: 20, 40, 80 or 160 MHz. Wider channels are faster but overlap more. |
| Transmit power | **Auto**: the maximum the country allows. **Specify**: 1 to 30 dBm, limited by the country. |
| Client limit | Clients per SSID on this radio; 0 means no limit. An SSID's own client limit takes precedence. |
| Minimum data rates | **Default**, **Normal** (no 802.11b rates), **High** or **Very high**. Higher settings refuse slow, distant clients and shrink the cell, so clients move to a closer access point sooner. |

Each access point uses the newest standard its radio supports on the band
(Wi-Fi 6, then Wi-Fi 5 on 5 GHz, then Wi-Fi 4) at the widest width its
hardware supports up to the profile's width. A radio that serves several
bands is given one band: radios with a single band keep it, the others take
the first free band in the order 2.4, 5, 6 GHz.

## Channel planning

Channel planning gives neighbouring access points different channels from
the profile's channel set. It runs for every radio whose profile has several
channels and that is not overridden on the access point.

### Schedule and Optimise channels

On **WiFi Controller > Managed APs**, **Channel planning** sets the schedule:

| Schedule | Runs |
|---|---|
| Off | Only with **Optimise channels**. |
| Daily | Once a day at the set time (default 03:00). |
| Every few hours | Every 1 to 24 hours (default 6). |

The panel shows the last run, whether it was scheduled or on demand, and the
access points whose channel changed. **Optimise channels** starts a run at
once. A daily run at a quiet time is a good default: scanning takes each
radio off its channel for a few seconds, which clients may notice as a short
pause.

![Channel planning schedule](../../assets/screenshots/wifi-controller/channel-planning.png)

*The Channel planning panel on Managed APs with the schedule and the last
run.*

In the Managed APs list, a planning icon next to a channel marks a channel
assigned by the channel planning.

### Why it works

A planning run has four steps:

1. **Scan:** every adopted access point scans its surroundings on one
   interface per radio and reports the networks it hears with their channel
   and signal, and its own BSSIDs (the radio MAC addresses of its SSIDs).
2. **Neighbours and interference:** a network whose BSSID belongs to another
   managed access point makes the two access points neighbours, heard in
   either direction. Every other network counts as interference.
3. **Assign:** per band, the access points with the most managed neighbours
   are handled first. For each channel of its set, the firewall adds up a
   cost:
    - each interfering network, weighted by its signal (decibels above
      -100 dBm) and by its overlap with the channel;
    - each neighbour already given a channel, weighted the same way.

    The channel with the lowest cost wins; on a tie, the current channel is
    kept, then the order of the set decides. On 2.4 GHz, channels closer than
    five channels apart overlap partially (one channel apart: 80 %, four
    apart: 20 %); on 5 GHz and 6 GHz only the same primary channel overlaps.
4. **Push:** the result is saved and only the access points whose channel
   changed receive a new configuration. A message is written to the system
   log (`policy_wifi: channel planning ...`).

An access point that cannot be reached during a run keeps its previous
channel. An access point alone in its profile gets the least busy channel of
the set.

The greedy order (most connected access points first) places the access
points with the most constraints while all channels are still free; the
signal weighting makes a strong, close neighbour count more than a faint
distant one, so the plan separates the access points that would actually
interfere.
