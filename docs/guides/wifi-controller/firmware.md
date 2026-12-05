---
description: "Update the OpenWrt firmware of the access points managed by the Boundgate WiFi Controller: release check, upgrade per access point or rolling upgrade of all, maintenance window."
---

# Updating access point firmware

**Menus:** System > Firmware & Updates, **Access Points**; WiFi Controller >
Managed APs, **Firmware**

## What it is

The WiFi controller keeps the OpenWrt release of the managed access points
current. Once a day it compares the release installed on each access point
with the releases OpenWrt publishes, and shows the access points with an
available update next to the firewall's own firmware on **System > Firmware &
Updates**. An administrator upgrades a single access point or all of them; the
controller upgrades them one after the other, so the wireless network stays up
on the other access points while one restarts.

The upgrade keeps the settings of the access point and its adoption: after the
restart, the firewall manages the access point again with the same key and
sends its configuration.

## How it works

The controller uses OpenWrt's own upgrade tools; it builds no images and keeps
no firmware files.

**Attended sysupgrade.** OpenWrt's upgrade server (`sysupgrade.openwrt.org`)
builds a firmware image on request for an exact device and release with the
packages the device has installed. The image is therefore a new release of the
same installation, not the generic image of the device.

The image is obtained in one of two ways:

| Way | When | Steps |
|---|---|---|
| **owut on the access point** | The access point has *owut* (OpenWrt's attended sysupgrade tool, OpenWrt 24.10 and later) and reaches the upgrade server | The firewall starts `owut upgrade` on the access point. owut requests the image, downloads it, checks its SHA-256 checksum, tests it with `sysupgrade --test` and installs it with `sysupgrade`. |
| **Through the firewall** | The access point has no owut, or no internet access (for example, it sits behind a captive portal) | The firewall sends the same request to the upgrade server, downloads the image and checks its SHA-256 checksum, copies it to the access point over SSH, checks the checksum again there, tests it with `sysupgrade -T` and installs it with `sysupgrade`. |

If the upgrade server cannot build an image, the firewall uses the official
sysupgrade image of the device from OpenWrt's download server, but only when
the access point has no packages beyond those of the official image;
otherwise the upgrade stops and names the missing packages.

```mermaid
sequenceDiagram
    participant F as Firewall
    participant P as Access point
    participant U as OpenWrt upgrade server
    F->>P: Read release, board and packages (SSH)
    F->>U: Available releases (daily)
    Note over F: Update available
    alt owut on the access point, internet access
        F->>P: owut upgrade (new release)
        P->>U: Build request: device, release, packages
        U->>P: Image (SHA-256 checked, sysupgrade test)
    else through the firewall
        F->>U: Build request: device, release, packages
        U->>F: Image (SHA-256 checked)
        F->>P: Copy image (SSH), check, sysupgrade test
    end
    P->>P: sysupgrade, settings kept, restart
    F->>P: Back online: same release as requested?
    F->>P: Send configuration, check the SSIDs are up
    Note over F: Next access point
```

**Release.** By default an access point is upgraded to the newest release of
the series it runs, for example from 25.12.5 to 25.12.6. With **Upgrade to:
Newest release series**, access points with owut and internet access also move
to a new series (for example from 24.10 to 25.12); the others stay on the
newest release of their series.

**Rolling upgrade.** **Upgrade all** upgrades every access point with an
available update, one at a time. The next access point starts only when the
previous one is back online with the new release and its SSIDs are
broadcasting again. The run stops at the first failure; the remaining access
points are not started.

## Configuration example

Two access points, *AP-Reception* and *AP-Office*, run OpenWrt 25.12.5; the
daily check has found 25.12.6.

1. Open **System > Firmware & Updates**. The **Overview** shows the card
   **Access points** with *Update available for 2 of 2 access points*.
2. Open the **Access Points** tab. Each access point shows its installed and
   available release.
3. Click **Upgrade all (2)** and confirm. The dialog lists the access points in
   the order they are upgraded.
4. Watch the progress line: *Upgrading AP-Reception: Getting the image*,
   *Restarting*, *Sending the configuration*; then the same for *AP-Office*.

To upgrade a single access point, click **Upgrade** in its row, or open
**WiFi Controller > Managed APs** and choose **Upgrade to OpenWrt 25.12.6** in
the row's menu.

### Automatic upgrades in a maintenance window

On the **Access Points** tab, open **Settings**:

| Setting | Description |
|---|---|
| Upgrade to | **Newest release of the installed series** (default) or **Newest release series**. |
| Automatic upgrades | **Upgrade in a maintenance window**. Off by default. |
| Days, Start, End | The days and the window, for example Sunday 02:00 to 05:00. At the start of the window, the access points with an available update are upgraded one after the other; no access point is started after the end of the window. |

Click **Save**.

## Result

- **System > Firmware & Updates > Access Points**: per access point the
  model, the installed and available release, the status (*Up to date*,
  *Update available*, *Upgrading*, *Upgrade failed*, *Manual upgrade
  needed*, *Not reachable*) and the time of the last check; above the table the
  running or last upgrade run; below it the recent firmware events.
- **Overview**: the **Access points** card with the number of access points
  that have an update.
- **WiFi Controller > Managed APs**: the **Firmware** column shows the
  installed release and a mark when an update is available, an upgrade runs or
  the last upgrade failed. **Firmware** in the toolbar opens the same view as
  the Access Points tab.
- **Dashboard**: the *Firmware and Security Updates* widget has a line
  **Access points**.
- **Notifications** (the bell in the header): *Access Point Firmware* lists
  available updates and failed upgrades.
- **Log & Report > Events**, System events: one event per step, for example
  `access point AP-Reception firmware upgrading: OpenWrt 25.12.5 to 25.12.6 (owut)`,
  `... rebooting`, `... online: back online with OpenWrt 25.12.6, SSIDs up` or
  `... failed: ...`.

## Why it works

**Settings and adoption survive.** `sysupgrade` saves the configuration
before it writes the new image and restores it at the first start. OpenWrt
keeps `/etc/config`, the SSH server's directory `/etc/dropbear` (with the
controller key and the access point's host keys) and the password file. The
access point therefore comes back with the same address, the same SSH host key
that the firewall has pinned, and the controller key. An upgrade re-enables
services with their image defaults; the controller switches the access point's
web interface off again before it sends the configuration.

**The same installation, newer.** The build request names the device's
target and profile, the release, the root file system and the packages the
access point has installed. The image contains the same packages, for example
a full `wpad` variant, in the new release. A generic image would replace them
with the defaults of the device.

**Verified images.** The image is checked against the SHA-256 checksum
published by the upgrade server (or, for the official image, by OpenWrt's
download server) over HTTPS, on the firewall and again on the access point,
and `sysupgrade` tests that it fits the device before anything is written.

**Failure is contained.** If `sysupgrade` refuses the image, the access point
keeps running its release and the event says *the access point kept its
firmware*. If the access point does not come back within 15 minutes, or comes
back without its SSIDs, the run stops before the next access point, so at
most one access point is affected.

**Status after the restart.** After the access point answers again, the
controller reads the release (it must be the requested one), sends the
configuration and checks that every SSID has a wireless interface on a
running radio. Only then is the upgrade counted as done.

## Manual upgrade

Access points older than OpenWrt 24.10, and development snapshots, show
**Manual upgrade needed**. Install a current release once:

1. In the [Firmware Selector](https://firmware-selector.openwrt.org/), select
   the device and the release, and download the **sysupgrade** image.
2. Install it with **keep settings**: OpenWrt's console
   `sysupgrade -v /tmp/<image>` after copying the image to `/tmp`, or see
   [Upgrading OpenWrt firmware](https://openwrt.org/docs/guide-user/installation/generic.sysupgrade).
   The controller has switched the web interface and password logins off;
   use the console or OpenWrt's failsafe mode.
3. After the restart, the access point is managed again; later updates are
   done by the controller.

Images built with the Firmware Selector's **Customize installed packages**
can include owut (package `owut`).

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| *Available releases unknown* | The firewall cannot reach `sysupgrade.openwrt.org`. Check the firewall's internet access and DNS. |
| *Not reachable* | The access point does not answer over SSH; see [Troubleshooting](troubleshooting.md). |
| *the upgrade server could not build an image* | The server is busy or a package is not available for the new release. Try again later; the event has the server's message. |
| *the official image lacks installed packages* | The upgrade server failed and the access point has extra packages. Try again later. |
| *the access point refused the image* | `sysupgrade -T` rejected the image (wrong device or not enough space). The access point kept its firmware. |
| *did not come back within 15 minutes* | Check the access point's power and console. If it does not start, use OpenWrt's [failsafe mode](https://openwrt.org/docs/guide-user/troubleshooting/failsafe_and_factory_reset). |
| *SSIDs did not come up* | The upgrade worked; check the radios on the access point and push the configuration again from Managed APs. |

## Limitations

- The access point needs about the image's size of free memory (`/tmp`); the
  firewall checks it before copying the image.
- A new release series is only installed by access points with owut and
  internet access.
- Access points older than OpenWrt 24.10 are upgraded by hand once.

## Related guides

- [Preparing access points](preparing-access-points.md)
- [Managed APs and WiFi Clients](managed-aps-clients.md)
- [Firmware and updates](../system/firmware-updates.md)
- [Outbound connections](../../reference/outbound-connections.md)
