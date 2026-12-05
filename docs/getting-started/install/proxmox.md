---
description: "Run Boundgate on Proxmox VE: import the preinstalled qcow2 disk with qm disk import, or install from the ISO; VirtIO disk and network devices, bridges for WAN and LAN."
---

# Proxmox VE

Boundgate runs as a virtual machine on Proxmox VE. There are two ways to
set it up:

- **Import the virtual machine disk** (`…-vm-amd64.qcow2`): a preinstalled
  20 GB system with UFS. No installer; the fastest way.
- **Install from the ISO** (`…-dvd-amd64.iso.bz2`): the installer runs in
  the virtual machine, so you choose the disk size and ZFS or UFS.

Choose and verify the image first, as described in the
[overview](index.md).

## What you get

A virtual machine with VirtIO disk and network devices. Boundgate uses the
FreeBSD VirtIO drivers: the network interfaces appear in the guest as
`vtnet0`, `vtnet1` and so on, in the order of the virtual machine's network
devices (`net0`, `net1`, …).

| Proxmox VE device | Guest interface | Assigned at first boot |
|---|---|---|
| `net0` | `vtnet0` | LAN |
| `net1` | `vtnet1` | WAN |
| `net2` and more | `vtnet2` … | unassigned, available as additional ports |

Each network device is connected to a Linux bridge on the host (`vmbr0`,
`vmbr1`, …). Use one bridge per network: for example `vmbr1` for the LAN and
a bridge on the physical port of the internet connection for the WAN.
Create bridges under *Datacenter > node > System > Network > Create > Linux
Bridge*.

## Prepare the virtual machine

In the web interface, click **Create VM** and set:

| Tab | Setting |
|---|---|
| General | A VM ID and name, for example `100` and `boundgate` |
| OS | **Do not use any media** (disk import) or the ISO image (ISO install); **Guest OS Type:** Other |
| System | **SCSI Controller:** VirtIO SCSI single; keep **BIOS** at the default SeaBIOS |
| Disks | Disk import: delete the proposed disk. ISO install: a VirtIO SCSI disk sized as listed under [Hardware requirements](https://boundgate.org/hardware/) |
| CPU | Cores as listed under Hardware requirements; **Type:** host |
| Memory | As listed under Hardware requirements |
| Network | **Bridge:** the LAN bridge; **Model:** VirtIO (paravirtualized) |

Tick **QEMU Agent** on the System tab, clear **Start after created** and finish the wizard. Then add the WAN
interface: *Hardware > Add > Network Device*, the WAN bridge, model
**VirtIO (paravirtualized)**. Add more network devices for further ports.

If you use OVMF (UEFI) firmware instead of SeaBIOS, add an EFI disk without
pre-enrolled keys: Secure Boot must be off.

The same virtual machine on the command line of the Proxmox VE host:

```
qm create 100 --name boundgate --ostype other --cpu host --cores 2 --memory 4096 \
  --scsihw virtio-scsi-single --agent enabled=1 \
  --net0 virtio,bridge=vmbr1 --net1 virtio,bridge=vmbr0
```

Adjust the cores, memory and bridges to your system.

## Option A: Import the virtual machine disk

1. Copy the `.qcow2` file to the Proxmox VE host, for example with `scp`.
2. Import it to a storage of the host, for example `local-lvm`:

    ```
    qm disk import 100 Boundgate-VERSION-vm-amd64.qcow2 local-lvm
    ```

    Older Proxmox VE versions use the alias `qm importdisk` with the same
    arguments. The disk appears under *Hardware* as **Unused Disk 0**.

3. Attach the disk: double-click **Unused Disk 0**, choose the bus
   **SCSI** (on the VirtIO SCSI controller) or **VirtIO Block**, and click
   **Add**. On the command line, use the volume name the import printed:

    ```
    qm set 100 --scsi0 local-lvm:vm-100-disk-0
    ```

4. Set the boot order: *Options > Boot Order*, enable the new disk and move
   it to the top. On the command line:

    ```
    qm set 100 --boot order=scsi0
    ```

5. To give the system more space, enlarge the disk (*Hardware > Disk Action
   > Resize*) before the first start. The file system grows to the size of
   the disk at boot.
6. Start the virtual machine and open its **Console**.

## Option B: Install from the ISO

1. Decompress the ISO on your computer (`bunzip2 -k
   Boundgate-VERSION-dvd-amd64.iso.bz2`, or 7-Zip on Windows).
2. Upload it: *Datacenter > node > local > ISO Images > Upload*.
3. Create the virtual machine as above, with the ISO image on the **OS**
   tab and a new disk on the **Disks** tab.
4. Start the virtual machine and open its **Console**. The live system ends
   with a `login:` prompt.
5. Log in as `installer` with password `boundgate` and follow the
   [installer steps](bare-metal.md#step-4-install-to-disk). The target disk
   is the VirtIO disk (`da0` on the SCSI controller, `vtbd0` on VirtIO
   Block); the ISO is the CD drive `cd0`.
6. Before the reboot, remove the ISO: *Hardware > CD/DVD Drive > Edit >*
   **Do not use any media**. Check that the disk is first in the boot order.

## Result

On the first boot, Boundgate assigns `vtnet0` to LAN and `vtnet1` to WAN,
unless you press a key within a few seconds to assign them by hand. The
console then shows the Boundgate banner with the interfaces and their
addresses, followed by the console menu.

From a computer or virtual machine on the LAN bridge, open `https://`
followed by the LAN address shown on the console and sign in as `root`:
with the password `boundgate` (disk import) or the password set in the
installer (ISO install). The [setup wizard](../setup-wizard.md) opens; see also
[After the installation](index.md#after-the-installation).

## Guest agent

The QEMU guest agent runs once **QEMU Guest Agent** is enabled in the virtual
machine's *Options* (a change takes effect after the virtual machine is
stopped and started again). Proxmox VE then shows the firewall's addresses
in the *Summary*, shuts it down cleanly and freezes the file system for
backups and snapshots.

Boundgate starts the guest agent of the hypervisor it runs on by itself. To turn it off or
choose an agent, use **Hypervisor guest agent** in *System > Settings* (Automatic, Off, QEMU,
VMware or Hyper-V).

## Limits

- UEFI Secure Boot is not supported.
