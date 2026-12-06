# Troubleshooting

**Menus:** System > High Availability; Log & Report > Events (HA Events);
top bar > **>_** (web console)

Start with **System > High Availability** on both units: the status line,
the notices and the member list name most problems directly. `ha status` in
the console shows the same information (see [Monitoring and
failover](monitoring.md#console-commands)).

```mermaid
flowchart TD
    A(["Cluster problem"]) --> B{"Heartbeat ports<br/>connected on both units?"}
    B -- no --> B1["Check cables, switch ports<br/>and the heartbeat VLAN"]
    B -- yes --> C{"Other unit listed<br/>in the member list?"}
    C -- no --> C1{"Notice: Unit on the heartbeat<br/>network does not join?"}
    C1 -- yes --> C2["Fix the reason shown,<br/>see Units do not join"]
    C1 -- no --> C3["Check Mode, HA Password and<br/>the virtual switch settings"]
    C -- yes --> D{"Configuration Sync<br/>shows Error?"}
    D -- yes --> D1["See Configuration<br/>synchronisation errors"]
    D -- no --> E{"Both units Primary?"}
    E -- yes --> E1["Heartbeat lost: restore it,<br/>see Both units are primary"]
    E -- no --> F["See Unexpected failovers"]
    classDef decision stroke:#C03E14,stroke-width:2px
    class B,C,C1,D,E decision
```

## Units do not join

The notice *Unit on the heartbeat network does not join:* followed by the
neighbour's address and a reason appears on the unit that tried to join.

| Reason | Cause and fix |
|---|---|
| HA password or group ID differs | The other unit refused the login: the HA password or the group ID is not the same. Enter the HA password again on both units (the group ID is part of the key derived from it). |
| no cluster service (High Availability not enabled there?) | The other unit answers on the heartbeat, but its **Mode** is **Standalone** or no HA password or heartbeat port is saved there. |
| group ID *n* differs | Set the same **Group ID** on both units. |
| group name "*name*" differs | Set the same **Group Name** on both units. Two clusters on one heartbeat network need different group IDs. |
| mode *x* differs | Set the same **Mode** on both units. |
| version *x* differs (ours *y*) | Update both units to the same Boundgate version. |
| heartbeat ports *list* differ | Select the same **Heartbeat Interfaces** on both units (same port names). |
| same host ID as this unit (cloned installation) | The second unit is a copy of the first, for example a cloned virtual machine. Install it from the image instead. |
| no identity received | The other unit answered but sent no cluster information; it may still be starting. Wait a minute; if it remains, save **System > High Availability** on that unit again. |

When the member list stays empty and no notice appears, the units do not see
each other at all:

- Check that the heartbeat ports show as connected in the status line on
  both units.
- With switches: the heartbeat ports must be in the same VLAN, untagged,
  with LACP configured on the switch only when **Heartbeat Connection** is
  *Switch with LACP*. IPv6 multicast must pass in that VLAN.
- With virtual machines: allow MAC address changes, forged transmits and
  promiscuous mode (or MAC address spoofing) on the heartbeat virtual switch
  too, see [Virtual machines](topologies/virtual-machines.md#the-virtual-mac-address).

## Configuration synchronisation errors

**Configuration Sync** shows *Error:* with a reason.

| Reason | Cause and fix |
|---|---|
| version *x* of *host* differs from ours (*y*): synchronisation paused | The units run different versions. Update the older one; synchronisation resumes by itself. |
| *host* sent a configuration but this unit is the primary | Both units consider themselves primary, usually after a heartbeat failure. Restore the heartbeat; see [Both units are primary](#both-units-are-primary). |
| checksum mismatch / not a configuration / nothing received | The transfer was incomplete. Click **Synchronise configuration** on the primary. |
| configuration could not be loaded | The secondary could not apply the configuration. Check its system log (`policy_ha`), then click **Synchronise configuration** on the primary. |

The secondary keeps its last working configuration until a new one is
accepted.

## Both units are primary

Both units show **Primary** when they can no longer see each other on the
heartbeat while both are running. Each then answers for the cluster
addresses; clients and switches see the virtual MAC address on two ports and
traffic is disturbed.

1. Restore the heartbeat link: cables, switch ports, the heartbeat VLAN.
2. As soon as the units see each other again, the election picks one
   primary and the other unit becomes secondary. The primary then sends its
   configuration to the secondary; changes made on the other unit in the
   meantime are replaced (they remain in its revisions).

Use two heartbeat ports on separate cables (and, through switches, on
separate switches) so that a single failure cannot separate the units.

## Unexpected failovers

Check **Log & Report > Events**, type **HA Events**, and the system log
messages starting with `HA:` on both units for the reason.

| Symptom | Cause and fix |
|---|---|
| Failover with *Monitored interface without link* | A monitored port lost its link, or a port that is not connected at all is monitored. Remove unused interfaces from **Monitor Interfaces**. |
| Failover with *Remote link monitor: not reachable* | The target did not answer the primary. Choose a target that answers ping reliably, raise **Failover Threshold**, or remove the link monitor when SD-WAN already handles the connection. |
| Role moves back and forth | **Override** is on and the unit with the higher priority keeps failing and returning. Turn **Override** off, fix the cause on that unit. |
| Failover during live migration of a virtual machine | The primary was paused too long. Migrate the secondary, or fail over by hand first (see [Virtual machines](topologies/virtual-machines.md#live-migration-and-snapshots)). |
| The unit that should be primary stays secondary | **Override** is off: the current primary keeps its role after a failover. This is intended. To move the role, use **Fail over to another unit** on the current primary, then **Undo failover**. |
| A unit stays out of the primary role for a long time | The flip timeout of the remote link monitor is running (notice on the status page). It ends after **Flip Timeout (minutes)**. |

## The secondary cannot be reached

The secondary has no address on the shared interfaces, so its web interface
is not reachable on the cluster addresses (those always lead to the
primary).

- Reach it through its management interface
  (**Management Interface Reservation**), with the address of that unit.
- Without a management interface, open the console of the primary (SSH or
  the web console) and run `ha manage` followed by the host name of the
  secondary.

## Changes on the secondary are not possible

Every page of the secondary except **System > High Availability** is read
only (*Read only (HA secondary)*), and the REST API answers *This unit is a
secondary of a High Availability cluster: make changes on the primary*. Make
the change on the primary; it reaches the secondary within seconds.

## Related guides

- [High Availability overview](index.md)
- [Monitoring and failover](monitoring.md)
- [Virtual machine requirements](topologies/virtual-machines.md)
- [Logs & Reports](../../monitoring/logs.md)
