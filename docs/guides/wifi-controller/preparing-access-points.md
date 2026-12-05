---
description: "Prepare access points for the Boundgate WiFi Controller: find a device that runs OpenWrt, install the firmware and set up the first boot."
---

# Preparing access points

The WiFi controller manages access points that run **OpenWrt**, the open
source firmware for routers and access points. Many access points from
different manufacturers can run it. Which devices are supported, and how
OpenWrt is installed on each of them, is maintained by the OpenWrt project;
this page links to those resources and lists what the controller needs on
the access point.

## Choosing an access point

Use OpenWrt's own resources to choose a device:

- [Table of Hardware](https://openwrt.org/toh/start): every device with
  OpenWrt support, its hardware, the release that first supported it and the
  current supported release. Filter the table by device type *WiFi AP*.
- The device's page in the Table of Hardware: supported hardware versions,
  installation and recovery instructions, and known limitations of the
  hardware.
- [Firmware Selector](https://firmware-selector.openwrt.org/): the images for
  a device and release, for the first installation (*factory*) and for
  upgrades (*sysupgrade*).

Choose a device whose current supported release is the latest stable OpenWrt
release, and check the exact hardware version printed on the device's label:
images are often specific to a hardware version.

### Example devices

The following access points are listed in OpenWrt's Table of Hardware with
Wi-Fi 6 and support in the current release. They are examples only; check the
device page for current support and the installation steps before buying.

| Device | Device page |
|---|---|
| Zyxel NWA50AX Pro | [toh/zyxel/nwa50ax_pro](https://openwrt.org/toh/zyxel/nwa50ax_pro) |
| NETGEAR WAX220 | [toh/netgear/wax220](https://openwrt.org/toh/netgear/wax220) |
| Cudy AP3000 v1 | [toh/cudy/ap3000_v1](https://openwrt.org/toh/cudy/ap3000_v1) |
| TP-Link EAP615-Wall v1 | [toh/tp-link/eap615-wall](https://openwrt.org/toh/tp-link/eap615-wall) |
| Ubiquiti UniFi 6 Lite (Wi-Fi 6 on 5 GHz) | [toh/ubiquiti/unifi_6_lite](https://openwrt.org/toh/ubiquiti/unifi_6_lite) |

## Installing OpenWrt

The installation depends on the device and is described on its device page.
The general steps:

1. Download the **factory** image for the device and hardware version from
   the Firmware Selector. Some devices need a different first image or a
   specific stock firmware version; the device page says so.
2. Install it as described on the device page, usually through the stock
   firmware's upgrade page, a TFTP recovery mode or a serial console. See
   OpenWrt's [factory installation](https://openwrt.org/docs/guide-quick-start/factory_installation)
   guide.
3. Later upgrades are done by the controller (see
   [Updating access point firmware](firmware.md)); they keep the
   configuration, including the controller key. Including the package
   `owut` in the image lets the access point fetch its upgrades itself.
4. If an access point no longer starts or must be reset, use OpenWrt's
   [failsafe mode and factory reset](https://openwrt.org/docs/guide-user/troubleshooting/failsafe_and_factory_reset).
   After a factory reset, the access point is adopted again.

## OpenWrt release and packages

The controller needs **OpenWrt 24.10 or later**. It uses the following
components on the access point:

| Component | Used for | In the release images for wireless devices |
|---|---|---|
| dropbear | SSH server: every management session | Yes |
| uci | Wireless and bridge configuration | Yes |
| ubus, rpcd with the iwinfo plugin | Board data, radio state, scans, client lists | Yes |
| jsonfilter | Reading ubus answers in the management scripts | Yes |
| iw | Bands of each radio, connection time of clients | Yes, on devices with wireless |
| wpad or hostapd with SAE support (`wpad-basic-mbedtls` or a full `wpad` variant) | WPA2, WPA3, protected management frames, 802.11r/k/v | Yes (`wpad-basic-mbedtls`) |

The release images from the Firmware Selector contain everything the
controller needs; the controller installs no packages. The web interface (LuCI) is not needed
and is switched off at adoption. To check the packages on the access point's
console, run `apk list --installed` (OpenWrt 25.12 and later) or
`opkg list-installed` (24.10).

## First-boot settings

A new OpenWrt installation starts with a fixed address on its LAN network,
its own DHCP server and an empty root password. Before the access point is
connected to the firewall's network, change these settings on OpenWrt's web
interface (LuCI) or console, from a computer connected directly to the access
point (see OpenWrt's
[first login](https://openwrt.org/docs/guide-quick-start/walkthrough_login)
guide):

| Setting | Where in LuCI | Value |
|---|---|---|
| Address | Network > Interfaces > lan > General Settings | A free address on the firewall's network with the firewall as gateway and DNS server, for example 192.0.2.21/24 with gateway 192.0.2.1; or protocol DHCP client with a DHCP reservation on the firewall. The controller manages the access point at this address. |
| DHCP server | Network > Interfaces > lan > DHCP Server | **Ignore interface** on, router advertisements and DHCPv6 disabled, so they do not compete with the firewall's. |
| Root password | System > Administration | Empty or any password; it is needed once for the adoption and replaced by a random password afterwards. |
| SSH | System > Administration > SSH Access | Enabled on the lan interface (the default). |

Save and apply; the access point is then reachable at its new address only.

The management network of the access point must be OpenWrt's network *lan*
with the wired uplink port in it: the controller reads the uplink port from
it and bridges untagged SSIDs into it. Then connect the access point to the
switch port of the firewall network and [adopt it](adopting.md).
