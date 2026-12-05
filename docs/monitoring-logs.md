# Monitoring & Logs

**Menus:** Dashboard; Log & Report

The firewall shows its state on dashboards and monitors, and keeps its
traffic, events and security verdicts in a local log database.

| Page | Menu | Guide |
|---|---|---|
| Status dashboard | Dashboard > Status | [Dashboards](monitoring/dashboards.md#status-dashboard) |
| Security dashboard | Dashboard > Security | [Dashboards](monitoring/dashboards.md#security-dashboard) |
| Firewall User Monitor | Dashboard > Firewall User Monitor | [Firewall User Monitor](monitoring/firewall-user-monitor.md) |
| Detected Devices | Dashboard > Detected Devices | [Detected Devices](monitoring/detected-devices.md) |
| DHCP, Routing, Traffic Shaping and Load Balance monitors | Dashboard > ... Monitor | [Monitors](monitoring/monitors.md) |
| WiFi Clients | Dashboard > WiFi Clients | [WiFi Controller](guides/wifi-controller/managed-aps-clients.md#wifi-clients) |
| IPsec, OpenVPN and WireGuard monitors, VPN map | Dashboard > ... Monitor, VPN Map | [VPN monitors and VPN Map](guides/vpn/monitors.md) |
| Forward and local traffic | Log & Report > Forward Traffic, Local Traffic | [Logs and reports](monitoring/logs.md#traffic-logs) |
| Events | Log & Report > Events | [Logs and reports](monitoring/logs.md#events) |
| Security events | Log & Report > Security | [Logs and reports](monitoring/logs.md#security) |
| Rankings | Log & Report > Top Views | [Logs and reports](monitoring/logs.md#top-views) |
| Log settings | Log & Report > Settings | [Logs and reports](monitoring/logs.md#settings) |

## Where to start

- **Is the firewall healthy?** The Status dashboard: resources, interfaces,
  SD-WAN members and pending updates.
- **Why is a connection blocked?** Forward Traffic, filtered by the client
  address and the action *deny*; **Why denied** in the log details names the
  reason.
- **What did the security profiles stop?** The Security dashboard, then the
  security log for the details.
- **Who is on the network?** The Firewall User Monitor for signed-in users,
  Detected Devices for all devices.
- **What changed?** Events (System Events) lists configuration changes with
  the administrator; the configuration revisions show the exact difference
  ([Backup and restore](guides/system/backup-restore.md#compare-and-undo-changes-revisions)).
