---
description: "Install Boundgate step by step: choose and verify the image, write it to a USB stick with balenaEtcher, Rufus or dd, boot the installer, install to disk, and sign in for the first time."
---

# Install

Boundgate is installed from its own images, published on the
[download page](https://boundgate.org/download/) with signed checksums. It is
a separate product: existing OPNsense installations are not converted. A
configuration can be rebuilt on a new Boundgate installation.

This guide walks through the installation from the download to the first
sign-in. Each step names a graphical tool first; the command-line
equivalent follows for those who prefer it.

## What it is

An installation has two parts. First a **live system** runs from a USB
stick (or, in a virtual machine, from the ISO). It starts with a working
default configuration and contains the installer. The installer then copies
the system to the internal disk of the firewall. After a reboot without the
USB stick, the firewall runs from its own disk.

The preinstalled images (nano and the virtual machine disk) skip the
installer: they are the finished system and boot directly.

## Requirements

Boundgate runs on 64-bit x86 (amd64) hardware and on virtual machines with
UEFI or BIOS firmware. It needs at least two network interfaces, one for the
internet (WAN) and one for the internal network (LAN). Recommended
processor, memory and storage sizes for routing, inspection and VPN use are
listed under [Hardware requirements](https://boundgate.org/hardware/).

For an installation on hardware you also need:

- a USB stick of at least 4 GB; everything on it is erased
- a computer to download and write the image (Windows, macOS or Linux)
- a monitor and keyboard on the firewall, or a serial console cable for
  appliances without a video output

## How it works

1. **Choose the image** that matches the firewall.
2. **Download and verify** it, so you know the file is complete and
   unchanged.
3. **Write the image** to a USB stick.
4. **Boot** the firewall from the USB stick and start the installer.
5. **Install** to the internal disk and reboot.
6. **Sign in** to the web interface and complete the setup wizard.

## Step 1: Choose the image

| Image | File | Use |
|---|---|---|
| USB installer (VGA) | `…-vga-amd64.img.bz2` | Physical firewalls with a monitor and keyboard |
| USB installer (serial) | `…-serial-amd64.img.bz2` | Appliances with a serial console and no video output |
| ISO installer | `…-dvd-amd64.iso.bz2` | Virtual machines, virtual media or an optical drive |
| Preinstalled (nano) | `…-nano-amd64.img.bz2` | Ready-to-run system for a USB stick, SD/CF card or SSD |
| Virtual machine disk | `…-vm-amd64.qcow2` | Preinstalled disk for KVM-based hypervisors |

If unsure, choose the **USB installer (VGA)** for hardware and the
**virtual machine disk** or the **ISO installer** for a virtual machine
(see [Virtual machines](#virtual-machines)).

The `.bz2` images are compressed with bzip2. balenaEtcher and Rufus write
them as they are; for the command line and for virtual machines,
decompress them first.

## Step 2: Download and verify the image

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

## Step 3: Write the image to a USB stick

Writing the image replaces everything on the USB stick, including its
partitions. Copying the file onto the stick in the file manager does not
work: the stick must be written as a whole disk.

!!! warning "Writing erases the target disk"
    Every tool below overwrites the selected disk completely. Remove other
    USB drives and memory cards before you start, and check the disk name
    and size twice before you confirm. Choosing the wrong disk destroys the
    data on it.

### With balenaEtcher (recommended)

[balenaEtcher](https://etcher.balena.io/) is free and open source
(Apache-2.0) and runs on Windows, macOS and Linux. It writes `.img`, `.iso`
and `.bz2`-compressed images directly, without a separate decompression
step, and verifies the USB stick after writing.

1. Install and start balenaEtcher.
2. Click **Flash from file** and select the downloaded `.img.bz2` file.
3. Click **Select target** and choose the USB stick. Check its size.
4. Click **Flash!** and confirm the administrator prompt. Wait until
   writing and validation are complete.
5. Remove the USB stick. If the computer reports that the stick cannot be
   read, choose *Eject* or *Ignore*: do not format it.

### With Rufus (Windows)

[Rufus](https://rufus.ie/) is free and open source (GPL-3.0) and runs on
Windows. It opens `.img` files and compressed images such as `.bz2`
directly and writes them as a disk image (DD mode).

1. Start Rufus and select the USB stick under **Device**.
2. Click **SELECT** and choose the downloaded `.img.bz2` file.
3. Leave the other settings as Rufus sets them for a disk image and click
   **START**.
4. Confirm the warning that all data on the device will be destroyed, and
   wait until the status shows **READY**.

### On the command line

Decompress the image first. `-k` keeps the compressed file:

```
bunzip2 -k Boundgate-VERSION-vga-amd64.img.bz2
```

On Windows, decompress with 7-Zip (right-click the file, **7-Zip > Extract
Here**) and write the image with balenaEtcher or Rufus.

=== "Linux"

    1. Insert the USB stick and list the disks:

        ```
        lsblk -d -o NAME,SIZE,MODEL,TRAN
        ```

        The USB stick shows `usb` in the `TRAN` column, for example `sdb`.
        Compare the size with the stick.

    2. Unmount any partitions of the stick that the desktop mounted
       automatically, for example `sudo umount /dev/sdb1`.

    3. Write the image. Replace `sdX` with the name of the stick; use the
       whole disk (`sdb`), not a partition (`sdb1`):

        ```
        sudo dd if=Boundgate-VERSION-vga-amd64.img of=/dev/sdX bs=1M conv=fsync status=progress
        ```

    !!! danger "Double-check the device"
        `dd` writes to the device you name without asking. A wrong name
        overwrites another disk of the computer, including the system disk.

=== "macOS"

    1. Insert the USB stick and list the disks:

        ```
        diskutil list external
        ```

        Note the identifier of the stick, for example `/dev/disk4`, and
        compare the size with the stick.

    2. Unmount the stick (it stays connected):

        ```
        diskutil unmountDisk /dev/diskN
        ```

    3. Write the image to the raw device `/dev/rdiskN`, which is faster
       than `/dev/diskN`. Replace `N` with the number from step 1:

        ```
        sudo dd if=Boundgate-VERSION-vga-amd64.img of=/dev/rdiskN bs=1m
        ```

        Press Ctrl+T to see the progress.

    4. Eject the stick: `diskutil eject /dev/diskN`

    !!! danger "Double-check the device"
        `dd` writes to the device you name without asking. A wrong number
        overwrites another disk of the computer, including the system disk.

## Step 4: Connect to the console

The installer runs on the console of the firewall.

- **USB installer (VGA):** connect a monitor and a USB keyboard.
- **USB installer (serial):** connect the serial console port of the
  appliance to your computer and open a terminal program with the settings
  **115200 baud, 8 data bits, no parity, 1 stop bit (8N1)**, no flow
  control.

=== "Windows"

    Use [PuTTY](https://www.chiark.greenend.org.uk/~sgtatham/putty/) (free
    and open source, MIT licence). Find the COM port of the console cable in
    *Device Manager > Ports (COM & LPT)*. In PuTTY choose **Serial**, enter
    the port (for example `COM3`) and the speed `115200`, and click
    **Open**.

=== "macOS"

    Find the device of the console cable with `ls /dev/cu.*`, then connect
    with `screen` or `cu`:

    ```
    screen /dev/cu.usbserial-XXXX 115200
    ```

    End `screen` with Ctrl+A, then K and Y.

=== "Linux"

    The console cable usually appears as `/dev/ttyUSB0` (or
    `/dev/ttyACM0`). Connect with `screen`, `minicom` or `cu`:

    ```
    sudo screen /dev/ttyUSB0 115200
    sudo minicom -D /dev/ttyUSB0 -b 115200
    sudo cu -l /dev/ttyUSB0 -s 115200
    ```

## Step 5: Boot from the USB stick

1. Insert the USB stick into the firewall and switch it on.
2. Open the boot menu and choose the USB stick. The key depends on the
   manufacturer and is usually shown briefly at power-on; common keys are
   F11, F12, F8 or Esc. On appliances with a serial console the boot menu
   appears in the terminal. Alternatively, put the USB stick first in the
   boot order in the firmware setup.
3. The live system starts. This takes a few minutes and ends with a
   `login:` prompt.

Both UEFI and BIOS (legacy) firmware are supported.

## Step 6: Install to disk

The live system accepts two logins:

| Login | Password | Starts |
|---|---|---|
| `installer` | `boundgate` | The installer |
| `root` | `boundgate` | The console menu of the live system |

Log in as `installer` with password `boundgate`. The installer is operated
with the arrow keys, Tab, Space (to tick an entry) and Enter.

1. **Keymap Selection** (VGA console only): choose the keyboard layout, or
   keep the default and continue.
2. **Choose one of the following tasks:** select the file system:

    - **Install (ZFS)** — recommended for an SSD or hard disk. ZFS keeps
      checksums of all data and can mirror two disks.
    - **Install (UFS)** — a simpler file system for small disks, CF/SD
      cards and systems with little memory.

    If the system has less than 3 GB of memory, the installer warns about
    it; choose **Proceed anyway** to continue.

3. **Select the disk:**

    - *ZFS:* in **ZFS Configuration**, open **Pool Type/Disks**, choose
      **stripe** for one disk or **mirror** for two disks, tick the target
      disk(s) with Space and confirm, then select **Install**.
    - *UFS:* select the target disk. On disks of 30 GB or more the installer
      offers a swap partition; accept the recommendation.

    The USB stick appears in the list as well: choose the internal disk.

4. **Last Chance!** The installer names the disk it will erase. Choose
   **YES** to install. The copy takes a few minutes.
5. **Set Password:** enter a new password for `root` and confirm it. This
   password replaces `boundgate` for the console, SSH and the web interface.
6. **Final Configuration:** choose **Complete Install**. (**Root Password**
   sets the password again.)
7. **Installation Complete:** choose **Reboot now** and remove the USB stick
   while the firewall restarts, so that it boots from the internal disk.

The nano image and the virtual machine disk are already installed: boot
them directly. Their `root` password is `boundgate` until you change it.

## Virtual machines

=== "KVM-based hypervisors"

    For hypervisors based on KVM (for example Proxmox VE, virt-manager /
    libvirt), use the **virtual machine disk** (`.qcow2`). It is a
    preinstalled system: there is no installer.

    1. Create a virtual machine for a 64-bit system with at least the
       memory and processor cores listed under
       [Hardware requirements](https://boundgate.org/hardware/). Do not
       create a new disk.
    2. Import the `.qcow2` file as the virtual machine's disk (in
       virt-manager: *Import existing disk image*; in Proxmox VE: import the
       disk to a storage and attach it). Enlarge it if you need more space.
    3. Add two network adapters of the type **virtio**: the first becomes
       WAN, the second LAN. Connect them to the bridges or networks of the
       WAN and the LAN.
    4. Start the virtual machine and continue with [Result](#result).

=== "Other hypervisors"

    For other hypervisors (for example VMware, Hyper-V, VirtualBox), use
    the **ISO installer**.

    1. Decompress the `.iso.bz2` file (`bunzip2 -k`, or 7-Zip on Windows).
    2. Create a virtual machine for a 64-bit system with an empty disk and
       two network adapters, one for WAN and one for LAN, sized as listed
       under [Hardware requirements](https://boundgate.org/hardware/).
    3. Attach the ISO as a virtual CD/DVD drive and start the virtual
       machine from it.
    4. Log in as `installer` and continue with
       [Step 6](#step-6-install-to-disk). After the installation, remove the
       ISO from the virtual drive before the reboot.

## Result

After the first boot from the internal disk, the console shows the
Boundgate banner with the network interfaces and their addresses, followed
by the console menu. By default:

- the **WAN** interface requests an address by DHCP;
- the **LAN** interface has a fixed address and serves its network with
  DHCP. The console shows this address next to `LAN`.

If the WAN and LAN ports are swapped compared with the cabling, log in on
the console as `root` and choose option **1) Assign interfaces** to assign
them.

Connect a computer to the LAN port. It receives an address by DHCP. Open a
browser at `https://` followed by the LAN address shown on the console. The
browser warns about the certificate because the firewall uses a
self-signed certificate until you install your own; accept it to continue.

Sign in as `root` with the password set in the installer (`boundgate` for
the nano image and the virtual machine disk). The same login works on the
console and over SSH.

## Setup wizard

The setup wizard opens after the first sign-in. It sets the host name and
domain, DNS servers and time zone, the WAN connection type, the LAN address
and the `root` password. If the password is still `boundgate`, change it in
the wizard.

## Next steps

- [Interfaces & Zones](../guides/interfaces-zones.md)
- [Firewall Policy](../guides/firewall-policy.md)
- [Central SNAT](../guides/central-snat.md)
- [Security Profiles](../guides/security-profiles/index.md)
- [Firmware updates](../guides/system/firmware-updates.md)
