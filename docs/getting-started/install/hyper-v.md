---
description: "Run Boundgate on Microsoft Hyper-V: a Generation 2 virtual machine with Secure Boot off, synthetic network adapters, installation from the ISO or a converted VHDX disk."
---

# Microsoft Hyper-V

Boundgate runs as a virtual machine on Microsoft Hyper-V. There are two
ways to set it up:

- **Install from the ISO** (`…-dvd-amd64.iso.bz2`): the installer runs in
  the virtual machine.
- **Convert the virtual machine disk** (`…-vm-amd64.qcow2`) to VHDX and use
  it as the virtual machine's disk: a preinstalled system, no installer.

Choose and verify the image first, as described in the
[overview](index.md).

## What you get

A virtual machine with Hyper-V's synthetic devices. Boundgate includes the
FreeBSD Hyper-V drivers: synthetic network adapters appear in the guest as
`hn0`, `hn1` and so on, in the order of the adapters in the virtual
machine's settings. `hn0` becomes LAN and `hn1` WAN at the first boot.

Both generations of virtual machine work:

- **Generation 2** (recommended) boots with UEFI. Secure Boot must be
  turned off.
- **Generation 1** boots with BIOS; the disk is attached to the IDE
  controller.

Each network adapter is connected to a virtual switch. Use one switch per
network: an **external** switch on the physical port of the internet
connection for the WAN, and an external or **private** switch for the LAN.
Create switches in *Hyper-V Manager > Virtual Switch Manager*.

## Prepare the virtual machine

In *Hyper-V Manager*, choose **New > Virtual Machine** and set:

1. **Specify Generation:** Generation 2.
2. **Assign Memory:** as listed under
   [Hardware requirements](https://boundgate.org/hardware/). Clear **Use
   Dynamic Memory for this virtual machine**.
3. **Configure Networking:** the LAN switch. This adapter becomes `hn0`.
4. **Connect Virtual Hard Disk:**
    - ISO install: **Create a virtual hard disk**, sized as listed under
      Hardware requirements.
    - Converted disk: **Use an existing virtual hard disk** and select the
      VHDX file (see [Option B](#option-b-convert-the-virtual-machine-disk)).
5. **Installation Options** (ISO install): **Install an operating system
   from a bootable image file** and select the decompressed ISO.

Before the first start, open the virtual machine's **Settings**:

- **Security:** clear **Enable Secure Boot**.
- **Processor:** set the number of virtual processors as listed under
  Hardware requirements.
- **Add Hardware > Network Adapter:** add the WAN adapter and connect it to
  the WAN switch. Add more adapters for further ports.

The same virtual machine in PowerShell (as administrator):

```
New-VM -Name boundgate -Generation 2 -MemoryStartupBytes 4GB -NewVHDPath "D:\VMs\boundgate.vhdx" -NewVHDSizeBytes 20GB -SwitchName "LAN"
Set-VMFirmware -VMName boundgate -EnableSecureBoot Off
Set-VMProcessor -VMName boundgate -Count 2
Set-VMMemory -VMName boundgate -DynamicMemoryEnabled $false
Add-VMNetworkAdapter -VMName boundgate -SwitchName "WAN"
```

For a converted disk, use `-VHDPath` with the VHDX file instead of
`-NewVHDPath` and `-NewVHDSizeBytes`.

## Option A: Install from the ISO

1. Decompress the ISO (7-Zip on Windows: right-click, **7-Zip > Extract
   Here**).
2. Create the virtual machine as above with the ISO as installation medium.
   In PowerShell:

    ```
    Add-VMDvdDrive -VMName boundgate -Path "D:\ISO\Boundgate-VERSION-dvd-amd64.iso"
    Set-VMFirmware -VMName boundgate -FirstBootDevice (Get-VMDvdDrive -VMName boundgate)
    ```

3. Start the virtual machine and connect to it. The live system ends with a
   `login:` prompt.
4. Log in as `installer` with password `boundgate` and follow the
   [installer steps](bare-metal.md#step-4-install-to-disk). The target disk
   is the virtual hard disk (`da0`); the ISO is the DVD drive `cd0`.
5. Before the reboot, remove the ISO: *Settings > SCSI Controller > DVD
   Drive >* **None**.

## Option B: Convert the virtual machine disk

Convert the `.qcow2` file to VHDX with `qemu-img` (part of QEMU, available
for Windows, macOS and Linux):

```
qemu-img convert -O vhdx Boundgate-VERSION-vm-amd64.qcow2 boundgate.vhdx
```

Copy `boundgate.vhdx` to the Hyper-V host and create the virtual machine
with **Use an existing virtual hard disk**. To give the system more space,
enlarge the disk first (*Settings > Hard Drive > Edit > Expand*); the file
system grows to the size of the disk at boot.

## Bridging and MAC address spoofing

A routed firewall needs no special switch settings. When Boundgate forwards
frames with MAC addresses other than its own, for example when two
interfaces are bridged or with high availability (virtual MAC addresses),
turn on **MAC address spoofing** on the adapters concerned: *Settings >
Network Adapter > Advanced Features > Enable MAC address spoofing*. In
PowerShell:

```
Set-VMNetworkAdapter -VMName boundgate -Name "Network Adapter" -MacAddressSpoofing On
```

## Result

On the first boot, Boundgate assigns `hn0` to LAN and `hn1` to WAN, unless
you press a key within a few seconds to assign them by hand. The console
then shows the Boundgate banner with the interfaces and their addresses,
followed by the console menu.

From a computer or virtual machine connected to the LAN switch, open
`https://` followed by the LAN address shown on the console and sign in as
`root`: with the password set in the installer (ISO install) or
`boundgate` (converted disk). The [setup wizard](../setup-wizard.md) opens; see also
[After the installation](index.md#after-the-installation).

## Guest agent

On Hyper-V, Boundgate runs the Hyper-V daemons of FreeBSD for the integration
services: key-value exchange (the firewall's addresses in Hyper-V Manager)
and backup (Volume Shadow Copy). Shutdown and time synchronization work
through the kernel drivers. The integration services are on by default
(*Settings > Integration Services* of the virtual machine).

Boundgate starts the guest agent of the hypervisor it runs on by itself. To turn it off or
choose an agent, use **Hypervisor guest agent** in *System > Settings* (Automatic, Off, QEMU,
VMware or Hyper-V).

## Limits

- Secure Boot must be off.
- Dynamic Memory is not supported for FreeBSD guests; assign a fixed amount
  of memory.
