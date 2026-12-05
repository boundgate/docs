---
description: "Install Boundgate: choose the image for hardware or a virtual machine, verify the download, and follow the page for bare metal, Proxmox VE, Microsoft Hyper-V, VMware ESXi or KVM / libvirt."
---

# Install overview

Boundgate is installed from its own images, published on the
[download page](https://boundgate.org/download/) with signed checksums. It is
a separate product: existing OPNsense installations are not converted. A
configuration can be rebuilt on a new Boundgate installation.

This page helps you choose the image, check the download and know what to
expect after the installation. The steps for each target are on their own
pages:

- [Bare metal (USB / ISO)](bare-metal.md)
- [Proxmox VE](proxmox.md)
- [Microsoft Hyper-V](hyper-v.md)
- [VMware ESXi](vmware-esxi.md)
- [KVM / libvirt](kvm.md)

## What it is

Boundgate is delivered in two forms:

- **Installer images** (USB and ISO) start a **live system**: Boundgate runs
  from the medium with a working default configuration and contains the
  installer. The installer copies the system to the internal disk; after a
  reboot without the medium, the firewall runs from its own disk.
- **Preinstalled images** (nano and the virtual machine disk) are the
  finished system. They have no installer and boot directly.

## Choose the image

| Image | File | Use |
|---|---|---|
| USB installer (VGA) | `…-vga-amd64.img.bz2` | Physical firewalls with a monitor and keyboard |
| USB installer (serial) | `…-serial-amd64.img.bz2` | Appliances with a serial console and no video output |
| ISO installer | `…-dvd-amd64.iso.bz2` | Virtual machines, virtual media or an optical drive |
| Preinstalled (nano) | `…-nano-amd64.img.bz2` | Ready-to-run system for a USB stick, SD/CF card or SSD |
| Virtual machine disk | `…-vm-amd64.qcow2` | Preinstalled 20 GB disk for virtual machines |

The `.bz2` images are compressed with bzip2. balenaEtcher and Rufus write
them as they are; for the command line and for virtual machines, decompress
them first (`bunzip2 -k FILE.bz2`, or 7-Zip on Windows). The `.qcow2` disk
is used as it is.

The installer images and the virtual machine disk boot with UEFI and with
BIOS (legacy) firmware. UEFI Secure Boot is not supported: turn it off in
the firmware or virtual machine settings.

```mermaid
flowchart TD
    A[Where does Boundgate run?] --> B{Physical hardware?}
    B -- Yes --> C{Monitor and keyboard?}
    C -- Yes --> D[USB installer VGA]
    C -- No, serial console --> E[USB installer serial]
    B -- No, a virtual machine --> F{Hypervisor}
    F -- Proxmox VE or KVM / libvirt --> G[Virtual machine disk qcow2<br/>or ISO installer]
    F -- Microsoft Hyper-V --> H[ISO installer<br/>or qcow2 converted to VHDX]
    F -- VMware ESXi --> I[ISO installer<br/>or qcow2 converted to VMDK]
```

If unsure, choose the **USB installer (VGA)** for hardware and the **ISO
installer** for a virtual machine: it works on every hypervisor and lets you
choose the disk size and file system.

## Requirements

Boundgate runs on 64-bit x86 (amd64) hardware and virtual machines. It needs
at least two network interfaces, one for the internet (WAN) and one for the
internal network (LAN). Recommended processor, memory and storage sizes for
routing, inspection and VPN use are listed under
[Hardware requirements](https://boundgate.org/hardware/).

## Verify the download

Download the image from the [download page](https://boundgate.org/download/).
The table there lists the **SHA-256** checksum of every file. Compare it
with the checksum of the downloaded file: when both match, the download is
complete and unchanged.

Checking the download is a separate step from the verification that
balenaEtcher or Rufus carry out after writing. Those tools compare the USB
stick with the file on your computer; only the checksum shows that the file
itself is the one published.

=== "Windows"

    **Graphical:** install [OpenHashTab](https://github.com/namazso/OpenHashTab)
    (free and open source, GPL-3.0). Right-click the downloaded file, choose
    **Properties** and open the **Hashes** tab. Paste the checksum from the
    download page into the field at the bottom: OpenHashTab shows whether it
    matches the SHA-256 of the file.

    If [7-Zip](https://www.7-zip.org/) is already installed, right-click the
    file and choose **7-Zip > CRC SHA > SHA-256** instead, then compare the
    value with the download page.

    **Command line:** open *Command Prompt* in the download folder and run

    ```
    certutil -hashfile Boundgate-VERSION-vga-amd64.img.bz2 SHA256
    ```

=== "macOS"

    Open *Terminal* (Applications > Utilities), type `shasum -a 256 `
    followed by a space, drag the downloaded file into the window and press
    Return:

    ```
    shasum -a 256 ~/Downloads/Boundgate-VERSION-vga-amd64.img.bz2
    ```

=== "Linux"

    ```
    sha256sum ~/Downloads/Boundgate-VERSION-vga-amd64.img.bz2
    ```

The download page also describes how to check the signature of the
checksum list `SHA256SUMS` with the Boundgate release key, which proves that
the checksums themselves come from Boundgate.

## Default logins

| Where | Login | Password | Opens |
|---|---|---|---|
| Live system (installer images) | `installer` | `boundgate` | The installer |
| Live system (installer images) | `root` | `boundgate` | The console menu of the live system |
| Installed system | `root` | set in the installer | Console menu, SSH and web interface |
| Nano image and virtual machine disk | `root` | `boundgate` | Console menu, SSH and web interface |

Change the password `boundgate` at the first sign-in; the
[setup wizard](../setup-wizard.md) asks for a new one.

## Interface assignment

The first network interface becomes **LAN** and the second **WAN**. On the
first boot, the console shows *Press any key to start the manual interface
assignment* for a few seconds. Without a key press, the interfaces are
assigned in that order; with a key press, the console asks which interface
is WAN and which is LAN.

By default:

- the **WAN** interface requests an address by DHCP;
- the **LAN** interface has a fixed address and serves its network with
  DHCP. The console shows this address next to `LAN`.

To change the assignment later, log in on the console as `root` and choose
option **1) Assign interfaces**.

## After the installation

1. Connect a computer to the LAN. It receives an address by DHCP.
2. Open a browser at `https://` followed by the LAN address shown on the
   console. The browser warns about the certificate because the firewall
   uses a self-signed certificate until you install your own; accept it to
   continue.
3. Sign in as `root`. The [setup wizard](../setup-wizard.md) opens once:
   it sets the host name and domain, the `root` password, the WAN
   connection, the LAN address and DHCP server, DNS servers and time.

A new installation starts with no forward policies, only the Implicit Deny,
and the policy engine is always on: traffic through the firewall passes only
once a [firewall policy](../../guides/firewall-policy.md) accepts it.
Management from the LAN works from the start through the LAN interface's
Administrative Access.

In a virtual machine, Boundgate starts the guest agent of the hypervisor by
itself: the QEMU guest agent on Proxmox VE and KVM, open-vm-tools on VMware
ESXi, the Hyper-V daemons on Hyper-V. The hypervisor uses it to show the
firewall's addresses, shut it down cleanly and prepare backups. *System >
Settings > Hypervisor guest agent* turns it off or chooses the agent; the
hypervisor pages list what to enable on the host.

## Next steps

- [Interfaces & Zones](../../guides/interfaces-zones.md)
- [Firewall Policy](../../guides/firewall-policy.md)
- [Central SNAT](../../guides/central-snat.md)
- [Security Profiles](../../guides/security-profiles/index.md)
- [Firmware updates](../../guides/system/firmware-updates.md)
