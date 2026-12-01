# Logs and reports

**Menu:** Log & Report (Forward Traffic, Local Traffic, Events, Security,
Top Views, Settings)

The firewall keeps its logs in a local database: one record per session of
traffic, the events of the system, and the verdicts of the security
profiles. All log pages share one view with filters, time ranges, columns, a
details panel and CSV export. **Top Views** ranks the same data, and the
[Security dashboard](dashboards.md#security-dashboard) summarises it.

## Concepts

### Sessions

A traffic record covers a whole session: its start (policy, interfaces,
addresses, service) and its end (duration, bytes and packets in both
directions). Policies record the start of their sessions when **Log traffic**
(accept policies) or **Log Violation Traffic** (deny policies) is set in the
[firewall policy](../guides/firewall-policy.md).

### Enrichment

Records are completed with data from other sources when **Log & Report >
Settings** allows it: destination host names from the DNS service, the
application and TLS server name from intrusion prevention, the country of
public addresses, the user of the source address (from the
[Firewall User Monitor](firewall-user-monitor.md)), the source device (from
[Detected Devices](detected-devices.md)), and the security events of the
session.

## Traffic logs

**Log & Report > Forward Traffic** lists traffic through the firewall,
**Log & Report > Local Traffic** traffic to and from the firewall itself.

![Log & Report > Forward Traffic](../assets/screenshots/monitoring/traffic-log.png)

### Columns

**Columns** adds or removes columns and
changes their order; widths are changed by dragging the column edge
(double-click fits the content). The choice is kept per page.

| Group | Columns |
|---|---|
| General | Time, End, Duration, Action, Status, Policy, Policy ID, Rule label, Session ID, Kind |
| Source | Source, Source port, Source device, Source MAC, Source country, Incoming interface, User, User group, User source |
| Destination | Destination, Destination port, Host name, Destination device, Destination country, Outgoing interface |
| Application | Service, Protocol, IP version, Application protocol, Application Name, Application Category |
| NAT Translation | Translated source, Translated destination and their ports |
| Data | Sent, Received, Bytes, Packets |
| Security | Security, Security action, Security events, Profile, URL, Category, Severity, Signature |

### Filters and time range

- **Time range**: last 5 minutes, hour, 6 hours, 24 hours, 7 days, 30 days
  or all.
- **Search**: a bare address searches source and destination; other words
  search the host name. The search also takes terms such as
  `src:192.0.2.20`, `dst:203.0.113.80`, `service:HTTPS`, `action:deny`,
  `user:alice` or `policy:"LAN to Internet"`.
- **Add Filter** picks a field and an operator: *is (any of)*, *is not*,
  *contains*, *starts with*, *greater than*, *less than* or *in subnet*.
  Each filter is a chip; **NOT** excludes the values.
- Click a value in the list (or right-click a cell) to filter by it or to
  exclude it.
- **Edit filters as text** shows the filters as one search line; **Clear all
  filters** removes them.
- **Saved filters**: **Save current filter...** stores the filters and time
  range under a name for later use.
- **Live** refreshes the list every five seconds; **Refresh** reloads once.

The filters and time range are part of the page address, so a filtered view
can be bookmarked or shared with another administrator.

### Log details

Select a record and click **Details** (or double-click it) to open **Log
Details**:


| Section | Content |
|---|---|
| General | Time, duration, action, policy and session information |
| Source, Destination | Addresses, ports, interfaces, devices, countries and the user |
| Application | Service, application protocol and application |
| NAT Translation | The translated addresses and ports |
| Data | Bytes and packets in both directions |
| Security | The security profile events of the session with engine, action and profile, with links to **Edit the security profile**, **Look up** (every engine's verdict for the destination) and **Override rating** (re-rate the domain) |
| Related logs | The DNS lookups, security events and sessions of the same session or client |
| Raw data | All stored fields |

**Previous record** and **Next record** move through the list.

For denied traffic, **Why denied** explains the decision: whether the packet
started a new connection, whether an accept policy exists for the interface
pair and which of its conditions did not match, and whether the policies were
being reloaded at that moment. **Which policy matches now?** runs the policy
lookup with the current policies. **Create policy for this traffic** opens a
new [firewall policy](../guides/firewall-policy.md) with the interfaces, IP
version, addresses and service of the session filled in.

### Export

The download button saves the records that match the current filters as CSV,
with the selected columns.

## Events

**Log & Report > Events** lists what the firewall itself reports. The event
type selector next to the time range shows all events or one type:

| Type | Content |
|---|---|
| System Events | Configuration changes with the administrator and page, administrator sign-ins and failures, login lockouts, service starts and stops, firmware and security updates, resource warnings. |
| Router Events | Link up and down, gateway alarms, default route changes, address renewals, DHCP client failures. |
| VPN Events | IPsec tunnels up and down, negotiation and authentication failures, dial-up users signed in, disconnected or refused; OpenVPN and WireGuard connections. |
| SD-WAN Events | Members alive or dead, performance SLAs met or missed, rule member changes, default route changes. |
| User Events | Firewall user authentication successes and failures, authentication server errors, logged-on user detection. |
| HA Events | State changes of a high availability pair and state synchronisation failures. |
| Debug Events | Routine lines that the other types leave out; recorded only when **Record debug events** is on, and shown only when this type is selected. |

![Log & Report > Events](../assets/screenshots/monitoring/events-log.png)

Each type has its own default columns, for example Level, Action, Status,
User, VPN Tunnel or Health Check / Rule. **Level** shows the severity from
Debug to Emergency. Repeated messages are combined into one entry; the
**Repeated** badge (*n×*) shows how often, and hovering shows the last time.

## Security

**Log & Report > Security** lists the verdicts of the
[security profiles](../guides/security-profiles/index.md): one entry per
event, with the engine (IPS, AntiVirus, Web Filter, DNS Filter, DNS
blocklist, Application Control, SSL inspection, File Filter, Geo Blocking,
Port scan, Threat feed), the action (*Blocked*, *Monitored*, *Warned*,
*Allowed*, *Exempt*, *Proceeded*, *Authentication required*,
*Authenticated*, *Authentication failed*, *Overridden*), the profile and
policy, source and destination, and what matched: category, URL, domain,
application, signature or file. **Show the traffic record** opens the
session in the traffic log.

## Top Views

**Log & Report > Top Views** ranks the records of the selected time range.


| Setting | Choices |
|---|---|
| Traffic | Forward traffic, Local traffic or All traffic |
| Ranking (tabs) | Sources, Destinations, Devices, Services, Applications, Application protocols, Policies, Countries, Host names, Users, or Threats (from the security events) |
| Metric | Sessions, bytes or denied sessions; Users also offers the number of security events |

Each row shows its share as a bar and the counters; the list icon of a row opens the matching records in the
traffic or security log. Filters work as on the log pages, so a ranking can be
narrowed to an interface, a policy or a user.

## Settings

**Log & Report > Settings** controls what is recorded.

![Log & Report > Settings](../assets/screenshots/monitoring/log-settings.png)

| Field | Description |
|---|---|
| Enable session logging | Record one entry per session. Policies need logging turned on to record the start of their sessions. |
| Keep logs (days) | Records older than this are removed every hour. Default 30, up to 3650. |
| Maximum database size (MB) | When the database grows beyond this size, the oldest records are removed first. Default 1024. |
| Flow export port | Advanced mode. Local UDP port of the internal session end records (default 2056); change it only when another service uses the port. |
| Log local traffic | Also record sessions to and from the firewall itself (Local Traffic). |
| Record sessions without start log | Record sessions of rules without logging from their end record only; these records have no policy name. |
| Collect events | Record the system, router, VPN, SD-WAN, user and HA events (Events). |
| Record debug events | Advanced mode. Also record routine lines as Debug events. |
| Use DNS lookups | Add destination host names from the DNS service, and record DNS block list hits as security events. |
| Use intrusion detection | Record intrusion prevention alerts as security events, and add applications and TLS server names to the sessions. |
| Resolve countries | Add the country of public addresses, from the GeoIP database. |

## Example

Find out why the guest client 192.0.2.170 cannot reach a server in the
office network:

1. **Log & Report > Forward Traffic**, time range *Last hour*.
2. Search `192.0.2.170` and add the filter **Action** *is* *deny*.
3. Open a record: **Log Details** shows the policy *Block guests to
   internal*, and **Why denied** confirms that it matched.

## Verification

1. **Log & Report > Settings**: session logging is on.
2. Generate traffic through a policy with logging: the session appears in
   **Forward Traffic** within seconds with **Live** on, and its bytes are
   filled in when it ends.
3. **Events**: your own sign-in is listed under System Events.

## Limitations

- Only sessions of policies with logging have a start record with policy and
  interfaces.
- Host names, applications and countries are only added while their sources
  (DNS service, intrusion prevention, GeoIP database) are available.
- The database is limited by its size and retention; export records that
  must be kept longer.

## Related pages

- [Dashboards](dashboards.md)
- [Firewall Policy](../guides/firewall-policy.md)
- [Security Profiles](../guides/security-profiles/index.md)
