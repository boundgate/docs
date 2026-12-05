---
description: "Run Boundgate on VMware ESXi: install from the ISO or use a converted VMDK disk, VMXNET3 network adapters and port groups for WAN and LAN."
---

# VMware ESXi

Boundgate runs as a virtual machine on VMware ESXi. There are two ways to
set it up:

- **Install from the ISO** (`…-dvd-amd64.iso.bz2`): the installer runs in
  the virtual machine.
- **Convert the virtual machine disk** (`…-vm-amd64.qcow2`) to VMDK and
  attach it as an existing disk: a preinstalled system, no installer.

Choose and verify the image first, as described in the
[overview](index.md).

## What you get

A virtual machine with **VMXNET3** network adapters. Boundgate includes the
FreeBSD `vmx` driver: the adapters appear in the guest as `vmx0`, `vmx1` and
so on, in the order of the adapters in the virtual machine's settings.
`vmx0` becomes LAN and `vmx1` WAN at the first boot.

Each adapter is connected to a **port group** of a virtual switch. Use one
port group per network: for example *WAN* on a switch with the physical
uplink of the internet connection, and *LAN* for the internal network.
Create them under *Networking > Port groups > Add port group*. For a VLAN
trunk to the firewall, set the port group's VLAN ID to 4095 and create the
VLAN interfaces in Boundgate.

## Prepare the virtual machine

In the ESXi Host Client, choose *Virtual Machines > Create / Register VM >
Create a new virtual machine* and set:

1. **Name and guest OS:** compatibility as offered; **Guest OS family:**
   Other; **Guest OS version:** the newest *FreeBSD (64-bit)* version the
   host lists.
2. **Select storage:** the datastore for the virtual machine.
3. **Customize settings:**
    - **CPU** and **Memory:** as listed under
      [Hardware requirements](https://boundgate.org/hardware/).
    - **Hard disk 1:** ISO install: sized as listed under Hardware
      requirements. Converted disk: remove it (the existing disk is added
      later).
    - **Network Adapter 1:** the LAN port group, **Adapter Type:** VMXNET3.
    - **Add network adapter:** the WAN port group, **Adapter Type:**
      VMXNET3. Add more adapters for further ports.
    - **CD/DVD Drive 1** (ISO install): **Datastore ISO file**, select the
      ISO, and tick **Connect at power on**.
    - **VM Options > Boot Options:** **Firmware** EFI or BIOS. With EFI,
      clear **Enable UEFI secure boot**.

## Option A: Install from the ISO

1. Decompress the ISO (`bunzip2 -k Boundgate-VERSION-dvd-amd64.iso.bz2`, or
   7-Zip on Windows).
2. Upload it to a datastore: *Storage > datastore > Datastore browser >
   Upload*.
3. Create the virtual machine as above with the ISO in the CD/DVD drive.
4. Power on the virtual machine and open its console. The live system ends
   with a `login:` prompt.
5. Log in as `installer` with password `boundgate` and follow the
   [installer steps](bare-metal.md#step-4-install-to-disk). The ISO is the
   CD drive `cd0`; choose the virtual hard disk as the target.
6. Before the reboot, disconnect the ISO: *Edit settings > CD/DVD Drive 1*,
   clear **Connect** and **Connect at power on**.

## Option B: Convert the virtual machine disk

1. Convert the `.qcow2` file to VMDK with `qemu-img` (part of QEMU,
   available for Windows, macOS and Linux):

    ```
    qemu-img convert -O vmdk Boundgate-VERSION-vm-amd64.qcow2 boundgate-src.vmdk
    ```

2. Upload `boundgate-src.vmdk` to a datastore folder, for example
   `/vmfs/volumes/datastore1/boundgate/`.
3. ESXi runs disks in its own formats. On the ESXi shell (SSH), clone the
   uploaded disk into a thin-provisioned ESXi disk, then delete the
   uploaded file:

    ```
    cd /vmfs/volumes/datastore1/boundgate
    vmkfstools -i boundgate-src.vmdk boundgate.vmdk -d thin
    rm boundgate-src.vmdk
    ```

4. Create the virtual machine as above without a hard disk, then *Edit
   settings > Add hard disk > Existing hard disk* and select
   `boundgate.vmdk`. To give the system more space, enlarge the disk in the
   same dialog; the file system grows to the size of the disk at boot.
5. Power on the virtual machine and open its console.

## Bridging, promiscuous mode and forged transmits

A routed firewall needs no special port group settings. When Boundgate
forwards frames with MAC addresses other than its own, for example when two
interfaces are bridged or with high availability (virtual MAC addresses),
allow them on the port groups concerned: *Edit settings > Security* and set
**Promiscuous mode**, **MAC address changes** and **Forged transmits** to
**Accept**.

## Result

On the first boot, Boundgate assigns `vmx0` to LAN and `vmx1` to WAN, unless
you press a key within a few seconds to assign them by hand. The console
then shows the Boundgate banner with the interfaces and their addresses,
followed by the console menu.

From a computer or virtual machine on the LAN port group, open `https://`
followed by the LAN address shown on the console and sign in as `root`:
with the password set in the installer (ISO install) or `boundgate`
(converted disk). The [setup wizard](../setup-wizard.md) opens; see also
[After the installation](index.md#after-the-installation).

## Guest agent

On ESXi, Boundgate runs open-vm-tools, the open source VMware Tools. The host
client shows the firewall's addresses and VMware Tools as running, and
**Shut down** / **Restart** the guest work cleanly.

Boundgate starts the guest agent of the hypervisor it runs on by itself. To turn it off or
choose an agent, use **Hypervisor guest agent** in *System > Settings* (Automatic, Off, QEMU,
VMware or Hyper-V).

## Limits

- UEFI Secure Boot is not supported.
