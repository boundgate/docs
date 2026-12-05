# Intrusion Prevention

**Menu:** Security Profiles > Intrusion Prevention

An intrusion prevention (IPS) profile checks the traffic of a firewall policy
against a set of attack signatures while it passes. Signatures describe
exploits, malware downloads, command and control traffic, scans and other
patterns that indicate an attack. When a signature matches, the profile
decides whether the connection is blocked, reset or only recorded.

IPS profiles are attached to ACCEPT policies in
[Firewall Policy](../firewall-policy.md). They work with both inspection
modes: in a flow-based policy the packets are inspected as they pass; in a
proxy-based policy the same inspection also covers the proxy's own
connections and, with full SSL inspection, the decrypted web traffic.

## Concepts

### Signatures, categories and severities

The firewall downloads its signatures from public sources and groups them
into categories, for example *Exploit*, *Web client*, *Phishing*,
*Attack response* or *Botnet C&C servers*. The profile editor shows the
categories in three groups:

| Group | Content |
|---|---|
| Threats and vulnerabilities | Exploits, malware, phishing, web attacks, scans, policy and informational signatures. |
| Botnet and malware infrastructure | Known command and control servers and malicious certificates. |
| IP reputation | Address lists of hosts with a poor reputation, such as the Spamhaus DROP networks. |

Each signature carries a severity set by its publisher: **Critical**,
**Major**, **Minor** or **Info**. Signatures without a severity are shown as
**Unrated**. Some signatures are disabled by their publisher because they are
noisy or only useful for investigations; a profile can still enable them
individually.

### How a profile selects signatures

A profile does not list signatures one by one. It holds an ordered list of
**signature filters**. A filter selects signatures by category and severity
and gives them an action. For every signature the profile decides as
follows:

1. If the signature is listed under **Individual signatures**, that action
   applies.
2. If it belongs to a botnet category and **Botnet C&C** is not disabled,
   the botnet setting applies.
3. Otherwise the filters are checked from the top. The first filter whose
   categories and severities include the signature decides its action.
4. A signature that matches no filter is not inspected.

Filters only select signatures that are enabled by their publisher.
Disabled signatures are used only when they are added under **Individual
signatures**.

### Actions

| Action | Effect |
|---|---|
| Block | Drops the packet and the rest of the connection. The client sees a timeout. |
| Reset | Drops the connection and sends a TCP reset to the client, so the application fails at once. Non-TCP traffic is dropped. |
| Monitor | Lets the traffic pass and records a security event. |
| Default | Uses the action the signature publisher recommends, which is usually Monitor. |
| Allow | The selected signatures are not inspected. Use it to exclude categories from a later, broader filter. |

IPS blocks traffic at packet level, so a blocked web page shows a connection
error in the browser rather than a block page. In a proxy-based policy with
full SSL inspection, a web request blocked by the IPS gets a block page from
the proxy.

### Inspection instances

Inspection runs in separate engine processes called **inspection
instances**. The firewall starts one instance for every combination of
flow-based profiles that policies use together: the IPS profile, the
SSL/SSH inspection profile (certificate inspection), the application control
profile and the
flow-based web filter, AntiVirus and File Filter profiles of the same policy.
Two policies with the same combination share an instance; a policy with a
different combination gets its own.

Each instance needs its own memory, typically a few hundred megabytes
depending on the number of signatures. Before an instance starts, the
firewall checks that enough memory remains free (it keeps a reserve of about
400 MB for the system). If not, the instance is not started and the
**Status** column shows **Not enough memory**; the firewall retries
automatically with increasing intervals of up to one hour. Keep the number of
different profile combinations small on devices with little memory, and
prefer one profile per kind of traffic over many similar ones.

All IPS profiles use the same downloaded signature set. A profile decides
which of these signatures are used and how a match is handled; it cannot use
signatures from a different source than another profile.

### When an instance is unavailable

While an instance is starting, reloading after a signature update, stopped
or out of memory, the policies that use it cannot be inspected. The profile
setting **When the inspection is unavailable** decides what happens to their
traffic:

- **Pass traffic (fail open):** the traffic passes uninspected (default).
- **Block traffic (fail closed):** the traffic is dropped until the instance
  runs again.

If any profile of an instance is set to fail closed, the whole instance is
fail closed. Traffic to the firewall itself (web interface, SSH, DNS) is
never sent to an inspection instance, so a stopped instance cannot lock out
the administrator.

### Signature sources and licences

| Source | Content | Licence |
|---|---|---|
| Emerging Threats Open | The main signature set: exploits, malware, policy, scans and many more categories. | GPLv2 / BSD, commercial use permitted |
| abuse.ch Feodo Tracker | Botnet command and control servers. | CC0 |
| abuse.ch SSL Certificate Blacklist | Certificates of malware and botnet servers. | CC0 |

A few categories inside the Emerging Threats Open download carry data under
other terms: the *DShield top attackers* list is licensed for non-commercial
use only, and the *Known compromised hosts* list states no licence. These
categories are **opt-in**: a filter for *All categories* leaves them out.
They are used only when a filter names them explicitly, and the editor marks
them with a note.

Signatures are downloaded and updated by the firewall itself; see
[Security updates](security-updates.md) for the schedule and the update
status.

## The Intrusion Prevention page

![IPS profiles with the signature, instance and memory summary](../../assets/screenshots/intrusion-prevention/profile-list.png)

The page has three tabs.

**IPS Profiles** lists the profiles. Above the list, three cards show:

| Card | Description |
|---|---|
| Signatures | Number of downloaded signatures, ruleset version and the time of the last update. **Update now** starts a download. |
| Inspection instances running | Running instances out of the configured ones. |
| Memory used by the inspection | Memory of all instances, and the free memory of the firewall. |

| Column | Description |
|---|---|
| Name | Profile name. |
| Signature filters | The filters in order, as action, severities and number of categories, plus the number of individual signatures. |
| Botnet C&C | The botnet setting. |
| Status | State of the instance that runs the profile (**Running**, **Starting**, **Stopped**, **Failed**, **Not enough memory**) with its port and memory, or *Not used by a policy*. |
| If unavailable | Fail open or fail closed. |
| Comments | Description. |
| Ref. | Number of firewall policies that use the profile. Click it to list them. |

**Inspection Instances** shows every instance: its port, the profiles it
runs, the policies that use it, its state, memory, number of signatures and
what happens to the traffic right now (**Inspected**, **Passes uninspected
(fail open)** or **Blocked (fail closed)**). **Restart** restarts an
instance.

**Events** shows the most recent blocked and monitored connections of all
instances.

### Predefined profiles

| Profile | Content |
|---|---|
| default | Critical and major signatures of all categories are blocked; noisy categories (informational, policy, hunting, games, chat, peer-to-peer, user agents and similar) are excluded. |
| high_security | Like *default*, and minor signatures are blocked as well. |
| protect_client | Critical and major signatures of the client categories are blocked: malware, mobile malware, exploit kits, phishing, web client, coin miners, adware, attack responses, ActiveX, worms and current events. |
| protect_server | Critical and major signatures of the server categories are blocked: web server and web application attacks, exploits, SQL injection, scans, denial of service, shellcode, attack responses, RPC, NetBIOS, SMTP, FTP and Telnet. |

Nothing runs until a policy uses a profile. Predefined profiles can be
edited and cloned like your own.

## Create an IPS profile

1. Go to **Security Profiles > Intrusion Prevention** and click **Create
   New**. To start from an existing profile, select it and choose **Clone**.
2. Enter a **Name** and, optionally, **Comments**.
3. Under **IPS Signatures and Filters**, add signature filters with **Create
   New** (see below). Order them with the arrow buttons: the first matching
   filter wins.
4. Optionally add **Individual signatures**.
5. Set **Check outbound connections against known botnet servers** and, under
   **Advanced**, **When the inspection is unavailable**.
6. Click **Save**.
7. Attach the profile to a policy: open the policy in **Policy & Objects >
   Firewall Policy**, switch on **IPS** under **Security Profiles** and
   select the profile.

![Editing the IPS profile Office](../../assets/screenshots/intrusion-prevention/profile-edit.png)

| Field | Description |
|---|---|
| Name | Up to 35 letters, digits, dots, dashes and underscores; unique. |
| Comments | Free text shown in the list. |
| Signature filters | Ordered list of filters, each with categories, severities and an action. The **Signatures** column shows how many signatures each filter selects, not counting those already selected by a filter above it. A profile without filters only inspects its individual signatures and the botnet lists. |
| Individual signatures | Signature IDs with their own action. They are evaluated before the filters and also enable signatures that are disabled by default. |
| Check outbound connections against known botnet servers | **Disable**, **Monitor** or **Block** (default) connections to known botnet command and control servers, independent of the filters. |
| When the inspection is unavailable | **Pass traffic (fail open)** (default) or **Block traffic (fail closed)**. |

The right-hand pane shows the estimated number of inspected signatures and
the estimated memory per inspection instance, a short description of the
profile type, the signature sources and the policies that use the profile.
**API Preview** shows the request that **Save** sends.

### Add a signature filter

Click **Create New** above the filter list, or double-click a filter to
edit it. The filter editor opens on the right.

![Editing a signature filter](../../assets/screenshots/intrusion-prevention/filter-dialog.png)

| Field | Description |
|---|---|
| Severity | **Critical**, **Major**, **Minor**, **Info** and **Unrated**. Select none for all severities. |
| Action | **Block**, **Reset**, **Monitor**, **Default** or **Allow**. |
| Categories | The categories in their three groups, each with its source and number of signatures. **All categories** selects every category except the opt-in ones. **Search categories** narrows the table. Opt-in categories show their licence. |

Below the table, the editor shows about how many signatures the filter
selects (before earlier filters). Click **OK** to keep the filter, then
save the profile.

### Add individual signatures

Click **Add Signatures** under **Individual signatures**. Search by
signature ID (for example `2100498`) or by text (for example `log4j`),
optionally limited to one category. Select the signatures, choose the
**Action** and click **Add selected**. Signatures that are disabled by
default are marked as such. In the table, the action of each signature can be
changed or the signature removed with the cross. A signature ID that is no
longer part of the downloaded set is shown as *Not in the current signature
set*.

## Examples

### Client protection for office users

In the demo configuration, the policy *LAN to Internet* uses the IPS profile
*Office*. It protects the office clients without inspecting signatures that
mostly produce noise:

| # | Categories | Severities | Action |
|---|---|---|---|
| 1 | Exploit, Mobile malware, Exploit kit, Phishing, Web client, Coinminer, Attack response, Current events | Critical, Major | Block |
| 2 | Attack response, Web client | Minor | Monitor |
| 3 | All categories | All severities | Allow |

The last filter makes the intent explicit: everything not selected above is
not inspected. In addition, signature 2100498 (*GPL ATTACK_RESPONSE id check
returned root*, severity Info) is blocked as an individual signature. It
matches web responses that contain the output of the `id` command run as
root, a typical sign of a successful command injection. Botnet C&C is set to
**Block**.

To build the same profile:

1. Create the profile *Office*.
2. Add filter 1 with the eight categories, severities **Critical** and
   **Major**, action **Block**.
3. Add filter 2 with *Attack response* and *Web client*, severity **Minor**,
   action **Monitor**.
4. Add filter 3 with no categories and no severities, action **Allow**.
5. Click **Add Signatures**, search for `2100498`, select it, choose
   **Block** and click **Add selected**.
6. Save, then select the profile under **IPS** in the policy *LAN to
   Internet*.

When a client in the office network receives such a response, the
connection is dropped and **Log & Report > Security** records an event like
*Blocked by IPS 'Office': GPL ATTACK_RESPONSE id check returned root (sid
2100498)*.

### Protecting a published server

For a web server in the DMZ that is published to the internet, clone the
predefined profile *protect_server*, set **When the inspection is
unavailable** to **Block traffic (fail closed)** if the server must never be
reachable without inspection, and attach it to the policy that allows the
inbound traffic (in the demo configuration, *Web server access*). The policy
then uses its own inspection instance, which needs additional memory.

### Investigating before blocking

To introduce IPS on a busy network without interrupting it, create the
filters with the action **Monitor** first. Review the events in **Log &
Report > Security** for some days, add **Allow** filters or individual
signatures for false positives, then change the actions to **Block**.

## Verification

- **Status:** on the **IPS Profiles** tab the profile shows **Running** with
  its port and memory. The **Inspection Instances** tab shows whether the
  traffic of each instance is currently **Inspected**.

  ![Inspection instances: an instance that is restarting passes its traffic uninspected (fail open)](../../assets/screenshots/intrusion-prevention/instances.png)

- **Events:** the **Events** tab lists the latest matches. All IPS events
  are also available in **Log & Report > Security** (view *IPS*) with the
  signature, severity, source, destination, policy and profile; the
  **Security** dashboard counts them per action. See
  [Monitoring & Logs](../../monitoring-logs.md).

  ![Recent IPS events](../../assets/screenshots/intrusion-prevention/events.png)

- **Lookup:** **Security Profiles > Diagnostics** shows which profiles
  apply to a connection; see [Diagnostics](diagnostics.md).
- **Signatures:** the **Signatures** card shows the ruleset version and the
  time of the last update. A profile whose filters select no signatures
  shows *No filters: only individual signatures and botnet C&C are
  inspected*.

## Limitations

- All profiles share one downloaded signature set; the sources cannot be
  chosen per profile.
- Encrypted content (HTTPS, other TLS) is not visible to flow-based
  inspection. Server names and, up to TLS 1.2, certificates are: combine the
  IPS profile with an SSL/SSH inspection profile that uses certificate
  inspection, or use a proxy-based
  policy with full SSL inspection to inspect decrypted web traffic.
- Blocked connections receive no block page, except decrypted web requests
  in a proxy-based policy.
- Each profile combination used by policies runs in its own instance with
  its own memory. An instance that does not fit into the free memory is not
  started.
- Traffic addressed to the firewall itself is not inspected.
- Existing connections keep their inspection state when a profile changes;
  the new settings apply to new connections after the instance has reloaded.

## Related

- [Security Profiles](index.md)
- [SSL/SSH Inspection](ssl-inspection.md)
- [Application Control](application-control.md)
- [Firewall Policy](../firewall-policy.md)
- [Security updates](security-updates.md)
