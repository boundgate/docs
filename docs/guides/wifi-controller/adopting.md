---
description: "Adopt OpenWrt access points in the Boundgate WiFi Controller: discovery, SSH host key verification and what adoption changes on the access point."
---

# Adopting access points

**Menu:** WiFi Controller > Managed APs > Create New

Adoption puts an OpenWrt access point under the control of the firewall. The
firewall verifies the access point's identity, installs its own SSH key and
locks the access point down so that it is managed only from the firewall.

## How discovery works

The **Add access point** panel lists candidates in two ways:

- **Automatically:** every device that the firewall's device detection
  currently sees online on its internal networks (from the ARP and neighbour
  tables, all interfaces except WAN interfaces) is probed on TCP port 22. A
  device whose SSH server identifies itself as dropbear, OpenWrt's SSH server,
  and that is not managed yet is listed with its address, MAC address,
  manufacturer and interface.
- **By address:** enter the access point's IP address and click **Look up**.
  The address is probed even if the device has not been seen yet.

## Adopting an access point

Before you start, [prepare the access point](preparing-access-points.md) and
create an [AP profile](ap-profiles.md): every access point needs one.

1. Go to **WiFi Controller > Managed APs** and click **Create New**. The
   **Add access point** panel opens and lists the OpenWrt devices found.
2. If the access point is not listed, enter its address and click
   **Look up**.
3. Click **Adopt** next to the access point. The firewall fetches the access
   point's SSH host key and shows its SHA256 fingerprint.
4. Compare the fingerprint with the one on the access point. On its console
   (or in an SSH session from a trusted computer) run:

    ```sh
    dropbearkey -y -f /etc/dropbear/dropbear_ed25519_host_key
    ```

5. Enter a **Name**, select the **AP profile** and enter the access point's
   current **root password** (empty for a new OpenWrt installation).
6. Click **Adopt**. The adoption takes up to a minute; afterwards the access
   point appears in the list and receives its configuration.

![WiFi Controller > Managed APs with an adopted access point](../../assets/screenshots/wifi-controller/managed-aps.png)

*The adopted access point is listed with its status, address, live channel
and clients per radio, AP profile, model and firmware.*

## What adoption changes on the access point

The firewall logs in once with the root password and runs these steps:

| Step | Effect |
|---|---|
| Install the controller key | The firewall's public key is added to dropbear's authorised keys. |
| Set a random root password | A new random password replaces the old one; it is not stored anywhere. |
| Switch password logins off | dropbear accepts only key logins (`PasswordAuth` and `RootPasswordAuth` off). |
| Switch the web interface off | The uhttpd web server (LuCI) is disabled and stopped. |
| Read the device facts | Board name, OpenWrt release, radios and their bands, uplink port of the management network. |

The firewall then logs in a second time, with its key only. The access point
is saved only when this second login works, so a failed adoption never leaves
an access point that the firewall cannot reach. Finally the SSIDs and radio
settings are pushed.

## Why it is secure

- **Pinned host key:** the fingerprint the administrator confirmed is stored
  with the access point. Every later session checks the access point's host
  key against it and refuses to connect if it differs, so another device
  cannot take over the access point's address unnoticed.
- **Password used once:** the root password is passed to the SSH client
  through a temporary file that only the controller can read and that is
  deleted right after the login. It never appears on a command line and is
  not saved.
- **Key logins only:** after the adoption nobody can log in with a password,
  and the root password is unknown. Only the holder of the controller key, the
  firewall, can manage the access point.

The controller key is kept on the firewall and is not part of the
configuration backup. If the firewall is reinstalled, the access points are
reset to their factory settings (see
[failsafe mode and factory reset](https://openwrt.org/docs/guide-user/troubleshooting/failsafe_and_factory_reset))
and adopted again.

## Removing an access point

Deleting an access point in **Managed APs** ends the management: the firewall
no longer contacts it. The access point keeps its last configuration and the
controller key. To use it elsewhere, reset it to its factory settings.
