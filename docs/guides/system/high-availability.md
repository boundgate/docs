# High Availability

**Menus:** System > High Availability > Settings; System > High
Availability > Status

Two firewalls can work as a pair: a **primary** that carries the traffic and a
**backup** that takes over when the primary fails. The High Availability pages
keep the pair consistent:

- **State synchronisation** copies the session table from one firewall to the
  other over a dedicated interface, so that established connections continue
  after a takeover.
- **Configuration synchronisation** copies the selected parts of the
  primary's configuration to the backup, so that changes are made once, on the
  primary.

## Concepts

### Roles

Configuration is always made on the primary and pushed to the backup. The
backup's own **Synchronize Config** field stays empty; changes made on the
backup are overwritten by the next synchronisation of the same sections.

### Synchronisation link

Use a dedicated interface between the two firewalls for state
synchronisation, for example a direct cable on a spare port with its own small
network. State messages are not authenticated: a shared or untrusted network
could be used to insert sessions.

### Requirements

- Both firewalls run the same version (the Status page warns when they
  differ).
- Both have the same interface layout, so that synchronised configuration
  refers to the same ports.
- The web interface of the backup is reachable from the primary on the same
  port and protocol, with an administrator account for the synchronisation.

## Configure the primary

Go to **System > High Availability > Settings** on the primary.

![System > High Availability > Settings](../../assets/screenshots/system/ha-settings.png)

### General Settings

| Field | Description |
|---|---|
| Disable preempt | Advanced mode. A firewall that comes up while another is already master stays backup. Needs a reboot to take effect. |
| Disconnect dialup interfaces | While this firewall is backup, its PPP interfaces are disconnected; they reconnect when it becomes master. |
| Synchronize all states via | Interface for the state synchronisation. Choose the dedicated link. *Disabled* turns state synchronisation off. |
| Sync compatibility | Format of the state messages: *Series 26.7 or above* (default), or an older format when the peer runs an older release. Both firewalls must use the same format. |
| Synchronize Peer IP | Address of the peer on the synchronisation link. Empty: the messages are sent as multicast. |
| Defer pfsync | Advanced mode. The first packet of a session is held until the peer has confirmed the session. Adds a small delay and allows both firewalls to forward traffic at the same time. |

### Configuration Synchronization Settings

| Field | Description |
|---|---|
| Synchronize Config | Address of the backup firewall that receives the configuration. Empty on the backup. |
| Verify peer | Check the TLS certificate of the backup's web interface. On a direct link this is usually not needed. |
| Remote System Username | An administrator of the backup's web interface. |
| Remote System Password | Its password. |

### Services to synchronize

| Field | Description |
|---|---|
| Services | The configuration sections that are copied, for example *Firewall Policies*, *Local-In Policies*, *Central SNAT*, *Virtual IPs and IP Pools*, *IPsec*, *WireGuard*, *OpenVPN*, *Certificates and Authorities*, *Users and Groups*, *Intrusion Prevention and Certificate Inspection profiles*, *Threat Feeds and Geography* and *Security and Data Updates*. **Select All** and **Clear All** change the whole selection. |

Interface settings, the host name and the HA settings themselves are not
synchronised: each firewall keeps its own.

Click **Apply**.

## Configure the backup

On the backup, open the same page and set **Synchronize all states via**,
**Sync compatibility** and **Synchronize Peer IP** to match the primary.
Leave **Synchronize Config** empty.

## Synchronise

Go to **System > High Availability > Status** on the primary.

| Element | Description |
|---|---|
| Backup firewall versions | Firmware, base and kernel versions of the backup. A notice asks to update first when they differ from the primary. |
| Synchronize and reconfigure all | Copies the selected sections to the backup and applies them there. |
| Synchronize and restart all services | Copies the sections and restarts all synchronised services on the backup. |
| Service list | The services of the backup with their status; each can be started, stopped, or synchronised and restarted on its own. |

When the backup cannot be reached or the credentials are wrong, the page says
*The backup firewall is not accessible (check user credentials)*.

## Example

Two firewalls with a direct link on port5, network 198.51.100.240/30 (primary
.241, backup .242):

1. On both: configure port5 with its address and allow the web interface on
   it (administrative access HTTPS).
2. On the primary: **Synchronize all states via** *port5*, **Synchronize Peer
   IP** 198.51.100.242, **Synchronize Config** 198.51.100.242, the
   credentials of an administrator of the backup, **Services**: Select All.
   Apply.
3. On the backup: **Synchronize all states via** *port5*, **Synchronize Peer
   IP** 198.51.100.241. Apply.
4. On the primary: **Status > Synchronize and reconfigure all**.

## Verification

1. **System > High Availability > Status** on the primary lists the backup's
   versions and services without an error.
2. Create a test object on the primary, synchronise, and check that it
   appears on the backup.
3. **Log & Report > Events** (HA Events) lists state changes of the pair and
   failures of the state synchronisation.

## Limitations

- Synchronisation runs from the primary to the backup only.
- Only the selected sections are copied; interface and HA settings stay per
  firewall.
- Both firewalls must run the same version.

## Related guides

- [Backup and restore](backup-restore.md)
- [Administrators and admin profiles](administrators.md)
- [Interfaces & Zones](../interfaces-zones.md)
