# Monitoring & Logs

**Menus:** Log & Report; Dashboard

## Traffic logs

**Log & Report > Forward Traffic** (traffic through the firewall) and
**Local Traffic** (traffic to the firewall) show one entry per session, with
bytes and packets.

- Filters (including exclusions), saved filters and time ranges from
  5 minutes to 30 days.
- Live refresh, selectable columns and CSV export.
- Entry details explain which policy matched, or why traffic was denied.
- **Create policy for this traffic** pre-fills a
  [firewall policy](guides/firewall-policy.md) from a session.
- Optional host names (from DNS) and countries.

## Events

**Log & Report > Events** groups system messages by type: System, Router,
VPN, SD-WAN, User, HA and Debug (off by default). Each entry has a severity
level; repeated messages are collapsed into one entry with a count.

## Security

**Log & Report > Security** shows the events of the
[security profiles](guides/security-profiles/index.md).

## Settings

**Log & Report > Settings** controls session logging, retention in days,
maximum database size, logging of local traffic, event collection, and the
enrichment of entries with DNS, intrusion detection and GeoIP data.

## Dashboards

- **Dashboard > Status:** widgets for system, resources, sessions, bandwidth,
  top sources, destinations and applications, security, SD-WAN, VPN and
  updates.
- **Dashboard > Security:** charts of security events, with report export.
- Monitors for DHCP, routing, VPN and users.
