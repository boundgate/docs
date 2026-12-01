# Security Updates

**Menu:** System > Firmware & Updates

The security profiles depend on data that changes every day: IPS
signatures, virus signatures, web categories, DNS block lists, threat
feeds, country ranges and the address ranges of internet services. The
firewall downloads this data itself and keeps it current with one update
scheduler. **System > Firmware & Updates** shows the state of every item,
lets you update items on request and sets the schedule and the keys of the
sources that need an account.

Firmware updates are handled on the same page but are separate: they are
never installed by the scheduler or by **Update all now**, only after your
confirmation on the **Firmware** tab (see
[Firmware and updates](../system/firmware-updates.md)).

## Concepts

### Items

Each signature set, list or database is an *item*. Items are grouped in
four categories:

| Category | Items |
|---|---|
| Security services | AntiVirus database, IPS signatures, Application signatures, Web filter categories, DNS filter block lists, one item per [threat feed](threat-feeds.md) |
| Network data | GeoIP database, IP information database, City level locations, Internet Service Database, ASN database |
| Objects | URL table addresses, FQDN addresses, Bogon networks |
| System | Firmware and packages, ACME certificates (Let's Encrypt) |

An item whose module is not installed is shown as **Not installed**; an item
that no configuration uses (for example the AntiVirus database while no
profile needs the antivirus engine and the hash feed is off) is shown as
**Not in use** and is not downloaded.

### Who updates an item

| Updated by | Meaning |
|---|---|
| This page (update scheduler) | The scheduler downloads the item at its interval. Most security items work this way. |
| System (built-in job) | The item has its own system job (URL table and FQDN addresses, GeoIP database, bogon networks). Its interval is shown here and set per item where possible. |
| On request only | Updated only when you start it (firmware). |
| Not updated, information only | Shown for its status, nothing to download. |

### Schedule

The scheduler runs once an hour and queues every item that is due. The
interval of an item is taken from, in this order:

1. the item's own interval, set in its details on this page;
2. the interval setting of its module, where the module has one (for
   example the update interval of the web categories);
3. the global schedule under **Update Settings**.

With the global schedule on **Automatic**, every item uses its recommended
interval: the antivirus signatures every 4 hours, IPS and application
signatures daily, internet services hourly. **Every** sets a fixed number of
hours; **Daily** and **Weekly** run items at a fixed time, while items with
a shorter interval of their own keep it.

### Status

| Status | Meaning |
|---|---|
| Up to date | The last update succeeded and the data is current. |
| Outdated | The data is older than expected for the item. |
| Failed | The last update failed. The details explain why. |
| Attention | The item works but has a warning, for example a source without a key. |
| Updating / Queued | An update is running or waiting. |
| Valid until / Expires / Expired | Certificates: their validity instead of a download state. |
| Not in use / Not installed | Not used by the configuration, or the module is missing. |

When a download fails, the data of the last successful update stays in use.
The details translate the error into a plain cause, such as a name that
cannot be resolved, a refused or timed-out connection, a rejected key, a
rate limit of the source, or a block by the firewall's own
[Local-In Policy](../local-in-policy.md) or Geo Blocking, with a link to the
setting concerned.

### Licences

Every item names its provider, download address and licence. Sources that
may not be used commercially are marked **non-commercial**; such rule sets
and lists are opt-in and only used when a profile selects them explicitly.
Some sources, such as the hash feed of the AntiVirus database, the GeoIP
database and the city locations, need a free account with the provider;
their keys are entered under **Update Settings**. Check the terms of each
source for your use.

## Overview tab

![Security Updates card of the Overview tab](../../assets/screenshots/security-updates/updates-overview.png)

The **Overview** tab shows two cards and a list:

- **Firmware:** the installed version, build, operating system, last check
  and number of installed plugins, with **Check for updates** and
  **Firmware details**.
- **Security Updates:** a chart of the items in use by state (**Up to date**,
  **Needs attention**, **Failed**, **Not in use**), the time of the last
  full update, the next update and the schedule, with **Update all now** and
  **All updates**.
- **Needs attention:** every item whose last update failed or whose data is
  outdated, with its message and a button that opens its details. A
  pending firmware update or a failed firmware check is listed here too.

## Security Updates tab

![Security Updates tab with the items by category](../../assets/screenshots/security-updates/updates-list.png)

Four tiles at the top summarise **Security services** and **Data feeds**
(items up to date out of those in use), **Needs attention** (click to filter
the list) and **Last full update** with the next scheduled run.

The filter buttons **All**, **In use** and **Needs attention** narrow the
list. **By category** groups the items, **All** shows a flat list.

| Column | Description |
|---|---|
| Name | The item. Greyed out when it is not in use. |
| Status | State as described above. Hover for the last message. |
| Version | Version of the data, where the source has one. |
| Content date | Date of the data itself. |
| Entries | Number of signatures, domains, ranges or hashes. |
| Last check | Last time the source was checked (hidden by default). |
| Last update | Last successful update. |
| Next update | Next scheduled update. |
| Schedule | Interval and who updates the item. |
| Source | Provider, a link to the terms and the **non-commercial** marker. |
| Size | Size on disk (hidden by default). |

The side panel shows the next update, **Update all now** with a menu for
**Update failed and outdated items** and **Check for firmware updates**,
the schedule with a link to change it, the download proxy in use and links
to related pages.

### Update items now

1. Go to **System > Firmware & Updates** and open **Security Updates**.
2. Select one or more items and click **Update now**, or right-click an item
   and choose **Update now**. To update everything, click **Update all now**.
3. The side panel shows the progress and the result. Updates run in the
   background; you can leave the page.

**Update all now** covers signatures, lists and databases only, never the
firmware.

### Read and change the details of an item

1. Double-click an item, or select it and click **Details**.
2. The panel shows:
    - **Status:** version, content date, entries, last check, last update,
      size and item-specific values such as the number of rule sets;
    - **Automatic updates:** the switch for scheduled updates of this item,
      its **Interval** (**Use the global schedule** or a fixed interval from
      every hour to weekly), the resulting schedule, the next update and who
      updates it;
    - **Source and licence:** provider, download address, licence or terms
      and the required attribution;
    - **Contents:** the parts of the item, for example each IPS rule set with
      its group, source, licence, opt-in marker and number of rules, or each
      DNS block list;
    - **Recent updates:** time, result, how the update was started, duration
      and message of the last runs.
3. Change the switch or the interval; the change is saved immediately.
4. Use **Update now** in the panel footer, or the button that opens the
   item's own settings page.

![Details of the IPS signatures](../../assets/screenshots/security-updates/updates-details.png)

The context menu of an item also offers **Turn automatic updates on** or
**off** and a link to the page where the item is used.

## Configure the update schedule

1. Go to **System > Firmware & Updates** and open **Update Settings**.
2. Under **Security & data updates**, set the schedule and notifications.
3. Click **Apply**.

![Update Settings tab](../../assets/screenshots/security-updates/updates-settings.png)

| Field | Description |
|---|---|
| Scheduled updates | **On** (default): items are updated by the schedule. **Off**: only manual updates run. |
| Automatic / Every / Daily / Weekly | **Automatic** (default): each item at its recommended interval. **Every**: items without an interval of their own every 1 to 24 hours (default 6). **Daily**: once a day at the set time (default 03:30). **Weekly**: once a week on the set day and time. |
| Notifications | **Show failed and outdated updates in the notifications**: the bell in the header lists the items whose last update failed or whose data is outdated. On by default. |
| Download proxy | Read only. Shows the proxy the downloads use, if one is configured in the system environment, otherwise **Direct (no proxy)**. |

The **Schedule per item** panel next to the settings lists every installed
item with its effective schedule. Click an item to open its details and
change its own interval there. Items with a built-in system job keep that
job; their interval is also set in the details.

## Configure the sources and keys

Sources that need an account or a choice of provider are set under
**Sources and keys** on the same tab. Each source shows its state and a
**Schedule** selector (**Use the global schedule** or a fixed interval).
Keys and tokens are stored in the configuration and never shown again;
leave a key field empty to keep the stored key, or use the remove option to
delete it. A new key is used right after **Apply**.

### GeoIP database

Country ranges for Geography addresses and [Geo Blocking](geo-blocking.md).

| Field | Description |
|---|---|
| Database source | **None (Geography addresses stay empty)**, **ipinfo Lite (free, token)**, **MaxMind GeoLite2 Country (free, licence key)** or **Custom URL**. With ipinfo, the same data also feeds the IP information database of Log & Report. |
| Access token | For ipinfo and MaxMind: the token or licence key of your account. |
| Download URL | For **Custom URL**: a GeoLite2 Country CSV ZIP file or a gzip-compressed ipinfo CSV file with network and country code columns. |

### City level locations

Approximate city positions for the VPN Map, in addition to the IP
information database. About 60 MB, downloaded weekly.

| Field | Description |
|---|---|
| MaxMind GeoLite2 City | Switches the city database on. Needs a free MaxMind account. |
| Account ID | The numeric account ID of the MaxMind account. |
| Licence key | A licence key of the account. Empty: the licence key of the MaxMind GeoIP source is used. |

### AntiVirus database

The virus signatures of the antivirus engine and the malware hash list of
the [AntiVirus](antivirus.md) profiles.

| Field | Description |
|---|---|
| MalwareBazaar feed | **Download the hashes of new malware samples**. Adds the SHA-256 hashes of new samples to the hash list. The export needs a free Auth-Key and is provided under the provider's fair use terms; commercial use may need a subscription. |
| Auth-Key | The key from your account with the feed provider. Removing the key also switches the feed off. |
| Keep hashes | 1 to 365 days (default 30). Feed hashes, and learned hashes since their last detection, older than this are removed. At most 250,000 feed and 10,000 learned hashes are kept. |
| Installed | Read only: the versions of the installed virus signatures and the number of built-in, feed and learned hashes. |

### Firmware

The **Firmware** section of the same tab holds the settings of the firmware
updates: **Release type**, **Mirror** (the server the firmware and plugins
are downloaded from), **Flavour**, **Reboot** (**Always reboot after a
successful update**) and **Repository** (an auxiliary package repository).
They take effect with the next update check.

## Firmware tab

The **Firmware** tab has three views. **Updates** shows the installed
version, checks for updates, lists the available package updates with
their release notes and installs them after a confirmation that offers a configuration
backup and states whether the firewall restarts or reboots. **Plugins** lists the installed and
available plugins. **Packages** lists the installed packages, with
reinstall and lock for troubleshooting. Firmware is never updated
automatically.

## Examples

### Turn on the malware hash feed

1. Create a free account with the feed provider and copy its Auth-Key.
2. Go to **System > Firmware & Updates > Update Settings**.
3. Under **AntiVirus database**, switch on **MalwareBazaar feed**, paste the
   key into **Auth-Key** and keep **Keep hashes** at 30 days.
4. Click **Apply**, open **Security Updates** and run **Update now** on
   *AntiVirus database*.
5. The **AntiVirus database** panel on **Security Profiles > AntiVirus** now
   shows the number of feed hashes.

### Update outside office hours

To keep downloads out of working hours, set the global schedule to
**Daily** at 03:30. Items with a shorter interval of their own, such as the
antivirus signatures or the Internet Service Database, keep their interval;
all other items are updated once a night.

### A firewall without internet access

The documentation demo firewall has no internet access. Its **Security
Updates** tab shows the downloaded items as **Failed** or **Outdated**, and
the details name the cause (here, names that cannot be resolved). The
security profiles keep working with the data that is installed. When the
firewall is connected again, **Update failed and outdated items** in the
menu next to **Update all now** brings them up to date.

## Verification

- **Security Updates** tab: every item in use shows **Up to date**, the
  **Needs attention** tile shows 0.
- **Recent updates** in an item's details shows each run with its result
  and message.
- The notification bell lists failed and outdated items while
  **Notifications** is on.
- The pages of the profiles show the data they use: the database line on
  the AntiVirus page, the category database on the Web Filter page and the
  feed state on the Threat Feeds page.

## Limitations

- The firewall downloads all data itself; sources without an open licence
  are fetched from the provider by each firewall and never bundled with the
  product.
- Sources that need an account stay unused until their key is entered.
- The download proxy can only be set in the system environment, not on this
  page.
- Firmware is never updated by the scheduler or by **Update all now**.

## Related guides

- [Security Profiles](index.md)
- [AntiVirus](antivirus.md)
- [Threat Feeds](threat-feeds.md)
- [Geo Blocking](geo-blocking.md)
- [Internet Service Database](internet-service-database.md)
- [Firmware and updates](../system/firmware-updates.md)
