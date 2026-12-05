---
description: "Run Boundgate on KVM with libvirt: the preinstalled qcow2 disk with VirtIO disk and network devices, virt-manager or virt-install, bridges for WAN and LAN."
---

# KVM / libvirt

Boundgate runs as a KVM virtual machine managed by libvirt, set up with
virt-manager (graphical) or virt-install (command line). The preinstalled
**virtual machine disk** (`…-vm-amd64.qcow2`) is the simplest way: a 20 GB
system with UFS, no installer. The ISO installer works as well; see
[ISO install](#iso-install).

Choose and verify the image first, as described in the
[overview](index.md).

## What you get

A virtual machine with a VirtIO disk and VirtIO network devices. Boundgate
uses the FreeBSD VirtIO drivers: the network interfaces appear in the guest
as `vtnet0`, `vtnet1` and so on, in the order of the virtual machine's
network devices. `vtnet0` becomes LAN and `vtnet1` WAN at the first boot.

Each network device is connected to a Linux bridge on the host: one bridge
per network, for example `br-lan` for the internal network and `br-wan` on
the physical port of the internet connection. Create the bridges with the
host's network configuration (NetworkManager, systemd-networkd or netplan).

## Steps

1. Copy the disk to the libvirt image directory, keeping the downloaded
   file as a template:

    ```
    sudo cp Boundgate-VERSION-vm-amd64.qcow2 /var/lib/libvirt/images/boundgate.qcow2
    ```

2. To give the system more space, enlarge the disk before the first start.
   The file system grows to the size of the disk at boot:

    ```
    sudo qemu-img resize /var/lib/libvirt/images/boundgate.qcow2 40G
    ```

3. Create the virtual machine.

=== "virt-manager"

    1. **File > New Virtual Machine > Import existing disk image**.
    2. **Provide the existing storage path:** select `boundgate.qcow2`.
       **Choose the operating system:** the newest FreeBSD version offered.
    3. **Memory** and **CPUs:** as listed under
       [Hardware requirements](https://boundgate.org/hardware/).
    4. **Name:** `boundgate`. Tick **Customize configuration before
       install**, and under **Network selection** choose **Bridge device**
       with the LAN bridge.
    5. In the configuration window:
        - **VirtIO Disk 1:** check that **Disk bus** is VirtIO.
        - **NIC:** check that **Device model** is virtio.
        - **Add Hardware > Network:** **Bridge device** with the WAN bridge,
          **Device model** virtio. Add more devices for further ports.
        - **Channel qemu-ga** (`org.qemu.guest_agent.0`): virt-manager adds
          it to new virtual machines; if it is missing, add it with
          **Add Hardware > Channel**.
    6. Click **Begin Installation**. The virtual machine boots from the
       disk; no installation runs.

=== "virt-install"

    ```
    sudo virt-install \
      --name boundgate \
      --memory 4096 --vcpus 2 --cpu host-passthrough \
      --osinfo freebsd14.0 \
      --import \
      --disk path=/var/lib/libvirt/images/boundgate.qcow2,bus=virtio \
      --network bridge=br-lan,model=virtio \
      --network bridge=br-wan,model=virtio \
      --channel unix,target.type=virtio,target.name=org.qemu.guest_agent.0 \
      --graphics vnc --noautoconsole
    ```

    `--import` boots the existing disk without an installation. The first
    `--network` becomes `vtnet0` (LAN), the second `vtnet1` (WAN). Adjust
    memory, processors and bridge names to your system;
    `virt-install --osinfo list` shows the operating system names your
    version knows.

    Open the console with `virt-viewer boundgate` or in virt-manager.

## ISO install

To install from the ISO instead, decompress it (`bunzip2 -k
Boundgate-VERSION-dvd-amd64.iso.bz2`), create a new VirtIO disk and boot the
ISO, for example with virt-install:

```
sudo virt-install --name boundgate --memory 4096 --vcpus 2 --cpu host-passthrough \
  --osinfo freebsd14.0 --cdrom Boundgate-VERSION-dvd-amd64.iso \
  --disk size=20,bus=virtio \
  --network bridge=br-lan,model=virtio --network bridge=br-wan,model=virtio
```

Log in as `installer` with password `boundgate` and follow the
[installer steps](bare-metal.md#step-4-install-to-disk). The target disk is
`vtbd0`; the ISO is the CD drive `cd0`.

## Result

On the first boot, Boundgate assigns `vtnet0` to LAN and `vtnet1` to WAN,
unless you press a key within a few seconds to assign them by hand. The
console shows the Boundgate banner with the interfaces and their addresses,
followed by the console menu.

From a computer or virtual machine on the LAN bridge, open `https://`
followed by the LAN address shown on the console and sign in as `root` with
the password `boundgate` (or the password set in the installer). The setup
wizard opens (see [Setup wizard](../setup-wizard.md) and
[After the installation](index.md#after-the-installation)).

## Guest agent

The QEMU guest agent runs when the virtual machine has the guest agent channel
`org.qemu.guest_agent.0` (see the steps above). libvirt then shuts the firewall down
cleanly (`virsh shutdown --mode agent`), lists its addresses
(`virsh domifaddr boundgate --source agent`) and freezes the file system for
snapshots.

Boundgate starts the guest agent of the hypervisor it runs on by itself. To turn it off or
choose an agent, use **Hypervisor guest agent** in *System > Settings* (Automatic, Off, QEMU,
VMware or Hyper-V).

## Limits

- UEFI Secure Boot is not supported; use BIOS firmware (the default) or
  UEFI without Secure Boot.
