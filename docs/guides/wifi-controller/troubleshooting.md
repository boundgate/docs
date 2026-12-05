---
description: "Troubleshoot the Boundgate WiFi Controller: access points not discovered, adoption errors, SSIDs not broadcasting, channels and clients; limitations."
---

# Troubleshooting

## Access point not discovered

The **Add access point** panel only lists devices that the firewall sees
online on an internal network and that answer on TCP port 22 with OpenWrt's
SSH server.

- Check that the access point has an address on the firewall's network and
  that it no longer uses OpenWrt's default address. See
  [First-boot settings](preparing-access-points.md#first-boot-settings).
- A device that has not sent any traffic yet may not be in the firewall's
  neighbour table: enter its address and click **Look up**.
- If the look-up finds no SSH server, check that dropbear runs on the access
  point and listens on LAN, and that nothing between the firewall and the
  access point blocks TCP port 22.
- An access point that is already managed is not offered again.

## Adoption fails

| Message | Cause and fix |
|---|---|
| The access point refused the login (wrong password?) | The root password is wrong, or password logins are already switched off (for example, an access point adopted by another firewall). Enter the correct password, or reset the access point and adopt it again. |
| The access point presented another host key than the one confirmed | Another device answered at the address, or the access point was reset between the look-up and the adoption. Start again with **Create New** and compare the fingerprint. |
| No SSH host key received | The access point does not answer on TCP port 22. |
| Key login after adoption failed | The controller key was installed, but the second login failed. Check the access point's console (`logread`), then adopt again. |

## Access point offline after adoption

- Check that the access point's address has not changed: a DHCP client
  without a reservation can get a new address. Correct the **Address** in the
  access point's editor, or add a DHCP reservation.
- If the access point was reset or reinstalled, its host key changed and the
  firewall refuses to connect. Delete it from Managed APs and adopt it again.
- If the firewall was reinstalled, its controller key changed. Reset the
  access point and adopt it again.

## SSID not broadcasting

- The SSID is enabled, and the access point broadcasts **All SSIDs** or has
  the SSID selected.
- The SSID's interface is the access point's network or a VLAN of it. An
  SSID on any other interface is not sent to the access point.
- The band of the SSID is switched on in the AP profile and not switched off
  on the access point, and the access point has a radio for that band.
- On 6 GHz, the SSID uses WPA3.
- On a DFS channel, the radio first listens for radar for about a minute; the
  SSID appears afterwards.
- After a change, the banner shows access points that could not be reached;
  click **Retry** or **Push configuration**.

## Clients connected without an IP address

The client is connected to the access point but received no address from the
DHCP server of the SSID's interface:

- Check that the interface has a DHCP server with free addresses.
- For a VLAN: the switch ports between the firewall and the access point must
  carry the VLAN tagged, and the VLAN interface must be on the parent of the
  access point's network.

## Wrong country or channels

- The country of the AP profile decides the allowed channels. Check the
  **Country / Region**; after a change, remove the channels marked as not
  allowed.
- A channel shown on the access point differs from the profile: check for a
  channel override in the access point's editor, and the planning icon in the
  Managed APs list.
- Neighbouring access points on the same channel: the profile must have more
  than one channel in the set; run **Optimise channels** and check the last
  run in the **Channel planning** panel.
- The system log has an entry `policy_wifi: channel planning` for every
  planning run with the number of access points assigned and changed.

## Limitations

- Access points must run OpenWrt; they are managed over SSH. The access
  point's own web interface is switched off at adoption.
- SSIDs use personal security with a passphrase (WPA2, WPA3, WPA2/WPA3) or
  are open. The traffic is always bridged on the access point to a firewall
  interface or VLAN; there is no tunnel mode.
- Each radio serves one band at a time.
- Channel planning considers the primary channel; the channel width does not
  enter the overlap calculation. Transmit power is set per profile or access
  point; channel planning does not change it.
- The controller key is not part of the configuration backup; after a
  reinstallation of the firewall, the access points are reset and adopted
  again.
