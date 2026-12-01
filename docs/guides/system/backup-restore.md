# Backup and restore

**Menus:** User menu (header) > Configuration > Backup / Restore; User menu >
Configuration > Revisions

The whole configuration of the firewall is one XML file: interfaces, policies,
objects, VPNs, users, certificates with their keys, and the settings of every
service. A backup is a copy of that file. The firewall also keeps a local
history of earlier versions (**revisions**), so that a change can be compared
and undone without a backup file.

Backup, restore and revisions are available to administrators with the
**super_admin** profile.

## Concepts

### Revisions

Every saved change creates a revision with the time, the administrator, the
address it came from and the page or API endpoint that made it. The number of
revisions kept is set by **Backup Count**. Revisions stay on the firewall: a
failed disk or a factory reset removes them, so download backups as well.

### What a backup contains

The backup file contains the complete configuration, including password
hashes, private keys of certificates, pre-shared keys and API key hashes.
Encrypt the file or store it as securely as the firewall itself. Optionally it
also contains the history data of the system graphs (RRD data).

Logs, the traffic log database and downloaded security data are not part of
the configuration; the firewall downloads the security data again after a
restore.

## Download a backup

1. Open the user menu (your user name at the top right) and choose
   **Configuration > Backup / Restore**.
2. Under **Download**, choose the options:

   | Field | Description |
   |---|---|
   | Do not backup RRD data | Leave the graph history out; the file is much smaller. |
   | Encrypt this configuration file | Encrypt the file with a **Password**, entered twice. The same password is needed to restore it. |

3. Click **Download configuration**. The file name contains the host name and
   the time.

The firmware update dialog also offers a backup download before an update;
see [Firmware and updates](firmware-updates.md#updates).

### Backup Count

**Backup Count** sets how many earlier configurations the local history keeps.
The page shows the space the history uses; larger values use more disk space.

## Restore a backup

Restoring replaces configuration on the running firewall. Plan a maintenance
window: services restart, and with **All** the firewall should be rebooted.

1. Open **Configuration > Backup / Restore**.
2. Under **Restore**, select the **Restore areas**: **All (recommended)**, or
   only some areas, for example *Firewall Policies*, *Certificates and
   Authorities* or *IPsec*. Restoring single areas copies only those parts of
   the file into the running configuration.
3. Choose the options:

   | Field | Description |
   |---|---|
   | Reboot after a successful restore | Restart the firewall when the restore is done. Recommended for a full restore. |
   | Exclude console settings from import | Keep this firewall's serial console settings. Useful when the file comes from other hardware. |
   | Flush (full) local configuration history | Delete the local revisions after the restore. |
   | Configuration file is encrypted | The file was downloaded encrypted; enter its password. |

4. Select the file and click **Restore configuration**.

A full restore on other hardware needs the interface names of the
configuration (for example the ports and VLAN parents) to exist on the new
hardware; otherwise assign the interfaces on the console after the restore.
Plugins listed in the configuration but missing on the new firewall are
offered for installation on
[Firmware & Updates > Firmware > Plugins](firmware-updates.md#plugins).

## Compare and undo changes (Revisions)

Open the user menu and choose **Configuration > Revisions**.

1. Select two revisions in **Backups (compare)**. Each entry shows the time,
   the administrator with the address, and what made the change (a page or an
   API endpoint).
2. **Changes between selected versions** shows the difference between the two
   files, removed lines in red and added lines in green.
3. The buttons under the selection act on the first selected revision:
   **Revert** makes it the running configuration again, **Remove** deletes it
   from the history, and **Download** saves it as a file.

Reverting restores the whole configuration of that revision; changes made
after it are undone. The revert itself becomes a new revision, so it can be
undone the same way.

## Example

Before changing the policies of the demo firewall:

1. Download a backup with **Encrypt this configuration file** and a password.
2. Make the change, for example a new firewall policy.
3. Open **Revisions**: the latest entry names your user, your address and the
   policy API endpoint. Compare it with the previous one to see the new
   policy in the configuration.
4. To undo, select the previous revision and click **Revert**.

## Verification

1. An unencrypted backup opens as an XML file whose first element is the
   configuration; an encrypted one is text that only a restore with the
   password can read.
2. After a restore, **Log & Report > Events** lists the configuration change.
3. **Revisions** lists the restore as the newest revision.

## Limitations

- A restore of single areas does not reboot or reassign interfaces; restore
  *Interfaces* together with the objects that use them.
- Revisions are local to the firewall and are lost with its disk.
- Downloaded security data (signatures, lists, databases) is not part of the
  backup; it is downloaded again by the update scheduler.

## Related guides

- [Firmware and updates](firmware-updates.md)
- [Administrators and admin profiles](administrators.md)
- [High Availability](high-availability.md): configuration synchronisation to
  a second firewall
