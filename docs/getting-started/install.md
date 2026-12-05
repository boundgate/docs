---
description: "Install Boundgate: installer and disk images, writing the image, installation to disk, the first login and the setup wizard."
---

# Install

Boundgate is installed from its own images, published on the
[download page](https://boundgate.org/download/) with signed checksums. It is
a separate product: existing OPNsense installations are not converted. A
configuration can be rebuilt on a new Boundgate installation.

## Requirements

Boundgate runs on 64-bit x86 (amd64) hardware and on virtual machines with
UEFI or BIOS firmware. It needs at least two network interfaces, one for the
internet (WAN) and one for the internal network (LAN). Recommended
processor, memory and storage sizes for routing, inspection and VPN use are
listed under [Hardware requirements](https://boundgate.org/hardware/).

## Images

| Image | Use |
|---|---|
| ISO installer | Virtual machines, virtual media or an optical drive |
| USB installer (VGA) | Physical firewalls with a video output |
| USB installer (serial) | Appliances with a serial console (115200 baud) |
| Preinstalled (nano) | Ready-to-run system for a USB stick, SD/CF card or SSD |
| Virtual machine disk | Preinstalled qcow2 disk for KVM-based hypervisors |

The `.bz2` images are compressed; decompress them before use. Check the
download against `SHA256SUMS` and its signature as described on the
download page.

## Install to disk

1. Write the USB image to the whole stick, or attach the ISO to the virtual
   machine as a CD/DVD drive.
2. Boot from the medium. The live system starts with the default
   configuration.
3. Log in on the console as `installer` with password `boundgate`.
4. Choose ZFS or UFS and the target disk, confirm, and reboot without the
   installation medium.

The nano image and the virtual machine disk are already installed: boot
them directly.

## First login

After the first boot the WAN interface requests an address by DHCP and the
LAN interface serves its network with DHCP. The console shows the LAN
address; option 1 of the console menu assigns the network ports to WAN and
LAN if the defaults do not match the cabling.

Connect a computer to the LAN port, open `https://` followed by the LAN
address and sign in as `root` with password `boundgate`. The same login
works on the console and over SSH.

## Setup wizard

The setup wizard opens after the first sign-in. It sets the host name and
domain, DNS servers and time zone, the WAN connection type, the LAN address
and a new `root` password. Change the default password in the wizard.

## Next steps

- [Interfaces & Zones](../guides/interfaces-zones.md)
- [Firewall Policy](../guides/firewall-policy.md)
- [Central SNAT](../guides/central-snat.md)
- [Security Profiles](../guides/security-profiles/index.md)
- [Firmware updates](../guides/system/firmware-updates.md)
