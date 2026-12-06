# Monitoring and failover

**Menus:** System > High Availability; Dashboard (widget *HA Status*);
Log & Report > Events (HA Events); top bar > **>_** (web console)

## What it is

This page describes where the state of a cluster is shown, what makes the
cluster fail over, what happens to traffic during a failover, and how to
move the primary role by hand.

## The status page

The top of **System > High Availability** shows the state of this unit and
the members of the cluster. It refreshes every 10 seconds.

### Status line

| Element | Meaning |
|---|---|
| Role | **Primary**, **Secondary**, **Starting** (the unit has just started or is reloading) or **Standalone** (not part of a cluster). |
| This unit | Host name and device priority of this unit. |
| Heartbeat | Each heartbeat port, shown as connected or disconnected. |
| Fail over to another unit | Hands over the primary role of this unit (see [Manual failover](#manual-failover)). Replaced by **Undo failover** while active. |
| Synchronise configuration | Primary only. Sends the configuration to the secondary at once. |

### Notices

| Notice | Meaning |
|---|---|
| This unit is a secondary: its configuration comes from the primary. … | Shown on the secondary. Changes are made on the primary. |
| This unit has not joined a cluster yet. … | The unit is looking for a cluster, or waits the 60 seconds before it founds one. It takes over the configuration of a running cluster when it finds one. |
| This unit handed over its primary role (failover by an administrator). | **Fail over to another unit** is active on this unit. |
| Monitored interface without link: *interface* | A monitored interface of this unit has no link. On the primary this causes a failover. |
| Remote link monitor: not reachable: *addresses* | The remote link monitor targets that failed. |
| This unit handed over its primary role because of the remote link monitor (flip timeout running). | The unit stays out of the primary role until the flip timeout ends. |
| Unit on the heartbeat network does not join: *address*: *reason* | Another unit answers on the heartbeat but does not match. See [Troubleshooting](troubleshooting.md#units-do-not-join). |

### Member list

Both units are listed, this unit first.

| Column | Values |
|---|---|
| Member | Host name; *(this unit)* marks the unit you are signed in to. |
| Role | Primary, Secondary, Starting, Not reachable. |
| Priority | Device priority of the unit. |
| Configuration Sync | On the primary: *Source of the configuration* for itself; *In sync*, *Waiting* or *Error:* with the reason for the secondary; *Unknown* while the secondary cannot be reached. On the secondary: *In sync*, *Waiting for the primary* or *Error:* with the reason of the last configuration received. |
| Session Synchronisation | *In sync*, *Synchronising* (the session table is being transferred), *Off*. |
| Version | Boundgate version of the unit. |
| Uptime | Time since the unit started. |

Selecting a member other than this unit offers **Remove**, which removes it
from the cluster (see [Set up a cluster](setup.md#change-or-remove-a-cluster)).

## Dashboard widget

The **HA Status** widget shows the mode (*Active-Passive*), how many members
are reachable (*2 of 2 members reachable*), how many heartbeat ports are up,
and each member with its role, priority and the state of session
synchronisation. On a standalone unit it shows *Standalone (no cluster)*
with a link to **System > High Availability**. Add it with the dashboard's
widget list (see [Dashboards](../../monitoring/dashboards.md)).

## Console commands

Two commands are available in the shell of the console, over SSH and in the
[web console](../system/web-console.md):

| Command | Result |
|---|---|
| `ha status` | This unit with role, priority and demotion, the members with number, host name, role, priority and version, and any unit that does not join with the reason. |
| `ha manage <member> [<user>]` | Opens an SSH session to the other unit over the heartbeat link. `<member>` is the host name or the number shown by `ha status`; `<user>` defaults to the current user. Sign in with your own administrator password there. |

Example on the primary:

```text
# ha status
This unit: fw-a, primary, priority 200, demotion -240
  1  fw-b                           secondary    priority 100  (version)
# ha manage fw-b
```

`ha manage` is the way to reach the console of a secondary that has no
management interface. It works only on the heartbeat link and only for
administrators who may use the console.

## Events and logs

**Log & Report > Events**, type **HA Events**, lists the role changes of the
cluster (*CARP state changed to MASTER*, *BACKUP* or *INIT*, with the group
and interface, for example `10@hb0` for the heartbeat link) and problems of
the session synchronisation. See [Logs & Reports](../../monitoring/logs.md#events).

The cluster service writes its own messages, starting with `HA:`, to the
system log under the name `policy_ha`, for example:

| Message | Meaning |
|---|---|
| HA: this unit is now primary / secondary | The role of this unit changed, with the group that changed it. |
| HA: founded the cluster … | This unit founded the cluster. |
| HA: joined the cluster, configuration of *host* taken over | This unit joined. |
| HA: configuration from *host* applied | A configuration from the primary was applied. |
| HA: configuration not accepted by *host*: *reason* | The secondary refused a configuration. |
| HA: member *host* not reachable / reachable | The other unit stopped or started answering on the heartbeat. |
| HA: *host* (*address*) can not join: *reason* | A unit on the heartbeat does not match. |
| HA: link monitor: *address* not reachable, handing over the primary role | The remote link monitor caused a failover. |

These messages are sent to the remote syslog servers configured in
**Log & Report > Settings** like the other system messages.

## What triggers a failover

```mermaid
flowchart TD
    A(["Primary running"]) --> B{"Primary still sends<br/>advertisements?"}
    B -- "no (power, crash)" --> F["Secondary takes over<br/>after about 3 seconds"]
    B -- yes --> C{"Monitored interface<br/>lost its link?"}
    C -- yes --> G["Primary demotes itself,<br/>secondary takes over at once"]
    C -- no --> D{"Remote link monitor target<br/>missed threshold answers?"}
    D -- yes --> H["Primary demotes itself<br/>for the flip timeout"]
    D -- no --> E{"Fail over to another unit<br/>clicked?"}
    E -- yes --> G
    E -- no --> A
    H --> G
    classDef decision stroke:#C03E14,stroke-width:2px
    class B,C,D,E decision
```

| Trigger | Detected by | Typical time |
|---|---|---|
| Primary powered off, crashed or disconnected from everything | Missing advertisements on the heartbeat | About 3 seconds |
| Link loss on a **Monitor Interfaces** interface of the primary | The link state of the port | Less than a second |
| A **Remote Link Monitor** target does not answer | One ping every 10 seconds, **Failover Threshold** misses in a row | Threshold × 10 seconds (30 seconds by default) |
| **Fail over to another unit** | Administrator | Less than a second |

A failover does not happen when:

- an interface that is not monitored loses its link. If the primary loses
  only that network, the secondary answers for that one network and the
  event is logged (*shared addresses taken over by this secondary*); the
  rest of the cluster stays on the primary. Add every interface whose
  failure should move the cluster to **Monitor Interfaces**;
- the secondary loses a link. It is not carrying traffic; its own status
  shows the notice so the problem can be fixed before it is needed;
- the secondary itself is not ready. A unit that has not received the
  session table yet after a start does not take the primary role from a
  working primary.

## During a failover

1. The new primary takes over all cluster addresses at once, with the same
   virtual MAC address, and announces them on every network.
2. Switches update their MAC address tables from the announcement; clients
   and routers keep their ARP and neighbour entries, because the MAC address
   is the same.
3. Established firewall sessions continue from the synchronised session
   table (with **Session Synchronisation** on), including NAT.
4. The new primary starts the DHCP server and router advertisements.
5. Connections through the proxy and VPN tunnels are established again.

With **Override** off, the new primary keeps the role when the other unit
returns. With **Override** on, the unit with the higher priority takes the
role back as soon as it is ready, which is a second, short interruption.

## Manual failover

Use **Fail over to another unit** on the primary before maintenance, for
example before rebooting, moving or recabling it:

1. On the primary, go to **System > High Availability** and click **Fail
   over to another unit**. Confirm *This unit hands over its primary role
   (and stays secondary until you undo it)*.
2. The other unit becomes primary within a second. The former primary shows
   *This unit handed over its primary role (failover by an administrator)*.
3. After the maintenance, click **Undo failover** on the same unit. With
   **Override** off the roles stay as they are; with **Override** on the unit
   with the higher priority takes the role back.

The page of the former primary is now the page of a secondary: reach it
through its management interface to click **Undo failover**.

## Firmware updates

Both units must run the same version. While the versions differ, the
secondary refuses the configuration (*version … differs from ours …:
synchronisation paused*) and a unit with another version does not join.
Update both units to the same version; configuration synchronisation
resumes as soon as the versions match.

## Related guides

- [High Availability overview](index.md)
- [Troubleshooting](troubleshooting.md)
- [Logs & Reports](../../monitoring/logs.md)
- [Web console](../system/web-console.md)
