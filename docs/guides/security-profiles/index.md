---
description: "Security profiles in Boundgate: how web filter, DNS filter, application control, antivirus, intrusion prevention and SSL inspection attach to firewall policies."
---

# Security Profiles

**Menu:** Security Profiles > Overview

Security profiles inspect the traffic that a [firewall policy](../firewall-policy.md)
accepts. A profile describes *what* to look for and what to do with it, for
example which web categories to block or which signatures to drop; the
policy decides *which* traffic is inspected and in which way. The same
profile can be used by any number of policies, and every policy chooses its
own combination of profiles.

This page explains how profiles attach to policies, the two inspection
modes, the order in which the engines see a connection, logging, and how to
check the result. Each profile type has its own guide, listed under
[Profile types](#profile-types).

## Concepts

### Profiles belong to policies

There is no global switch that turns on web filtering or intrusion
prevention for the whole firewall. Inspection is configured on each ACCEPT
policy under **Security Profiles**: one profile per type, or none. Traffic
that matches a policy without profiles is passed without inspection.

- Profiles only apply to accepted traffic. On a DENY policy the section is
  hidden, because the traffic is dropped before any inspection.
- Policies are evaluated from the top of the list and the first match wins
  (see [Evaluation order](../firewall-policy.md#evaluation-order)). The
  profiles of that one policy apply to the connection; profiles of other
  policies never add to it. The one exception is the DNS Filter, which acts
  on DNS queries rather than on the connection itself (see
  [DNS Filter](dns-filter.md)).
- A profile in use by a policy cannot be deleted. Changing a profile changes
  the inspection of every policy that uses it as soon as it is saved and
  applied.
- There are no profile groups: each policy lists its profiles directly. To
  give several policies the same inspection, select the same profiles on
  each of them.

The factory configuration contains ready-made profiles that can be used as
they are or cloned as a starting point, for example *default* for
AntiVirus, Web Filter, DNS Filter and IPS, the IPS profiles
*protect_client*, *protect_server* and *high_security*, and the SSL/SSH
Inspection profiles *no-inspection*, *certificate-inspection* and
*deep-inspection*.

### Inspection modes

Every ACCEPT policy has an **Inspection mode** under **Firewall/Network
Options**. It decides how the policy's profiles are enforced:

| Mode | How it works | Suited for |
|---|---|---|
| Flow-based | Packets are inspected as they pass, without terminating the connection. One inspection engine instance checks signatures, applications, server names, host names and file hashes in a single pass. | Most traffic: fast, low memory, works for every protocol. |
| Proxy-based | Web connections (HTTP and HTTPS) are redirected to a proxy on the firewall, which terminates them and inspects the content before it is passed on. | Web traffic that needs full URL filtering, decryption, virus scanning or block pages. |

In proxy-based mode only web traffic goes through the proxy. Other services
of the same policy (for example SSH or mail) fall back to flow-based
inspection: IPS, Application Control and DNS Filter apply to them, while
AntiVirus, Web Filter and File Filter only act on HTTP and HTTPS. The
policy editor shows this as a note.

The editor only offers what the selected mode can do. A profile type is
shown in one of three states:

| State | Meaning |
|---|---|
| Full | The type works completely in this mode. |
| Limited | The type is offered, and the help text under it states what this mode cannot inspect. |
| Not available | The type is not offered in this mode; the help text says why. |

The most important differences:

| Profile type | Flow-based | Proxy-based |
|---|---|---|
| [AntiVirus](antivirus.md) | Limited: plain HTTP, FTP, SMTP and SMB files are checked against the malware hash list; HTTPS passes unscanned. | HTTP, and HTTPS with deep inspection, scanned with the virus signatures; FTP, SMTP and SMB by hash. |
| [Web Filter](web-filter.md) | Limited: HTTPS by server name only and blocked with a connection reset; plain HTTP by full URL with a block page. | Full URLs, block pages, warnings and authentication. |
| [DNS Filter](dns-filter.md) | Full | Full |
| [Application Control](application-control.md) | Full | Full; with deep inspection also the decrypted web traffic, with a block page. |
| [Geo Blocking](geo-blocking.md) | Full | Limited: web traffic redirected to the proxy is checked by its source only. |
| [IPS](intrusion-prevention.md) | Full | Full; with deep inspection the IPS also sees the decrypted web traffic. |
| [File Filter](file-filter.md) | Limited: file types of plain HTTP, FTP, SMTP and SMB. | HTTP and HTTPS (with deep inspection) downloads and uploads, with a block page. |
| [SSL/SSH Inspection](ssl-inspection.md) | Limited: certificate inspection (server name and certificate checks, no decryption). | Certificate or deep inspection. |

### Engines and components

The profiles are enforced by established open-source engines that run on
the firewall: Suricata for flow-based inspection, IPS, Application Control
and certificate inspection; Squid for the proxy and SSL/SSH inspection;
ClamAV with c-icap for the proxy-based virus scan; and the Unbound
resolver for the DNS Filter. Geo Blocking, threat feeds and Internet
Service Database entries are enforced by the packet filter itself.

A profile type whose engine is not installed is still listed in the policy
editor, but greyed out with a hint naming what has to be installed. The
**Components** table on the overview page shows the state and memory use of
each engine.

Flow-based inspection runs one engine instance for each combination of
profiles that policies use, so every additional combination needs memory.
The IPS signatures themselves are downloaded once and shared by all
instances: an IPS profile selects which signatures act and how, not which
rule source is used.

### Order of inspection

A connection meets the security functions in this order:

1. **DNS Filter.** When a client resolves a name through the firewall, the
   query is checked against the DNS Filter profiles that apply to the
   client. A blocked name is never resolved, so no connection follows.
2. **Policy match.** The first matching firewall policy decides. Threat
   feeds and Internet Service Database entries used as source or
   destination objects take part in this match, and a
   [Geo Blocking](geo-blocking.md) profile on the policy checks the
   countries of the source and destination in front of the policy.
3. **Flow-based policies.** The accepted connection passes the policy's
   inspection instance. IPS signatures, Application Control, certificate
   inspection, the flow-based Web Filter and the flow-based AntiVirus and
   File Filter checks are evaluated together while the packets pass; the
   first verdict that blocks ends the connection.
4. **Proxy-based policies.** Web traffic is redirected to the proxy. The
   SSL/SSH Inspection profile decides whether HTTPS is decrypted, the Web
   Filter checks the URL, the IPS and Application Control inspect the
   decrypted transactions and the proxy's own connections, and AntiVirus
   and File Filter scan the transferred content before it is delivered.
   Non-web traffic of the policy follows step 3.

Traffic to the firewall itself is handled by
[Local-In Policy](../local-in-policy.md), which uses
[Scan Protection](scan-protection.md), [threat feeds](threat-feeds.md) and
Geo Blocking but not the profiles above.

## The overview page

**Security Profiles > Overview** summarises what the firewall can inspect.
It changes nothing; use it to check that the engines are ready and to see
which mode supports which profile type.

![Security Profiles overview: inspection modes](../../assets/screenshots/security-profiles/overview-modes.png)

| Area | Content |
|---|---|
| Flow-based / Proxy-based / Deny policies | One card per inspection mode with the state of each profile type (Full, Limited, Not available, Not installed) and the explanation of every limitation. The deny card states that profiles do not apply to DENY policies. |
| Profile types | One row per type: number of **Profiles**, the state in **Flow-based** and **Proxy-based** mode, and **Status** (*Ready*, or what is missing). Click a row to open the type's profile list. |
| Components | The engines and their **Status** (*Installed*, *Installed, not running*, *Not installed*), the profile types that use them (**Used by**) and their current **Memory** use. |

![Security Profiles overview: profile types and components](../../assets/screenshots/security-profiles/overview-types.png)

A banner at the top of the page appears when the DNS query statistics of
the resolver are off: the DNS Filter still filters, but its events are not
recorded. **Turn on** in the banner switches them on (see
[Logging](#logging)).

## Attach profiles to a policy

1. Create the profiles you need on the page of each profile type, or use
   the factory profiles.
2. Go to **Policy & Objects > Firewall Policy** and open an ACCEPT policy,
   or create one.
3. Under **Firewall/Network Options**, choose the **Inspection mode**.
4. Under **Security Profiles**, switch on each profile type you want and
   select the profile. **Edit** opens the selected profile; **+ Create**
   opens the editor for a new profile of that type.
5. Read the notes at the end of the section; they warn about combinations
   that limit inspection, for example AntiVirus on HTTPS without deep
   inspection.
6. Click **Save**. The policy and the engines it needs are applied at once.

![Security profiles of the policy LAN to Internet (flow-based)](../../assets/screenshots/security-profiles/policy-profiles.png)

| Field | Description |
|---|---|
| Inspection mode | **Flow-based** or **Proxy-based**. Changing the mode re-evaluates every profile type; a selected profile that the new mode cannot use is reported and has to be changed before saving. |
| AntiVirus | Switch and AntiVirus profile. See [AntiVirus](antivirus.md). |
| Web Filter | Switch and Web Filter profile. See [Web Filter](web-filter.md). |
| DNS Filter | Switch and DNS Filter profile. Applies to the DNS queries of the policy's source addresses. See [DNS Filter](dns-filter.md). |
| Application Control | Switch and Application Control profile. See [Application Control](application-control.md). |
| Geo Blocking | Switch and Geo Blocking profile. Available once a GeoIP database is loaded. See [Geo Blocking](geo-blocking.md). |
| IPS | Switch and IPS profile. See [Intrusion Prevention](intrusion-prevention.md). |
| File Filter | Switch and File Filter profile. See [File Filter](file-filter.md). |
| SSL Inspection | Always set. Flow-based: an SSL/SSH Inspection profile with certificate inspection; proxy-based: any SSL/SSH Inspection profile (no inspection, certificate or full inspection). See [SSL/SSH Inspection](ssl-inspection.md). |

The help text under each type changes with the inspection mode and, for IPS
and Application Control in proxy-based mode, with the selected SSL/SSH
Inspection profile.

In the policy list, the **Security Profiles** column shows a badge per
attached profile (AV, WEB, DNS, APP, IPS, FILE, SSL, GEO) with the profile
name, and a chip with the inspection mode (**Flow** or **Proxy**). A warning
appears on the row when a profile of the policy cannot be enforced, for
example when the proxy listener of a proxy-based policy is not available.

![Security profiles of the proxy-based policy Guest internet](../../assets/screenshots/security-profiles/policy-profiles-proxy.png)

## Logging

Each profile records its own events: blocked connections and, where the
profile offers it, monitored or allowed ones. The logging options are part
of each profile (for example *Log blocked queries* in a DNS Filter profile
or the per-category actions of a Web Filter profile; **Monitor** means
"allow and log").

The events of all engines are collected in one place when **Log & Report**
is enabled under **Log & Report > Settings**:

- [**Log & Report > Security**](../../monitoring/logs.md#security) lists every security event with time,
  engine, action, profile, policy, source, destination and what matched
  (signature, category, URL, domain, application, file). The views at the
  top filter by engine. Click an event for its details and the related
  session.
- **Log & Report > Forward Traffic** shows the sessions of policies with
  session logging; a session that caused security events is marked and
  links to them.
- [**Dashboard > Security**](../../monitoring/dashboards.md#security-dashboard) summarises the events of the last 5 minutes,
  hour, 24 hours or 7 days: counts per engine and action, a timeline, the
  top events and the sources and destinations with the most events. Every
  number opens the matching events in the security log, and domains and
  addresses link to the [Diagnostics](diagnostics.md) lookup.

DNS Filter events are only recorded while the resolver's DNS query
statistics are on; the overview page, the DNS Filter page and Log & Report
show a banner with a **Turn on** button while they are off.

See [Logs and reports](../../monitoring/logs.md) and
[Dashboards](../../monitoring/dashboards.md) for the log pages and the
dashboards.

## Example: the demo configuration

The screenshots in these guides come from a demo firewall with two
internet policies:

- **LAN to Internet** (flow-based): AntiVirus *default*, Web Filter
  *Office* (gambling blocked; games, video, social networks and file
  sharing monitored; one URL path blocked), DNS Filter *Office* (own block
  list of advertising, tracking and malware domains), Application Control
  *Office* (SSH and FTP monitored, Telnet blocked), IPS *Office* (critical
  and major client threats blocked) and the SSL/SSH inspection profile
  *Office-TLS* (certificate inspection: one server name blocked, one monitored).
- **Guest internet** (proxy-based): Web Filter *Guest* (gambling, games and
  file sharing blocked, with block pages) and DNS Filter *Office*.

Clients on both networks make requests the profiles act on, so the
security log and the dashboard show blocked and monitored events of every
engine.

To set up something similar:

1. Create a DNS Filter profile with the categories or domains to block and
   attach it to the internet policy of each network.
2. Clone the *default* Web Filter profile, adjust the category actions and
   attach it.
3. Attach an IPS profile such as *protect_client* to policies towards the
   internet and *protect_server* to policies towards published servers.
4. For guest networks where block pages matter, set the policy to
   proxy-based and select *certificate-inspection* or, if the clients
   trust the firewall's inspection CA, a deep inspection profile.
5. Check the results under **Dashboard > Security**.

## Verification

- **Overview:** every type you use shows *Ready* under **Status**, and its
  engine shows *Installed* under **Components**.
- **Policy list:** the **Security Profiles** column shows the expected
  badges on each policy.
- **Diagnostics:** [Security Profiles > Diagnostics](diagnostics.md) looks
  up a domain, URL or address for a given client and shows what each
  engine would do and why, without sending traffic.
- **Logs and dashboard:** after real traffic, **Log & Report > Security**
  lists the events, filtered by engine, policy or profile, and **Dashboard
  > Security** shows the counts.

## Limitations

- Profiles apply to traffic through the firewall that an ACCEPT policy
  matches. Traffic to the firewall itself is covered by Local-In Policy.
- Each policy uses at most one profile per type.
- Flow-based inspection cannot decrypt HTTPS. Content checks (virus scan,
  full URLs, file types inside HTTPS) need proxy-based inspection with a
  deep inspection SSL/SSH profile, and the clients must trust the
  firewall's inspection CA.
- All IPS profiles share the same downloaded signature set.
- Every combination of flow-based profiles in use runs its own inspection
  instance and needs its own memory.
- NAT46 and NAT64 policies are not inspected; their security profiles do
  not apply.
- Changing a profile does not end connections that are already open.

## Profile types

| Guide | Menu |
|---|---|
| [AntiVirus](antivirus.md) | Security Profiles > AntiVirus |
| [Web Filter](web-filter.md) (with Web Category Overrides) | Security Profiles > Web Filter |
| [DNS Filter](dns-filter.md) | Security Profiles > DNS Filter |
| [Application Control](application-control.md) (with Application Signatures) | Security Profiles > Application Control |
| [Geo Blocking](geo-blocking.md) | Security Profiles > Geo Blocking |
| [Intrusion Prevention](intrusion-prevention.md) | Security Profiles > Intrusion Prevention |
| [File Filter](file-filter.md) | Security Profiles > File Filter |
| [SSL/SSH Inspection](ssl-inspection.md) | Security Profiles > SSL/SSH Inspection |
| [Diagnostics](diagnostics.md) | Security Profiles > Diagnostics |

Related features used together with the profiles:

| Guide | Menu |
|---|---|
| [Threat Feeds](threat-feeds.md) | Policy & Objects > Threat Feeds |
| [Internet Service Database](internet-service-database.md) | Policy & Objects > Internet Service Database |
| [Scan Protection](scan-protection.md) | Policy & Objects > Local-In Policy |
| [Security updates](security-updates.md) | System > Firmware & Updates |
