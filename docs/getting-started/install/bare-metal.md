---
description: "Install Boundgate on a physical firewall: write the USB image with balenaEtcher, Rufus or dd, boot from it, run the installer and start from the internal disk."
---

# Bare metal (USB / ISO)

This page installs Boundgate on a physical firewall from a USB stick (or
from the ISO on virtual media or an optical drive). Choose and verify the
image first, as described in the [overview](index.md).

## What you get

The USB stick starts the live system with the installer. The installer
writes Boundgate to the internal disk with ZFS or UFS; after a reboot
without the USB stick, the firewall runs from its own disk.

You need:

- a USB stick of at least 4 GB; everything on it is erased
- a computer to write the image (Windows, macOS or Linux)
- a monitor and keyboard on the firewall, or a serial console cable for
  appliances without a video output

## Step 1: Write the image to a USB stick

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

The **nano** image is written the same way, directly to the medium the
firewall runs from (USB stick, SD/CF card or SSD). It has no installer:
skip to [Step 6](#step-6-first-boot).

## Step 2: Connect to the console

The installer runs on the console of the firewall.

- **USB installer (VGA) and ISO:** connect a monitor and a USB keyboard. The
  VGA images also offer a login on the serial port.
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

## Step 3: Boot from the USB stick

1. Insert the USB stick into the firewall and switch it on.
2. Open the boot menu and choose the USB stick. The key depends on the
   manufacturer and is usually shown briefly at power-on; common keys are
   F11, F12, F8 or Esc. On appliances with a serial console the boot menu
   appears in the terminal. Alternatively, put the USB stick first in the
   boot order in the firmware setup.
3. The live system starts. This takes a few minutes and ends with a
   `login:` prompt.

Both UEFI and BIOS (legacy) firmware are supported. Turn off Secure Boot.

## Step 4: Install to disk

Log in as `installer` with password `boundgate`. (`root` with the same
password opens the console menu of the live system instead.) The installer
is operated with the arrow keys, Tab, Space (to tick an entry) and Enter.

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
7. **Installation Complete:** choose **Reboot now**.

## Step 5: Remove the installation medium

Remove the USB stick while the firewall restarts (or eject the ISO from the
virtual media or optical drive), so that it boots from the internal disk. If
the firmware boot order still lists the USB stick first, the live system
starts again: remove the stick and restart.

## Step 6: First boot

The firewall starts from its internal disk. On the first boot it assigns the
network interfaces: the first interface becomes LAN, the second WAN, unless
you press a key within a few seconds to assign them by hand (see
[Interface assignment](index.md#interface-assignment)).

## Result

The console shows the Boundgate banner with the network interfaces and
their addresses, followed by the console menu. The WAN interface requests
an address by DHCP; the LAN interface has a fixed address, shown next to
`LAN`, and serves its network with DHCP.

Connect a computer to the LAN port, open `https://` followed by the LAN
address shown on the console, and sign in as `root` with the password set
in the installer (`boundgate` for the nano image). The [setup wizard](../setup-wizard.md) opens;
see also [After the installation](index.md#after-the-installation).

If the WAN and LAN ports are swapped compared with the cabling, log in on
the console as `root` and choose option **1) Assign interfaces**.

## Limits

- The installer replaces everything on the selected disk; existing
  partitions are not kept.
- UEFI Secure Boot is not supported.
