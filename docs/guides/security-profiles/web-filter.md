# Web Filter

**Menu:** Security Profiles > Web Filter

A web filter profile decides which web sites the clients of a
[firewall policy](../firewall-policy.md) may open. Sites are judged by their
**category** (gambling, social networking, malicious web sites and so on) and
by a **static URL filter** of your own entries. For each category the profile
chooses an action: allow, monitor, block, show a warning page or ask the user
to sign in. Proxy-based policies can also enforce safe search, limit the daily
time spent in a category and let authorised users override a block.

Domains that the category database rates wrongly, or not at all, are
re-rated on **Security Profiles > Web Category Overrides**, described at the
end of this guide. An override applies to every web filter profile and to the
DNS filter.

## Concepts

### Where a web filter profile applies

A profile does nothing on its own. It is selected in the **Security
Profiles** section of an ACCEPT policy and filters the web traffic that the
policy accepts. The same profile can be used by several policies, flow-based
and proxy-based alike; the **Ref.** column of the profile list shows how many
policy profile combinations use it.

What the profile can do depends on the policy's **inspection mode**:

| | Flow-based policy | Proxy-based policy |
|---|---|---|
| Plain HTTP | Full URL; a blocked request gets a block page | Full URL; block page |
| HTTPS without full SSL inspection | Server name only (URL entries with a path do not match); a blocked connection is reset, no block page | Server name only; a blocked connection is ended |
| HTTPS with full SSL inspection | Not available (full inspection needs proxy-based mode) | Full URL; block, warning and sign-in pages |
| Warning and Authenticate | Treated as Block | Warning page / sign-in page |
| Category usage quota | Not applied | Applied |
| Override, safe search, YouTube restriction | Not available | Available |
| QUIC (HTTP/3) | Blocked, browsers fall back to TLS | Blocked, browsers fall back to TLS |

The profile editor repeats the flow-based limits in its last section, **In
flow-based policies**, so the effect of a profile is visible where it is
edited. For HTTPS the full URL is only known when the connection is
decrypted: use a proxy-based policy with an
[SSL/SSH Inspection](ssl-inspection.md) profile set to **Full SSL
Inspection** for path-based rules and block pages on HTTPS.

### Order of evaluation

For every request the profile checks, in this order:

1. **Static URL filter**, top to bottom. The first matching entry decides:
   **Block** blocks, **Monitor** passes and logs, **Allow** passes without the
   category check.
2. **Web Category Overrides**: the most specific override (a URL before its
   domain, a domain before its parent domain) replaces the category of the
   site.
3. **Category action**: the categories of the site are compared with the
   profile. Block (or an override of the block, see below) comes first, then
   Authenticate, Warning and Monitor. A site in no selected category passes.

A site can be listed in more than one category. Broad categories such as
*Mixed Adult Content* are only used when the site has no more specific
category.

A plain HTTP request whose host name does not resolve to the address the
client connected to is blocked: the profile judges the name, so the name and
the destination must belong together.

### The category database

Categories come from the UT1 web category lists of Université Toulouse
Capitole (licence CC BY-SA 4.0). The firewall downloads the database itself;
the cards above the profile list show its state:

| Card | Content |
|---|---|
| Category database | Number of domains and URLs, time of the last update, **Update now** to download it immediately. While no database has been downloaded, category based filtering is inactive and a warning is shown. |
| Source | Name of the list, licence and attribution. |
| Look up a URL | Enter a host name or URL and click **Check** to see its categories (including Web Category Overrides). |

The automatic update interval (daily, weekly or manual only) is set under
**System > Firmware & Updates** with the other update services; see
[Security updates](security-updates.md).

The categories are grouped as follows:

| Group | Categories |
|---|---|
| Security Risk | Malicious Websites, Phishing, Cryptojacking, DDoS Services, Stalkerware, Dialers, Hacking, Residential Proxies |
| Adult/Mature Content | Pornography, Mixed Adult Content, Lingerie and Swimsuit, Dating, Gambling, Drug Abuse, Violence and Hate, Weapons and Dangerous Material, Sects, Astrology, Sex Education |
| Potentially Liable | Piracy (Warez), Proxy Avoidance (three variants), VPN Services, DNS over HTTPS, Remote Access, Dynamic DNS, Exam Cheating, Fake News, URL Shorteners, Marketingware, Advertising |
| Bandwidth Consuming | Streaming Media, Internet Radio, Software Downloads, File Sharing and Storage, Software Updates, Games, Educational Games, Manga and Comics |
| General Interest - Personal | Blogs, Celebrities, Chat, Cooking, Forums, Job Search, Mobile Phone Content, Shopping, Social Networking, Sports, Web-based Email, Child Education, News and Media, Artificial Intelligence, Translation |
| General Interest - Business | Banking, Finance, Cryptocurrency, Information Security, Web Hosting |
| Local Categories | Your own categories from **Web Category Overrides > Local Categories** |

### Factory profiles

| Profile | Content |
|---|---|
| default | Blocks Malicious Websites, Phishing, Cryptojacking, DDoS Services, Stalkerware, Dialers, Pornography, Mixed Adult Content and Weapons and Dangerous Material. |
| monitor-all | Monitors every category: all visited sites are logged, nothing is blocked. |

Factory profiles can be edited, cloned and used like your own.

![Web Filter profile list](../../assets/screenshots/web-filter/profile-list.png)

## Create a web filter profile

1. Go to **Security Profiles > Web Filter** and click **Create New**, or
   select a profile and click **Clone** to start from a copy.
2. Enter a **Name** and, optionally, **Comments**.
3. Under **Category Based Filter**, set the action of the categories (see
   below).
4. Add entries to the **Static URL Filter** where single sites need a
   different treatment.
5. For proxy-based policies, set **Category Usage Quota**, **Override** and
   **Search Engines** as needed.
6. Choose the **Logging** option and click **OK**. The change is applied
   immediately; if applying fails, a banner offers **Retry**.
7. Select the profile in the **Security Profiles** section of a firewall
   policy (**Web Filter** toggle). **+ Create** next to the selector opens
   this editor from the policy.

### General

| Field | Description |
|---|---|
| Name | Up to 35 letters, digits, dots, dashes and underscores; unique among the web filter profiles. Shown in the policy and in the logs. |
| Comments | Free text shown in the list. |

### Category Based Filter

![Category Based Filter of the profile Office](../../assets/screenshots/web-filter/profile-categories.png)

The table lists every category by group. Select one or more categories (or a
whole group with **Set**) and choose the action. Categories without a
selected action are allowed. The summary line counts the categories per
action.

| Action | Effect |
|---|---|
| Allow | The category passes and is not logged (unless **Log all URLs** is on). |
| Monitor | The category passes and every request is logged as a security event. |
| Block | The request is blocked: a block page for plain HTTP and decrypted HTTPS, a reset or closed connection for HTTPS that is not decrypted. |
| Warning | Proxy-based: a warning page with **Proceed** and **Go back**. After **Proceed** the client may open the category (or the domain, see Warning prompt) for the warning interval. In flow-based policies the category is blocked. |
| Authenticate | Proxy-based: a sign-in page. Members of the groups chosen for the category may sign in and then open it for the warning interval. In flow-based policies the category is blocked. |

The following fields appear when a category uses Warning or Authenticate:

| Field | Description |
|---|---|
| Warning interval | Hours, minutes and seconds a client may open the category after **Proceed** or after signing in; then the page is shown again. Default 5 minutes, at most 23 h 59 min 59 s. |
| Warning prompt | **Per category**: one Proceed allows every site of the warned category. **Per domain**: the warning is shown again for every other domain of the category. |
| Groups allowed to authenticate | For each Authenticate category, the user groups (**User & Authentication > User Groups**) whose members may sign in. A sign-in only unlocks the categories of the user's own groups. Credentials are checked against the firewall users and the LDAP or RADIUS servers of the groups, never against the administrators. |

Warning and sign-in pages need a page the browser can display: for HTTPS
this means full SSL inspection. With certificate inspection only, such HTTPS
connections are ended unless the client already proceeded on a plain HTTP
page of the same category.

### Category Usage Quota

Proxy-based policies only. A quota gives each client address a daily time
budget for a category that has the action Monitor, Warning or Authenticate.
Every minute with requests to the category counts as one minute; when the
budget is used up, the category is blocked for that client until midnight.

| Field | Description |
|---|---|
| Category | A category with the action Monitor, Warning or Authenticate. Set the action first; **Create New** is unavailable while no category qualifies. |
| Type | Time (the only type). |
| Minutes per day | 1 to 1440. |

### Override

Proxy-based policies only. With an override, authorised users can open a
blocked category for a limited time: the block page asks for a sign-in or
for the override password. Entries of the static URL filter cannot be
overridden. HTTPS needs full SSL inspection to show the page. Every override,
every failed attempt and every request allowed by an override is logged with
the user name.

| Field | Description |
|---|---|
| Let users bypass blocked categories | Switches the override on. |
| Override with | **User groups**: users sign in with their network account. **Password**: one shared override password. |
| Groups allowed to bypass | User groups whose members may override (User groups only). |
| Override password | The shared password (Password only). It is stored as a hash and never shown again; leave the field empty to keep the stored password. |
| Applies to | **Device (IP address)**: everyone using the client address. **User**: only the signed-in user on that device; a sign-in of another user there ends the override (User groups only). |
| Allows | **Category**: the blocked categories of the page, on every web site. **Domain**: only the web site of the page. |
| Duration | How long an override lasts, 1 minute to 23 h 59 min. Default 15 minutes. |

### Static URL Filter

![Static URL Filter, Search Engines and Logging of the profile Office](../../assets/screenshots/web-filter/profile-url-filter.png)

Entries are checked from top to bottom before the categories; the first
matching entry decides. Click **Create New** to add a row, the trash icon to
remove one.

| Field | Description |
|---|---|
| URL | The pattern, for example `example.com` or `example.com/path`. |
| Type | **Simple**: the domain and its subdomains, or a URL prefix (domain/path); a leading `http://` or `https://` is ignored. **Wildcard**: shell-style pattern (`*`, `?`) matched against the host name and against host plus path. **Regular Expression**: matched against host plus path. |
| Action | **Block**, **Allow** (skips the category check) or **Monitor** (passes and logs). |

In flow-based policies, entries with a path only match plain HTTP, and
regular expressions with alternatives or groups can only block or monitor
(by server name), not allow.

### Search Engines

Proxy-based policies only, for plain HTTP and for HTTPS with full SSL
inspection. Without decryption, use the safe search of a
[DNS filter](dns-filter.md) profile instead.

| Field | Description |
|---|---|
| Enforce safe search | Google, Bing, DuckDuckGo and Yandex searches always use their strict safe search setting; the proxy adds the search engine's parameter to the request. |
| YouTube Restricted Mode | **Off**, **Moderate** or **Strict** YouTube restricted mode (sent as a request header). Strict hides more videos than Moderate. |

### Logging

| Field | Description |
|---|---|
| Log all URLs | Blocked and monitored requests are always logged as security events. On: allowed requests are logged too, for complete reporting. Logging also requires the policy's **Log traffic** setting to include security events. |

### In flow-based policies

A read-only list of what changes when the profile is used by a flow-based
policy (see the table under Concepts).

## Web Category Overrides

**Menu:** Security Profiles > Web Category Overrides

A category override gives a domain, an address or a URL prefix a category of
your choice. It applies to every web filter profile, flow-based and
proxy-based, and (for domains) to the [DNS filter](dns-filter.md). Use it to
correct a wrong rating, to rate a site the database does not know, or to put
sites into a **local category** of your own. The profiles then allow,
monitor, warn or block the site by its new category, and the block page
names the new category.

The static URL filter of a web filter profile and the own block and allow
lists of a DNS filter profile still decide first.

The page has two tabs, **Overrides** and **Local Categories**.

![Web Category Overrides grouped by category](../../assets/screenshots/web-filter/category-overrides.png)

The **Overrides** list shows the URL, the **Original Category** (the rating
of the category database, *Unrated* when the database has no entry), the
**Status**, **Comments** and **Ref.**, the number of web filter and DNS
filter profiles that block or monitor the new category; click it to see
them. The list can be grouped **By category** or shown **By URL**.

### Create a category override

1. Go to **Security Profiles > Web Category Overrides** and click **Create
   New**.
2. Enter one or more URLs, one per row. Each row becomes an override with the
   same category.
3. Click **Look up rating** to see the current rating of the first URL.
4. Under **Override to**, choose the **Category** group and the
   **Sub-Category**.
5. Click **OK**. The override is applied immediately.

![Editing the category override of casino.example.net](../../assets/screenshots/web-filter/category-override-edit.png)

| Field | Description |
|---|---|
| URL | A domain (with its subdomains), an address, or a URL prefix (domain/path). Scheme, port and a trailing slash are removed. The most specific override wins: a URL before its domain, a domain before its parent domain. When creating, several entries can be entered, one per row. |
| Look up rating | Shows the **Current rating** (and whether it comes from a local override) and the **Original Category** from the database. |
| Comments | Free text. |
| Status | **Enabled** or **Disabled**. A disabled override is kept but does not apply. |
| Category | The category group; **Local Categories** are the ones of the Local Categories tab. |
| Sub-Category | The category the URL is treated as. |

URL overrides (with a path) apply to plain HTTP and decrypted HTTPS. HTTPS
that is not decrypted is judged by the server name, so only domain overrides
apply to it. The DNS filter only uses domain overrides.

### Local categories

A local category is a category of your own, for example *Partner portals* or
*Approved streaming*. It appears in the category tables of every web filter
and DNS filter profile in the group **Local Categories** with the action
Allow; set the action there. Sites get into a local category through category
overrides.

1. On the **Local Categories** tab click **Create New**.
2. Enter the **Name** (up to 63 characters, no commas, quotes or the
   characters `| = : ;`), choose the **Status** and add **Comments**.
3. Click **OK**, then create category overrides into the new category.

The list shows the **Number of Override URLs** and the **Profile
references** of each local category. Overrides into a disabled local
category do not apply: the sites keep their list categories. Up to 127
local categories can be created.

## Examples

The demo configuration used for the screenshots has two web filter profiles
and seven category overrides. The demo sites below example.com, example.net
and example.org are rated by overrides:

| URL | Category |
|---|---|
| casino.example.net, poker.example.org | Gambling |
| games.example.org | Games |
| video.example.com | Streaming Media |
| social.example.net | Social Networking |
| login-verify.example.com | Phishing |
| files.example.org | File Sharing and Storage |

### Office: flow-based filtering with URL rules

The policy *LAN to Internet* uses flow-based inspection with the profile
**Office**:

- **Category Based Filter:** the categories of *default* plus Gambling
  blocked; Games, Streaming Media, Social Networking and File Sharing and
  Storage monitored.
- **Static URL Filter:** `files.example.org/share` Simple, **Block** (the
  sharing area of an otherwise monitored site); `www.example.net` Simple,
  **Monitor**.

Result: casino.example.net is blocked (HTTPS by a connection reset, plain
HTTP with a block page), games.example.org passes and is logged as
monitored, and a plain HTTP download from files.example.org/share is
blocked by the URL filter while the rest of files.example.org passes and is
monitored.

### Guest: proxy-based filtering with block pages

The policy *Guest internet* uses proxy-based inspection with the profile
**Guest**: the *default* categories plus Gambling, Games and File Sharing
and Storage blocked, Streaming Media and Social Networking monitored. Guests
opening casino.example.net get the block page with the reason *Gambling*,
the URL, their address and the time. To show block pages for HTTPS sites
too, add an SSL/SSH Inspection profile with **Full SSL Inspection** to the
policy and install its CA certificate on the guest devices.

### Warning before social networks

To let staff decide for themselves, set Social Networking to **Warning** in
a proxy-based profile, keep **Warning interval** at 5 minutes and **Warning
prompt** at **Per category**. The first visit to a social network shows the
warning page; after **Proceed**, social networks open without a page for
five minutes.

### Correcting a rating

A supplier portal at portal.example.com is rated *Web-based Email* and
blocked in a profile. Create a category override for `portal.example.com`
into **General Interest - Business > Finance** (or into a local category
*Partner portals* that every profile allows). All profiles, and the DNS
filter, treat the portal by its new category immediately.

## Verification

- **Look up a URL** (card on the Web Filter page) and **Look up rating**
  (category override editor) show how a site is categorised.
- **Security Profiles > Diagnostics** looks up a domain, URL or address in
  every engine and shows what each profile would do and why; see
  [Diagnostics](diagnostics.md).
- **Log & Report > Security** lists the web filter events with the action,
  profile, policy, category or URL rule, client and host. Filter on the
  category *webfilter* or on a profile. Each event links to the session in
  **Forward Traffic**.
- **Dashboard > Security** counts the web filter events by action and lists
  the top blocked categories and sites; see
  [Monitoring & Logs](../../monitoring-logs.md).
- The **Ref.** column of the profile list and the references panel show
  which policies use a profile; the policy list shows the profile badges of
  each policy.

![Web filter events of the profile Guest in Log & Report > Security](../../assets/screenshots/web-filter/security-log.png)

## Limitations

- Without full SSL inspection, HTTPS is judged by the server name in the
  TLS handshake. Connections without a server name (Encrypted Client Hello,
  connections to bare addresses) are not categorised.
- QUIC (HTTP/3) is blocked for policies with a web filter so that browsers
  use TLS, which can be inspected.
- In flow-based policies, Warning and Authenticate categories are blocked,
  quotas do not apply, and override, safe search and YouTube restriction are
  not available.
- Safe search and YouTube restriction in the web filter need plain HTTP or
  full SSL inspection.
- Category based filtering is inactive until the category database has
  been downloaded.
- Category quotas count per client address, not per user.

## Related topics

- [Security Profiles overview](index.md)
- [DNS Filter](dns-filter.md)
- [SSL/SSH Inspection](ssl-inspection.md)
- [Firewall Policy](../firewall-policy.md)
- [Monitoring & Logs](../../monitoring-logs.md)
