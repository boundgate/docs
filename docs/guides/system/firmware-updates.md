# Firmware and updates

**Menus:** System > Firmware & Updates (Overview, Firmware, Access Points,
Security Updates, Update Settings); Help > Report a problem

The firewall updates two kinds of content:

- **Firmware**: the operating system, the product and its plugins. Firmware
  is updated only when an administrator starts it, after a confirmation.
- **Access point firmware**: the OpenWrt release of the access points
  managed by the WiFi controller, on the **Access Points** tab.
- **Security and data updates**: signatures, lists and databases used by the
  security profiles, addresses and reports. They are downloaded by the update
  scheduler, each at its own interval, without interrupting traffic.

## Versions

Boundgate versions are numbered by their build date and time (UTC), for
example `2026.12.052214`. Firmware updates install **Mature** releases: builds
that are marked ready for general use. A Mature release shows as
`2026.12.052214M` on the Firmware tab, the Overview and the dashboard; the
`M` is part of the displayed version only. Security updates of the
underlying platform are released as Mature as soon as their tests have
passed.

## Overview


The **Overview** tab summarises both:

| Tile | Content |
|---|---|
| Firmware | Installed version, the result of the last update check (*Up to date*, *n update(s) available*, *Upgrade to x available*, *Reboot required*), build, operating system, architecture, last check and the number of installed plugins. **Check for updates** and **Firmware details** lead to the Firmware tab. |
| Security Updates | Number of items, how many are up to date, need attention, failed or are not in use; the time of the last full update, the next scheduled update and the schedule. |
| Access points | Shown when the WiFi controller manages access points: how many have an OpenWrt update, **Upgrade all** and a link to the Access Points tab. |
| Needs attention | The items whose last update failed or whose data is outdated, with the message. |

**Update all now** downloads every signature, list and database at once.
**More update actions** offers *Update failed and outdated items* and *Check
for firmware updates*. Update all never updates the firmware.

## Firmware

The **Firmware** tab has three views.

### Updates

Shows the installed version and, after **Check for updates**, the available
updates: packages with their current and new version, or a major upgrade to
a new release. **Release notes** shows the notes of the available and earlier
versions.

To update the firmware:

1. Click **Check for updates**.
2. Review the package list and the release notes.
3. Download a configuration backup when offered (**Download configuration
   backup**); see [Backup and restore](backup-restore.md).
4. Click **Update firmware** (or **Upgrade to** a new release) and confirm.
   The dialog says whether the firewall reboots: package updates restart
   services, and connections may drop for a moment; updates of the operating
   system and major upgrades reboot the firewall, a major upgrade several
   times.
5. Stay on the page while the update runs. The progress log is shown, and the
   page reconnects after the reboot.

**Last firmware action** shows the log of the previous update. **Run audit**
checks the installation: *Health* (package integrity), *Connectivity*
(reachability of the update servers), *Security* (known vulnerabilities of
installed packages) and *Cleanup*.

### Plugins

Lists the optional plugins with their version, size and description. **Install**
and **Remove** add or remove a plugin after a confirmation. When the
configuration lists plugins that are not installed (for example after a
restore on new hardware), the page offers **Install missing plugins** or
**Reset plugin configuration**.

### Packages

Lists the installed packages for reference. **Reinstall** reinstalls a package
from the repository, **Lock** keeps a package at its version during updates,
**Unlock** releases it. These actions are meant for troubleshooting.

## Access Points

The **Access Points** tab lists the access points managed by the WiFi
controller with their installed and available OpenWrt release, the status and
the last check. **Check now** checks them at once (otherwise daily),
**Upgrade** upgrades one access point and **Upgrade all** upgrades all with an
available update, one after the other. **Settings** sets the release series and
automatic upgrades in a maintenance window. See
[Updating access point firmware](../wifi-controller/firmware.md).

## Security Updates

The **Security Updates** tab lists every signature set, list and database the
update scheduler keeps current, with its status, version, last and next
update and source; **Update now** updates selected items. The schedule, the
notifications and the keys of sources that need an account are on **Update
Settings > Security & data updates** and **Sources and keys**. Both are
described in [Security updates](../security-profiles/security-updates.md).

## Update Settings


### Firmware

| Field | Description |
|---|---|
| Release type | The release train the firmware follows. |
| Mirror | Server the firmware and plugins are downloaded from. |
| Flavour | Alternative package flavour (cryptographic library). |
| Subscription | Key for a release type that needs one. A stored key is kept when the field is left empty. |
| Reboot | **Always reboot after a successful update**. |
| Repository | **Activate the auxiliary packages repository**. |

Changes take effect with the next update check. Switching the release type or
the mirror needs a firmware update afterwards, which can include a reboot.

## Report a problem

**Help > Report a problem** (the question mark in the header) prepares a
problem report. When the firewall has recorded a software error or a crash,
the page opens with the report filled in and names what was found.

1. Review the **Title** and the **Report**. The report contains the version,
   the system information and the error data. MAC addresses, serial numbers
   and other identifying values are redacted before display; the page lists
   what was redacted.
2. Remove anything else that is confidential and tick **I reviewed this
   report and removed anything confidential**.
3. **Open GitHub issue** opens the project's issue form in your browser with
   the report filled in; you sign in there and submit it. **Copy report** and
   **Download report** keep it for attaching to an issue. The downloaded file
   also contains the hardware messages.
4. **Dismiss** deletes the recorded error data once the problem is reported.

The firewall itself sends nothing. Security vulnerabilities are not reported
in the issue form: the page links to the private security advisory form.

## Verification

1. **Overview**: the Firmware tile shows *Up to date* after a check; the
   Security Updates tile shows no items that need attention.
2. **Security Updates**: **Last update** of the items in use is recent and
   **Next update** is set.
3. The version in the user menu (header) shows the new version after a
   firmware update.

## Limitations

- Firmware updates of the firewall are never started by the scheduler.
  Access point upgrades run on a schedule only when a maintenance window is
  set.
- Plugins and packages are installed from the configured mirror only.

## Related guides

- [Backup and restore](backup-restore.md)
- Security updates
- [Certificates](certificates/index.md)
