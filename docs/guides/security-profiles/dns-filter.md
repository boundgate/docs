# DNS Filter

**Menu:** Security Profiles > DNS Filter

A DNS filter profile decides how the firewall's DNS resolver answers the
queries of a group of clients. Names in a blocked category, or on the
profile's own block list, get a blocked answer, so the client cannot reach
the site at all, whatever the protocol. Monitored names are answered
normally and logged. The profile can also enforce safe search on the large
search engines and restricted mode on YouTube.

DNS filtering works for every kind of traffic and needs no decryption, which
makes it a good first layer next to the [Web Filter](web-filter.md). It
only sees queries that reach the firewall's resolver, so this guide also
describes how to keep clients from going around it.

## Concepts

### How a profile reaches its clients

A profile filters nothing until it is assigned to clients. There are three
ways, and a client can be covered by several of them at once:

| Assignment | Clients | Where it is set |
|---|---|---|
| Firewall policy | The **Source** addresses of an ACCEPT policy with a DNS filter profile. | **Security Profiles** section of the policy (**DNS Filter** toggle). |
| DNS service of an interface | Every client whose queries arrive on that interface (its connected IPv4 and IPv6 networks). | **Network > DNS Servers**, field **DNS Filter** of the interface's DNS service. |
| Manual assignment | Addresses, networks or address objects you list. | **Assignments** tab of the DNS Filter page. |

Assignments made by policies and DNS services are created and updated
automatically; the **Assignments** tab lists them with **Managed by**
*Firewall policy* or *DNS service* and they can only be changed where they
come from. A policy with a negated source cannot assign a DNS filter.

When a firewall policy has a DNS filter profile, DNS queries (UDP and TCP
port 53) from its sources that are sent to another server are redirected to
the firewall's resolver, so the profile also applies to clients configured
with an outside DNS server.

DNS filtering works the same in flow-based and proxy-based policies; the
inspection mode does not change it.

### Several profiles for one client

A client can get more than one profile, for example the profile of the DNS
service on its interface and the profile of its firewall policy. The
profiles are combined:

- A name blocked by **any** of the client's profiles is blocked.
- An allowed domain only applies within its own profile: it never
  unblocks a name that another profile of the same client blocks.
- The strictest safe search and YouTube restriction win (Strict before
  Moderate).
- A name is logged as monitored when any profile monitors it.
- A security event names every profile that contributed to the verdict.

The profile list shows a notice for clients with more than one profile.

### Order of decisions within a profile

1. **Allowed domains** of the profile: never blocked by this profile.
2. **Blocked domains** of the profile and **Web Category Overrides**
   (domain entries): a domain re-rated into a category the profile blocks is
   blocked; a domain re-rated into another category leaves the category
   lists.
3. **Categories** (block lists).
4. **Safe search** answers.

### Categories and lists

Each category is a published domain list. The category table shows the
**Source**, **Licence** and the approximate number of **Domains** of every
list, and its footer estimates the resolver memory of the blocked
categories. Large lists need noticeably more memory: about 190,000 domains
add roughly 160 MB to the resolver.

| Group | Lists |
|---|---|
| Security Risk | Threat intelligence (mini, medium), Fake shops & scams, Dynamic DNS services, Badware hosters (HaGeZi); Malware, Phishing, Cryptojacking, Stalkerware, DDoS services, Hacking (UT1) |
| Adult/Mature Content | Pornography lists of HaGeZi, OISD, StevenBlack and UT1; Gambling (HaGeZi mini and medium, StevenBlack, UT1); Dating, Drugs, Violence & hate, Sects, Lingerie & nudity, Mixed adult content (UT1) |
| Bandwidth & Productivity | Social networks (HaGeZi, StevenBlack, UT1), Online games, File hosting, Warez, URL shorteners (UT1), Piracy (HaGeZi), Fake news (StevenBlack) |
| Filter Bypass | Encrypted DNS, VPN, proxy & Tor bypass; Search engines without safe search (HaGeZi); Encrypted DNS (DoH) servers, VPN services, Remote control tools (UT1) |
| Advertising & Tracking | Ads & trackers (light, normal, pro, pro++), Pop-up ads (HaGeZi); Ads & malware (small, big) (OISD); Adware & malware (unified hosts) (StevenBlack) |
| Local Categories | Your own categories from **Web Category Overrides** |

Most lists may be used commercially (GPL-3.0, MIT, CC BY-SA 4.0). A list
marked **Non-commercial only** contains sources that restrict commercial
use; selecting it requires the **Licence terms** confirmation in the
profile.

The firewall downloads the lists itself and reuses its cached copy until
the update interval has passed. The interval and the list status are shown
under **System > Firmware & Updates**; see
[Security updates](security-updates.md). When a download fails, the last
copy stays in use and the profile list shows a notice.

### Factory profile

The profile **default** blocks *Threat intelligence (mini)* and *Encrypted
DNS, VPN, proxy & Tor bypass*. It is not assigned to any client until you
use it.

![DNS Filter Profiles list](../../assets/screenshots/dns-filter/profile-list.png)

The list shows each profile's **Categories**, **Safe Search** state,
**Applied to** (the policies, DNS services and clients that use it, with
*not applied* while the assignment is not active yet), **Comments** and
**Ref.** The flask button above the list opens **Test a domain**.

## Create a DNS filter profile

1. Go to **Security Profiles > DNS Filter** and click **Create New** (or
   **Clone** an existing profile).
2. Enter a **Name** and **Comments** and leave the profile **Enabled**.
3. Under **Category Based Filter**, set the action of the categories.
4. Under **Static Domain Filter**, add your own blocked and allowed
   domains.
5. Under **Options**, choose safe search, YouTube restriction, the blocked
   response and logging.
6. Click **Save**. The profile is applied immediately; new lists are
   downloaded in the background.
7. Assign the profile: select it in a firewall policy, on the DNS service of
   an interface or in a manual assignment.

![Category Based Filter and Static Domain Filter of the profile Guest](../../assets/screenshots/dns-filter/profile-edit.png)

### General

| Field | Description |
|---|---|
| Name | Up to 35 letters, digits, spaces, dots, dashes and underscores; unique. |
| Comments | Free text. |
| Enabled | A disabled profile is kept, but filters nothing. |

### Category Based Filter

Select categories and choose an action. A search box narrows the table.

| Action | Effect |
|---|---|
| Allow | Not filtered (default). |
| Monitor | Answered normally; every query is logged as a security event. |
| Block | Answered with the **Blocked response** of the profile. While the blocked response is **Block page**, the action reads **Redirect**. |

| Field | Description |
|---|---|
| Licence terms | Shown when a selected list is for non-commercial use only: confirms that you have read its licence terms and may use it. |

### Static Domain Filter

| Field | Description |
|---|---|
| Blocked domains | One domain per line. `ads.example.com` blocks exactly that name; `*.example.com` blocks example.com and all its subdomains. |
| Allowed domains | One domain per line, never blocked by this profile, also not by its categories. `*.example.com` includes all subdomains. |

### Options

![Options of the profile Guest](../../assets/screenshots/dns-filter/profile-options.png)

| Field | Description |
|---|---|
| Enforce Safe Search | Google, Bing and DuckDuckGo: the search engine names are answered with the address of the engine's safe search service, for the clients of this profile only. Browsers then show filtered results only. |
| YouTube restriction | **Off**, **Moderate** (default for a new profile) or **Strict**: the YouTube names are answered with the address of YouTube's restricted mode service. Independent of the safe search switch. |
| Blocked response | **Not found (NXDOMAIN)**: the name does not exist. **Null (0.0.0.0)**: an unusable address. **Block page**: the address below. |
| Block page address | Block page only: the IPv4 address answered for blocked names, for example a web server with an information page. IPv6 queries get an empty answer. |
| Log blocked queries | Blocked queries of this profile are shown on the **Blocked Queries** tab and logged as security events. |
| Log all queries | Allowed queries of this profile's clients are logged as security events too, for complete reporting. |

Safe search and YouTube answers contain only IPv4 addresses, so clients
cannot fall back to an unrestricted IPv6 address.

Logging needs the **DNS query statistics** of the resolver. While they are
off, a banner on the page and a hint next to the logging switches say so;
**Turn on** switches them on. Filtering works either way.

The panel on the right summarises where the profile applies (**Active
for**: the client networks it is applied to) and its references.

## Assign a profile

### In a firewall policy

Edit an ACCEPT policy, switch on **DNS Filter** in the **Security Profiles**
section and select the profile. Its clients are the policy's **Source**
addresses. Queries to outside DNS servers from these sources are redirected
to the firewall's resolver.

### On the DNS service of an interface

On **Network > DNS Servers**, edit the DNS service of the interface and
select the profile in **DNS Filter**. Every client whose queries arrive on
that interface is filtered, whatever policy its traffic matches later.
This is the simplest way to filter a guest network.

### Manual assignment

1. On the **Assignments** tab click **Create New**.
2. Fill in the fields and click **Save**.

| Field | Description |
|---|---|
| Enabled | A disabled assignment is kept, but not applied. |
| DNS filter profile | The profile to apply. |
| Clients | Addresses, networks or address objects whose queries this profile filters. The firewall only sees the address that sends the query, so the clients must use this firewall as their DNS server. |
| Comments | Free text. |

![Assignments tab](../../assets/screenshots/dns-filter/assignments.png)

The firewall's own lookups are never filtered.

## Keep clients from bypassing the filter

A DNS filter only acts on queries the firewall's resolver receives.

- **Plain DNS to other servers:** redirected automatically for the sources
  of firewall policies with a DNS filter profile. For clients filtered only
  through an interface's DNS service or a manual assignment, add a DENY
  policy for DNS to the internet, or give their policy a DNS filter
  profile.
- **Encrypted DNS in the browser or operating system** (DNS over HTTPS or
  TLS): block the **Filter Bypass** categories, in particular *Encrypted
  DNS, VPN, proxy & Tor bypass*. Browsers then fall back to the system's
  resolver.
- **Search engines without safe search:** the Filter Bypass list *Search
  engines without safe search* complements **Enforce Safe Search**.

## Examples

The demo configuration uses two profiles.

### Office: own block list for the office and guests

**Office** blocks a short list of advertising, tracking and malicious names
from the **Blocked domains** field: `ads.example.net`,
`*.tracking.example.org`, `malware.example.com`, `update-check.example.com`
and `*.adserver.example.net`, answered with **Not found (NXDOMAIN)**. It is
assigned by the policies *LAN to Internet* (source *Office_LAN*) and *Guest
internet* (source *all*). A LAN client looking up pixel.tracking.example.org
gets NXDOMAIN; www.example.net resolves normally. YouTube restriction keeps
its default, **Moderate**.

### Guest: safe search on the guest VLAN

**Guest** is selected as **DNS Filter** of the DNS service on the guest
VLAN (**Network > DNS Servers**). It blocks `ads.example.net` and
`*.tracking.example.org`, enforces safe search and sets YouTube restriction
to **Strict**.

Guest clients therefore get both profiles: *Office* through the policy
*Guest internet* and *Guest* through the DNS service. A query for
ads.example.net is blocked by both, and the event names both profiles;
malware.example.com is blocked by *Office* alone; safe search and strict
YouTube come from *Guest*.

### Monitoring before blocking

To find out how much a category is used before blocking it, set it to
**Monitor** for a week, then look at **Log & Report > Security** filtered
on the DNS filter and the category. Switch the category to **Block** when
the result is acceptable.

## Verification

- **Test a domain** (flask button above the profile list): enter a domain
  and a client address and click **Test**. The result says whether the
  client's query is blocked and by which profile and category, answered with
  a safe search address, or resolved normally. Saved changes that are not
  applied yet are not part of the test.

  ![Test a domain for a guest client](../../assets/screenshots/dns-filter/test-domain.png)

- **Blocked Queries** tab: the latest blocked queries with time, client,
  domain, query type, profile and category. **Refresh** reloads the list.

  ![Blocked Queries tab](../../assets/screenshots/dns-filter/blocked-queries.png)

- **Log & Report > Security**: DNS filter events with action, profile,
  policy, client and name; filter on the category *dnsfilter*.
- **Security Profiles > Diagnostics** shows what every engine, including
  the DNS filter, does with a domain; see [Diagnostics](diagnostics.md).
- **Dashboard > Security** counts DNS filter events by action; see
  [Monitoring & Logs](../../monitoring-logs.md).

![DNS filter events in Log & Report > Security](../../assets/screenshots/dns-filter/security-log.png)

## Limitations

- Only queries sent to the firewall's resolver are filtered. Clients with
  hard-coded encrypted DNS servers bypass the filter unless the Filter
  Bypass categories block those servers.
- A blocked name prevents new connections by name; connections to bare
  addresses are not affected. Combine DNS filtering with a
  [Web Filter](web-filter.md) or [Threat Feeds](threat-feeds.md) for those.
- The filter sees the address that sends the query. Clients behind another
  resolver or NAT device appear with that device's address.
- Answers already cached by a client remain valid until they expire.
- A policy with a negated source cannot assign a DNS filter profile.
- Each blocked list costs resolver memory; very large lists can exceed the
  memory of small appliances.

## Related topics

- [Security Profiles overview](index.md)
- [Web Filter](web-filter.md), including Web Category Overrides
- [Firewall Policy](../firewall-policy.md)
- [Monitoring & Logs](../../monitoring-logs.md)
