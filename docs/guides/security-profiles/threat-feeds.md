# Threat Feeds

**Menu:** Policy & Objects > Threat Feeds

A threat feed is a list of IP addresses and networks with a bad reputation:
botnet command and control servers, networks run by criminals, sources of
recent attacks. Boundgate downloads each enabled feed on a schedule and
publishes it as an address object. You decide what happens to the listed
addresses by using that object in a policy: typically a **DENY** Local-In
policy that keeps the listed sources away from the firewall itself, or a
**DENY** firewall policy that stops internal clients from reaching listed
destinations.

A feed on its own blocks nothing. It only takes effect where a policy uses
its address object.

## Concepts

### Feeds and address objects

Every enabled feed becomes an address object named `pol_rep_` followed by
the feed name, for example `pol_rep_spamhaus_drop`. The object appears in the
address pickers of firewall policies, Local-In policies and Central SNAT
rules with the feed's description as its friendly name, so you select it like
any other address. It is managed automatically: you do not edit it under
**Policy & Objects > Addresses**, and it changes whenever the feed is
downloaded again. Firewall policies that use it do not need to be applied
again after an update; the new addresses take effect as soon as the download
is loaded.

When you disable a feed, its address object is removed. If a policy still
uses it, the object stays but is emptied, so the policy keeps loading and
simply stops matching. A feed whose object is in use can not be deleted or
renamed; the error message names the policies that use it.

### Catalogue feeds and custom feeds

The list contains a catalogue of well-known public feeds. They are present
on every firewall, disabled until you switch them on, and their download
address and format are fixed: when a provider moves its list, a software
update brings the new source. Catalogue feeds can be disabled but not
deleted.

| Feed | Address families | Licence (as shown in the feed dialog) |
|---|---|---|
| Spamhaus DROP | IPv4, IPv6 | Free for any use, including commercial, with attribution. At most one download per day. |
| abuse.ch Feodo Tracker (recommended) | IPv4 | CC0 (public domain). Botnet command and control servers; the list is often empty. |
| FireHOL level 1 | IPv4 | Aggregated list, inherits the terms of its sources, including non-commercial ones. |
| FireHOL level 2 | IPv4 | Aggregated list, inherits the terms of its sources, including non-commercial ones. |
| Emerging Threats compromised hosts | IPv4 | Licence not published. |
| CINS Army | IPv4 | Terms of use unclear. |
| DShield top attackers | IPv4 | CC BY-NC-SA: non-commercial use only, attribution required. |

A **custom feed** is any list you can download over HTTP or HTTPS, such as a
list published by a partner, a national CERT or your own security team.

### Licences

The **Licence** column shows at a glance whether a feed may be used
commercially:

| Label | Meaning |
|---|---|
| Commercial use allowed | The provider allows any use. |
| Non-commercial only | The terms forbid commercial use. |
| Terms unclear | The provider publishes no clear terms. |
| Custom | A feed you added; check the provider's terms yourself. |

Feeds that are not free for commercial use stay disabled until you open them
and select **Licence acknowledged**. By doing so you confirm that your use
complies with the provider's terms. The dialog shows the licence text, a link
to the provider's terms and, where it matters, a warning about the content of
the list.

!!! warning "FireHOL level 1 contains private ranges"
    FireHOL level 1 includes private (RFC 1918) and other reserved networks.
    Use it only for traffic arriving from the internet, never as destination
    of outbound policies or for internal networks.

### Update schedule

Each feed has an **Update interval** in days. Values below one are hours:
`0.25` is every 6 hours, `0.04` every hour. The shortest interval is one
hour, the longest 30 days. Some providers limit how often their list may be
downloaded; for those feeds a shorter interval is refused (Spamhaus DROP: once
a day). The download runs on the firewall itself, so the firewall needs
internet access and working DNS.

The state of every feed also appears under **System > Firmware & Updates**
together with the other databases, where you can start a download and change
the schedule. See [Security updates](security-updates.md).

### Table capacity

Feed contents are loaded into the packet filter as address tables. All tables
share one limit for the total number of entries. The bar at the top of the
page shows how much of it is in use; at 70 % it turns amber and a note
recommends raising the firewall's maximum table entries. If the limit is
reached, a large feed may load only partly: the **Entries loaded** column
then shows a red marker with the number of entries that could not be loaded.

## The feed list

![Threat Feeds list with the catalogue feeds and a custom feed](../../assets/screenshots/threat-feeds/feed-list.png)

| Column | Description |
|---|---|
| Enabled | Switch to enable or disable the feed. Enabling a feed that needs a licence acknowledgement is refused until it is acknowledged. |
| Feed | Description of the feed. A warning icon carries the catalogue warning, for example the note about private ranges. |
| Licence | Licence class, see above. |
| Interval | Download interval, for example *every 6 hours* or *every 1 days*. |
| Address object | Name of the managed address object (`pol_rep_<name>`). |
| Entries loaded | Addresses and networks currently in the table and their share of the table limit. *apply to load* means the feed is enabled but not loaded yet. |
| Last update | Time of the last successful download. |
| Ref. | Number of policies and objects that use the address object. Click it to list them. |
| Commands | **Edit**, **Clone** and **Delete**. Catalogue feeds can not be deleted. |

Changes are applied when you save: the address objects are created, emptied
or removed and loaded into the packet filter at once. If that fails, a
banner offers **Retry**.

## Enable a catalogue feed

1. Go to **Policy & Objects > Threat Feeds**.
2. Click the edit button of the feed, for example *Spamhaus DROP*.
3. Read the licence information at the top of the dialog.
4. For feeds marked *Non-commercial only* or *Terms unclear*, select
   **Licence acknowledged** if your use complies with the terms.
5. Optionally change **Update interval (days)**.
6. Select **Enabled** and click **Save**.

The first download starts in the background. The **Entries loaded** and
**Last update** columns fill in once it has finished.

For catalogue feeds, **Name**, **URL**, **Format** and **Path expression**
are shown read-only.

![The catalogue feed DShield top attackers with its licence terms](../../assets/screenshots/threat-feeds/feed-edit-catalogue.png)

## Add a custom feed

1. Go to **Policy & Objects > Threat Feeds** and click **+** below the list.
2. Enter a **Name** and a **Description**.
3. Add one or more download addresses under **URL**, one per row.
4. Choose the **Format**. For JSON feeds enter the **Path expression**.
5. Set the **Update interval (days)**.
6. Select **Enabled** and click **Save**.

![Editing the custom feed demo_attackers](../../assets/screenshots/threat-feeds/feed-edit-custom.png)

### Feed settings

| Field | Description |
|---|---|
| Enabled | Download the feed and publish it as address object. Disabling removes the object, or empties it while policies still use it. |
| Name | Up to 23 lowercase letters, digits and underscores, starting with a letter or digit. The address object is called `pol_rep_` followed by this name. Fixed for catalogue feeds; a custom feed in use can not be renamed. |
| Description | Friendly name shown in the list and in the address pickers of policies. |
| URL | Up to eight `http://` or `https://` addresses, one per row, for example a separate IPv4 and IPv6 list of the same provider. All lists are merged into one object. |
| Format | **Plain text (one address or network per line)**: the first word on each line is used; lines starting with `#` or `//` are ignored. **JSON (path expression)**: the addresses are selected from a JSON document. |
| Path expression | JSON only: a jq expression that selects the addresses, for example `.cidr` when each line is an object with a `cidr` key, or `.[].ip` for an array of objects. |
| Update interval (days) | Download interval between 0.04 (one hour) and 30 days. Respect the download limits of the provider. |
| Licence acknowledged | Shown for catalogue feeds that are not free for commercial use. Required before such a feed can be enabled. |

## Use a feed in a policy

A feed is used like any address object.

### Keep listed sources away from the firewall

1. Go to **Policy & Objects > Local-In Policy** and create a policy.
2. Set **Action** to **DENY**.
3. As **Source**, select the feed's address object, for example *Known
   attackers (demo list)*.
4. Leave **Destination** at *This firewall* and the service empty (all).
5. Switch on logging and save. Local-In changes are applied with a rollback
   timer: confirm them within the time shown.

Local-In policies are evaluated from the top. If an earlier ACCEPT policy
exempts your management addresses, a feed that happens to list one of them
can never cut your management access. See [Local-In Policy](../local-in-policy.md).

### Stop clients from reaching listed destinations

1. Go to **Policy & Objects > Firewall Policy** and create a policy above
   the policies that allow internet access.
2. Set the incoming interface to the internal networks and the outgoing
   interface to the internet (for example the *SD-WAN* zone).
3. Select the feed's address object as **Destination**.
4. Set **Action** to **DENY**, switch on **Log Violation Traffic** and save.

### Block listed sources on published servers

For a server published with a virtual IP, place a DENY firewall policy with
the feed as **Source** above the policy that allows access to the server.

## Example: the demo feed

The demo configuration used for the screenshots has no internet connection,
so the catalogue feeds stay empty there. It uses a custom feed instead:

| Setting | Value |
|---|---|
| Name | `demo_attackers` |
| Description | Known attackers (demo list) |
| URL | `http://203.0.113.80/feeds/known-attackers.txt` |
| Format | Plain text |
| Update interval (days) | 0.04 (every hour) |

The list holds `203.0.113.192/28` and `203.0.113.208/29`. A Local-In policy
*Block known attackers* with **Source** *Known attackers (demo list)*,
**Destination** *This firewall*, **Action** DENY and logging on drops every
connection attempt from these networks to the firewall's WAN addresses,
whatever the service. Each dropped attempt is recorded as a security event.

![Log & Report > Security with the events of the demo feed](../../assets/screenshots/threat-feeds/feed-events.png)

## Verification

- **Feed list:** **Entries loaded** shows a number and **Last update** a
  recent time. *apply to load* or an empty count after a few minutes points
  to a failed download; check the feed under **System > Firmware & Updates**,
  which shows the last error.
- **Ref. column:** a feed with *0* references blocks nothing. Click the
  number to see which policies use it.
- **Diagnostics:** **Security Profiles > Diagnostics** looks up an address and
  shows in its *Threat feeds and reputation* card which feeds list it and
  which firewall policies use those feeds. See [Diagnostics](diagnostics.md).
- **Log & Report > Security:** connections dropped by a Local-In DENY policy
  with a feed are recorded as security events of the engine *Threat feed*,
  naming the feed, the remote address and the policy.
- **Log & Report > Forward Traffic:** connections dropped by a firewall
  policy with a feed appear as denied sessions of that policy. The details of
  a session list the feeds that contain its addresses.
- **Dashboard > Security:** the *Threat feed denials* tile counts the
  connections denied by policies that use a feed, and the *Threat Feeds*
  widget breaks them down per feed with the policies involved. *No policy
  uses a threat feed* means no policy references any feed.

## Limitations

- A feed blocks only where a policy uses it.
- Feeds hold addresses and networks only. Host names and URLs in a feed are
  ignored; use the [DNS Filter](dns-filter.md) or the
  [Web Filter](web-filter.md) for those.
- Existing connections are not ended when an address is added to a feed;
  only new connections are checked.
- The content of a feed is the provider's responsibility. Lists that include
  dynamic or shared addresses can block legitimate peers; exempt important
  partners with an ACCEPT policy above the DENY policy.
- All feeds share the packet filter's table limit with the other address
  tables of the firewall.

## Related topics

- [Local-In Policy](../local-in-policy.md)
- [Firewall Policy](../firewall-policy.md)
- [Scan protection](scan-protection.md)
- [Geo Blocking](geo-blocking.md)
- [Internet Service Database](internet-service-database.md)
- [Security updates](security-updates.md)
