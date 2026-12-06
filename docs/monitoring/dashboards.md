# Dashboards

**Menus:** Dashboard > Status; Dashboard > Security

The **Status** dashboard is the start page of the web interface: widgets for
the system, its resources, interfaces, traffic, SD-WAN and security. The
**Security** dashboard summarises what the security profiles found in a
selectable period. Both refresh on their own; every number links to the page
or log entries behind it.

## Status dashboard

![Dashboard > Status](../assets/screenshots/monitoring/status-dashboard.png)


### Widgets

| Widget | Content |
|---|---|
| System Information | Host name, model (or *Virtual machine*), serial number, firmware version, system time, uptime and the WAN addresses. When the public address differs from the interface address, the widget marks the WAN as *behind NAT*. Links to [Settings](../guides/system/settings.md). |
| Firmware and Security Updates | Firmware state (*Up to date*, *n updates available*, *Upgrade to x available*, *Reboot required*, *Update check failed*) and the state of the security services and other databases, with the next scheduled run. Links to [Firmware and updates](../guides/system/firmware-updates.md). |
| Interfaces | The ports with their link state (up, down, not configured) and role (LAN, WAN, DMZ), the number of logical interfaces, and the current rate in and out. Interfaces with an estimated bandwidth show their utilisation, marked *high* or *near capacity*. |
| CPU | CPU usage and load average over 1 hour, 24 hours or 7 days, with the number of CPUs. Reboots are marked in the chart. |
| Memory | Memory and swap usage over the selected time range. |
| Sessions | Current sessions and the use of the session table limit over the selected time range. |
| Disk | Use of the disks. |
| Bandwidth | Traffic of several interfaces in one chart: in as a solid line, out as a dashed line in the same colour. The widget options choose **All WAN interfaces** (default), **All interfaces** or chosen interfaces. The legend shows the current rates; clicking an interface hides or shows it. |
| Administrators | Administrators signed in to the web interface, SSH or the console, with source address and duration. |
| SD-WAN | State of the SD-WAN members (alive, partly alive, dead) with latency, jitter and loss of the performance SLAs. |
| HA Status | Mode of the High Availability cluster, members reachable, heartbeat ports up, and each member with role, priority and session synchronisation; *Standalone (no cluster)* on a single unit. Links to [High Availability](../guides/high-availability/monitoring.md#dashboard-widget). |
| Security | Security events of the last 24 hours per engine and action (blocked, monitored, warned). Links to the Security dashboard and the security log. |
| DHCP and Devices | Number of DHCP leases and of devices online. Links to the DHCP Monitor and Detected Devices. |
| Top Sources, Top Destinations, Top Applications | The largest sources, destinations and applications of the last hour by bytes, with sessions. Only allowed forward traffic is counted. Links to [Top Views](logs.md#top-views). |

Widgets are only offered to administrators whose profile can read the data
behind them.

### Arrange the dashboard

1. Click the pencil next to **Add widget** (**Edit dashboard**). Widgets can
   now be moved by dragging, resized at their edge and removed.
2. Click **Add widget**, select a widget and click **Add**. A new widget is
   placed at the end, four columns wide. Some widgets with the same name as a
   built-in one are listed as *(classic)*: they are the older variants of the
   same information.
3. A widget's menu offers **Options** (for example the time range or the
   interfaces of Bandwidth) and **Duplicate widget**.
4. Click **Save**. The layout is stored per administrator.

**Reset to default layout** replaces your widgets with the default layout;
save afterwards to keep it.


Widgets line up in rows: every widget of a row gets the height of the tallest
one, and the last widget of a row is widened to the end of the row.

## Security dashboard

![Dashboard > Security, last 24 hours](../assets/screenshots/monitoring/security-overview.png)


The Security dashboard shows the events of the
[security profiles](../guides/security-profiles/index.md) of the last **5
minutes**, **1 hour**, **24 hours** or **7 days**, each compared with the
previous period of the same length.

| Panel | Content |
|---|---|
| Counters | Blocked events of all engines and per engine (IPS, AntiVirus, File Filter, Web Filter, DNS Filter, Applications, SSL/SSH inspection, Geo Blocking), threat feed denials, and monitored events. Each counter shows the change against the previous period. |
| Security Events | Events per engine as a chart. |
| Events by Engine and Action | A table of the engines with the number of events per action (Blocked, Monitored, Warned, Authenticated, Allowed (logged)), the total, the number of sources and the last event. |
| Top Events | The signatures, viruses, file types, categories, lists and applications with the most events, with engine, actions, sources, a trend and the last time seen. |
| Most Events | The sources, destinations, users, countries and profiles with the most events. |
| Intrusion Prevention | Signatures with severity, sources and destinations. |
| Web Filter, DNS Filter | Blocked and monitored categories, domains and lists. |
| Application Control | Detected applications with risk, sessions and bytes. |
| AntiVirus & File Filter | Viruses and file types with where they were seen. |
| SSL/SSH Inspection | Certificate issues (for example self-signed, expired, unknown issuer, name mismatch) with servers. |
| Threat Feeds | Sessions denied by policies with threat feeds, per feed. |
| Botnet & Command and Control | Events of categories, lists and signatures named so. |
| Denied Traffic by Country | Denied sessions and security blocks per country. |
| Geo Blocking | Connections blocked by Geo Blocking. |
| SD-WAN Links | Health check events of the SD-WAN members. |

The dashboard counts events per engine and action. It does not rate or score
hosts.

Panels can switch between chart and table (**Show as table**, **Show as
chart**) and link to the matching entries (**Show in Log & Report**). **Look
up** on a destination opens
[Security Profiles > Diagnostics](../guides/security-profiles/index.md) with
the verdict of every engine for it.

**Auto-refresh** reloads the dashboard every 30 seconds, minute or five
minutes; **Refresh** reloads it once. **Export report** offers **Print / save
as PDF** (a printable security report of the period) and **CSV of all
widgets**.

The dashboard needs session logging in **Log & Report > Settings**; without
it the page says that there is no log database yet.

## Verification

1. **Dashboard > Status**: CPU, Memory and Sessions show current values; the
   Interfaces widget shows the expected ports as up.
2. Generate traffic from a client: Top Sources lists it within a minute.
3. **Dashboard > Security**: the counters match the number of entries that
   **Show in Log & Report** lists for the same period.

## Related pages

- [Monitors](monitors.md)
- [Logs and reports](logs.md)
- [VPN monitors and VPN Map](../guides/vpn/monitors.md)
