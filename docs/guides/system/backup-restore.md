# Backup and restore

**Menu:** User menu > Configuration > Backup, Restore and Revisions

Backup & Restore and Revisions have no entry in the sidebar. They are
opened from the user menu: click your user name at the top right of the
page and choose **Configuration**, then **Backup**, **Restore** or
**Revisions**. **Backup** and **Restore** open the tabs of the same page,
**Backup & Restore**.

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
revisions kept is set under **Revision settings** on the Revisions page. Revisions stay on the firewall: a
failed disk or a factory reset removes them, so download backups as well.

### What a backup contains

The backup file contains the complete configuration, including password
hashes, private keys of certificates, pre-shared keys and API key hashes.
Encrypt the file or store it as securely as the firewall itself. Optionally it
also contains the history data of the monitoring graphs (RRD data).

Logs, the traffic log database and downloaded security data are not part of
the configuration; the firewall downloads the security data again after a
restore.

## Download a backup

1. Open the user menu and choose **Configuration > Backup**.
2. Under **Backup System Configuration**, choose the options:

   | Field | Description |
   |---|---|
   | Encryption | Encrypts the file with a **Password** (AES-256), entered twice in **Password** and **Confirm password**. The password is needed to restore the file; it cannot be recovered. |
   | Include monitoring graph data | Adds the history of the system monitoring graphs (RRD data). The file gets larger. |

3. Click **Download**. The file name contains the host name and the time.

The firmware update dialog also offers a backup download before an update;
see [Firmware and updates](firmware-updates.md#updates).

### Remote Backup

When a backup provider package is installed, the **Remote Backup** tab
holds its settings, for example the destination and the schedule.
**Save and test** saves them and runs a backup; the page reports how many
files the destination holds.

## Restore a backup

Restoring replaces configuration on the running firewall. Plan a maintenance
window: services restart, and after a restore of the whole configuration the
firewall should be rebooted.

1. Open the user menu and choose **Configuration > Restore**.
2. Under **Restore System Configuration**, choose the **File** with
   **Upload**. For an encrypted file, enter its **Password**.
3. Choose what to restore: **Whole configuration** (recommended) or
   **Selected areas**, then pick the **Areas**, for example *Firewall
   Policies*, *Certificates and Authorities* or *IPsec*. Only these parts of
   the file replace the current configuration; objects they refer to
   (interfaces, addresses, certificates) are not restored with them.
4. Choose the options:

   | Field | Description |
   |---|---|
   | Keep console settings | Keeps this firewall's console settings (serial or video console, speed) instead of the ones in the file. Useful when the file comes from other hardware. |
   | Clear revision history | Removes the configuration revisions of this firewall after the restore. |
   | Reboot after restore | Restarts the firewall so every service runs with the restored configuration. |

5. Click **Restore** and confirm.

When the interfaces of the file do not match the ports of this firewall, the
page says so: assign them on **Network > Interfaces** before rebooting.
Plugins listed in the configuration but missing on the new firewall are
offered for installation on
[Firmware & Updates > Firmware > Plugins](firmware-updates.md#plugins).

## Compare and undo changes (Revisions)

Open the user menu and choose **Configuration > Revisions**. The list shows
the **Running configuration** at the top and the earlier revisions with
**Revision** number, **Date**, **Administrator** (with the address),
**Description** (the page or API endpoint that made the change) and
**Size**.

| Button | Action |
|---|---|
| Details | The changes made by the selected revision, compared with the revision before it. |
| Diff | Compares two selected revisions, or one revision with the running configuration; removed lines in red, added lines in green. |
| Revert | Makes the selected revision the running configuration. **Reboot now to apply it to every service** is ticked by default. |
| Download | Saves the selected revision as a file. |
| Delete | Removes the selected revisions from the history. |

Reverting restores the whole configuration of that revision; changes made
after it are undone. The configuration that was running stays available as
a revision, so the revert can be undone the same way.

The gear button of the list opens **Revision settings**: **Revisions kept**
is the number of earlier configurations kept on the firewall (the oldest
are removed first), and **Disk space used** shows the space they take.

## Factory reset

The **Factory reset** box at the bottom of the **Restore** tab returns the
firewall to its factory settings and restarts it. A reset cannot be undone:
download a backup first, with **Download backup** in the box or on the
**Backup** tab.

| Mode | Result |
|---|---|
| Reset everything | The firewall restarts with the factory configuration, as after a new installation: the LAN interface has the factory LAN address with the DHCP server on, WAN gets its address by DHCP, other interfaces are unassigned. Sign in as `root` with the password `boundgate`; the [setup wizard](../../getting-started/setup-wizard.md) opens on the first sign-in. All policies, objects, users and administrators, VPNs, certificates, configuration revisions and logs are erased. |
| Reset but keep network access | The firewall keeps what it needs to stay reachable and resets everything else. Kept: interfaces with their addresses, VLAN, aggregate and bridge devices, virtual IP addresses, static routes and gateways, the host name and DNS servers, local administrators (passwords, SSH keys, API keys, admin profiles, trusted hosts), the web GUI and SSH settings with the GUI certificate, the Administrative Access of each interface, Local-In policies with the address objects they use, and the lockout settings. Reset: firewall policies, other objects, users, VPNs and their tunnel interfaces, SD-WAN, DHCP, security profiles, other certificates and remote administrators. The new configuration replaces the revisions; the setup wizard is not shown again. |

After **Reset but keep network access** the firewall has no firewall
policies: traffic through it is denied by the Implicit Deny until new
[firewall policies](../firewall-policy.md) accept it. Management access
keeps working over the kept interfaces.

1. Open the user menu and choose **Configuration > Restore**.
2. In the **Factory reset** box, click **Download backup** and keep the file.
3. Choose **Reset everything** or **Reset but keep network access** and
   click **Factory reset**.
4. The confirmation names what happens. Type the host name of the firewall
   and click **Reset and restart**.

With **Reset but keep network access** the page reloads once the firewall is
back. After **Reset everything**, connect a computer to the LAN port and open
`https://` followed by the LAN address shown in the box and on the console.

The reset is available to administrators with the **super_admin** profile,
also through the API (`POST /api/policy_config/backup/factory_reset` with
`mode` set to `full` or `keep` and `hostname` set to the host name of the
firewall). **Log & Report > Events** lists the reset as a system event with
the administrator and address; **Reset everything** also erases the logs.

## Example

Before changing the policies of the demo firewall:

1. Download a backup with **Encrypt this configuration file** and a password.
2. Make the change, for example a new firewall policy.
3. Open **Revisions**: the latest entry names your user, your address and the
   policy API endpoint. Select it and click **Details** to see the new
   policy in the configuration.
4. To undo, select the previous revision and click **Revert**.

## Verification

1. An unencrypted backup opens as an XML file whose first element is the
   configuration; an encrypted one is text that only a restore with the
   password can read.
2. After a restore, **Log & Report > Events** lists the configuration change.
3. **Revisions** lists the restore as the newest revision.
4. After **Reset but keep network access**, the firewall answers on the same
   addresses, **Revisions** holds one revision and the policy list is empty.

## Limitations

- A restore of selected areas does not reassign interfaces; restore
  *Interfaces* together with the objects that use them.
- Revisions are local to the firewall and are lost with its disk.
- Downloaded security data (signatures, lists, databases) is not part of the
  backup; it is downloaded again by the update scheduler.

## Related guides

- [Firmware and updates](firmware-updates.md)
- [Administrators and admin profiles](administrators.md)
