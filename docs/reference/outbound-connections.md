# Outbound connections

**Menus:** System > Firmware & Updates; System > Settings; Dashboard > Status;
Policy & Objects > Internet Service Database, Threat Feeds; Security Profiles

This page lists the connections Boundgate makes to the internet for its own
functions. Traffic of the networks behind the firewall is not covered.

## No telemetry

Boundgate sends no telemetry or usage statistics and has no licence
activation.

The problem reporter sends nothing itself. It collects the report on the
firewall, removes addresses, host names, user names and secrets, and shows the
result for review. **Open GitHub issue** opens a prefilled issue form in the
administrator's browser; the administrator signs in and submits it there.

## What a connection reveals

Every connection shows the destination the public IP address of the WAN link
it leaves through.

Downloads made by Boundgate's own components send the User-Agent
`Boundgate/<version> (<component>)`, for example `Boundgate/<version> (isdb)`.
Other downloads send the standard User-Agent of the program that makes them
(package manager, antivirus updater, system download tool, HTTP library), which
does not name the product.

Access tokens, licence keys and account IDs are only sent to the provider they
belong to.

## Always active

| Connection | When | Destination | Sent besides the IP address | How to turn it off |
|---|---|---|---|---|
| Time synchronisation (NTP) | Continuously | `0.pool.ntp.org` to `3.pool.ntp.org` | NTP requests | System > Settings, system time: other NTP servers, or manual time |
| Bogon networks | Monthly (daily or weekly selectable) | Upstream package mirror selected for firmware updates (signed set) | Standard User-Agent | Cannot be turned off. Interval: details of **Bogon networks** on System > Firmware & Updates, **Security Updates** |
| [Internet Service Database](#internet-service-database-sources) | On by default; each source at its own interval, hourly to weekly | Address lists published by the vendors; ASN data from the rules server of the upstream project | `Boundgate/<version> (isdb)`; the Microsoft 365 address service also receives a random request ID generated once per firewall | Policy & Objects > Internet Service Database: **Automatic updates** off, or single sources off under **Data sources and terms** |
| WAN address on the dashboard | While Dashboard > Status shows the **System Information** widget (default layout); at most every 10 minutes per WAN link | DNS queries for `whoami.cloudflare`, then `myip.opendns.com`, sent to the public resolvers that answer them | One DNS query per WAN link and IP version | Remove the **System Information** widget |

ASN data is also downloaded when an ASN address object exists, daily, with the
standard User-Agent of the HTTP library.

### Internet Service Database sources

The Internet Service Database downloads the address lists from these hosts:

`endpoints.office.com`, `www.microsoft.com`, `www.bing.com`,
`ip-ranges.amazonaws.com`, `www.gstatic.com`, `developers.google.com`,
`docs.oracle.com`, `www.cloudflare.com`, `api.fastly.com`, `api.github.com`,
`ip-ranges.atlassian.com`, `assets.zoom.us`, `core.telegram.org`,
`www.digitalocean.com`, `geoip.linode.com`, `geofeed.constant.com`,
`openai.com`, `stripe.com`, `check.torproject.org`, and the rules server of
the upstream project (ASN data).

Services identified by host names (for example smart home and social media
services) are not downloaded: the firewall's DNS resolver looks up their names
every few minutes.

## Firmware and announcements

| Connection | When | Destination | Sent besides the IP address | How to turn it off |
|---|---|---|---|---|
| Update check, firmware and plugin updates, release notes | When an administrator checks for updates or installs updates or plugins; once after boot when an administrator with write access to System opens Dashboard > Status with the **Updates** widget | `pkg.boundgate.org` (Boundgate packages); the upstream package mirror selected under System > Firmware & Updates, **Update Settings**, **Mirror** (base system, kernel, upstream packages, release notes) | Operating system ABI and release series in the request path; package manager User-Agent | No automatic updates. Remove the **Updates** widget to skip the check after boot |
| Security audit | System > Firmware & Updates, **Firmware**, **Run audit** > **Security** | `vuxml.freebsd.org` | Package manager User-Agent | Manual only |
| Connectivity audit | **Run audit** > **Connectivity** | The firmware hosts above | Test connections | Manual only |
| Access point firmware check | Daily, and on **Check now** (System > Firmware & Updates, **Access Points**), while the WiFi controller manages access points | `sysupgrade.openwrt.org` (list of OpenWrt releases) | `Boundgate/<version> (wifi-controller)` | Remove the managed access points |
| Access point upgrade through the firewall | When an access point without owut or internet access is upgraded | `sysupgrade.openwrt.org` (image build request and download); `downloads.openwrt.org` (device profiles, official image) | The access point's target, device profile, OpenWrt release and installed package names; `Boundgate/<version> (wifi-controller)` | Manual or maintenance window only |
| Announcements | While a dashboard shows the **Announcements** widget (not in the default layout) | `boundgate.org` (`/announcements.xml`) | Standard User-Agent | Remove the widget |

## Security profiles and threat data

These downloads run only while the feature is in use. Each item on
System > Firmware & Updates, **Security Updates** can also be set to
**Turn automatic updates off**.

| Connection | When | Destination | Sent besides the IP address | How to turn it off |
|---|---|---|---|---|
| IPS signatures | An Intrusion Prevention profile is attached to a firewall policy | `rules.emergingthreats.net`, `sslbl.abuse.ch`, `feodotracker.abuse.ch` | `Boundgate/<version> (ips)` | Remove the profile from all policies |
| AntiVirus signatures | Proxy-based antivirus is in use | `database.clamav.net` | User-Agent of the antivirus updater | Remove the AntiVirus profile from all policies |
| Malware hash feed | **MalwareBazaar feed** is switched on and an Auth-Key is stored | `mb-api.abuse.ch` | Auth-Key (in the request path); `Boundgate/<version> (ips-malware)` | System > Firmware & Updates, **Update Settings**, **Sources and keys**: **MalwareBazaar feed** off |
| Web filter categories | A Web Filter profile with proxy-based inspection is in use; daily or weekly | `dsi.ut-capitole.fr` | `Boundgate/<version> (proxy)` | Remove the Web Filter profile from proxy-based policies |
| DNS filter block lists | A DNS Filter profile is in use; only the lists of the selected categories | `hagezi-mirror.dnsbunker.org`, `small.oisd.nl`, `big.oisd.nl`, `nsfw.oisd.nl`, `raw.githubusercontent.com` | Standard User-Agent | Security Profiles > DNS Filter: remove the categories, or the profile |
| Threat feeds | Each feed that is switched on (all off by default) | `www.spamhaus.org`, `feodotracker.abuse.ch`, `iplists.firehol.org`, `rules.emergingthreats.net`, `cinsscore.com` | `Boundgate/<version>` | Policy & Objects > Threat Feeds: switch the feed off |

The Application Control catalogue is included with Boundgate and is not
downloaded.

## Geolocation and IP information

These sources need an account with the provider and are off until a token or
key is entered under System > Firmware & Updates, **Update Settings**,
**Sources and keys**.

| Connection | When | Destination | Sent besides the IP address | How to turn it off |
|---|---|---|---|---|
| GeoIP database (Geography addresses) | A **Database source** is selected; daily while Geography addresses exist | `ipinfo.io` or `download.maxmind.com`, or the custom URL | Access token (ipinfo) or licence key (MaxMind) in the request URL; standard User-Agent | **GeoIP database**, **Database source**: **None** |
| IP information database (Log & Report, dashboard) | The GeoIP source is ipinfo | `ipinfo.io` | Access token in the request URL; standard User-Agent | **Database source** other than ipinfo |
| City level locations (VPN Map) | **MaxMind GeoLite2 City** is switched on; weekly | `download.maxmind.com`, which redirects the download to its storage host | Account ID and licence key as HTTP authentication (not sent to the storage host); `Boundgate/<version> (geocity)` | **City level locations** off |

IP information shown in Log & Report and on the dashboard comes from the local
database. No query is sent per address; reverse DNS names are resolved by the
firewall's own DNS resolver.

## Loaded by the administrator's browser

The web interface loads its scripts, styles and fonts from the firewall. The
only exception are the map tiles of Dashboard > VPN Map: the browser
of whoever opens the page loads them, not the firewall. By default they come
from `tile.openstreetmap.org`, which sees the browser's IP address and the web
interface address as referrer. **Map Settings** on the page selects a custom
tile server or the **Offline outline map**, which makes no requests.

The captive portal login page is served by the firewall and loads no external
resources.

## Only when configured

The firewall connects to these destinations only when they are configured:

- **DNS:** by default the firewall resolves names itself, starting at the root
  name servers. With **ISP / WAN** or **Specify** under Network > DNS it
  forwards queries to those servers instead.
- **Let's Encrypt certificates** (System > Certificates): the Let's Encrypt
  ACME service, and for DNS validation the API of the selected DNS provider.
- **Address objects with URLs** (URL tables): the configured URLs, with the
  User-Agent `Boundgate/<version>`. Address objects with host names are
  resolved by the firewall's DNS resolver.
- **Health checks:** the servers of SD-WAN health checks and load balancer
  health checks.
- **Authentication servers, VPN peers and other servers** entered by the
  administrator, for example LDAP and RADIUS servers or remote VPN gateways.
