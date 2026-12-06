---
description: "High Availability in Boundgate: two firewalls as an active-passive cluster with shared addresses, a heartbeat link, configuration and session synchronisation."
---

# High Availability overview

**Menus:** System > High Availability; Dashboard (widget *HA Status*);
Log & Report > Events (HA Events)

High Availability (HA) joins two Boundgate units into a **cluster** that
behaves like one firewall. One unit, the **primary**, carries all traffic.
The other, the **secondary**, has the same configuration and a copy of the
session table and takes over within seconds when the primary fails, loses a
monitored link or can no longer reach the internet.

| Page | Content |
|---|---|
| High Availability overview (this page) | What a cluster is, how the units find each other, shared addresses, heartbeat, configuration and session synchronisation, what each unit keeps for itself |
| [Set up a cluster](setup.md) | Step by step from two new units to a running cluster, every field of **System > High Availability** |
| [Topologies](topologies/index.md) | Which design to use for what you have, and one page per topology: same rack, switched, two ISPs, MLAG core with two ISPs, virtual machines on two hosts or one host |
| [DHCP on a cluster](dhcp.md) | DHCP server and router advertisements on the primary, leases and reservations after a failover |
| [Monitoring and failover](monitoring.md) | Status page, dashboard widget, console commands, events, what triggers a failover and what happens during one |
| [Troubleshooting](troubleshooting.md) | Units that do not join, synchronisation errors, unexpected failovers, a step-by-step chart |

## What it is

A cluster consists of two units of the same kind: two appliances with the
same port layout, or two virtual machines with the same number of network
adapters. Both run the same Boundgate version. They are connected by one or
more dedicated **heartbeat** ports and are attached to the same networks
with their other ports.

The cluster works **active-passive**:

- The **primary** owns every interface address of the cluster and forwards,
  inspects and logs all traffic.
- The **secondary** carries no traffic. It receives every configuration
  change and every session from the primary, watches it over the heartbeat
  and takes over its role when needed.

Clients, servers and routers on the attached networks see one firewall with
one address and one MAC address per network. They need no change when the
role moves from one unit to the other.

![Two units with direct heartbeat cables: fw-a is the primary, fw-b the secondary; both connect to the WAN switch and the LAN switch](../../assets/diagrams/high-availability/direct-heartbeat.svg)

## How it works

### Cluster identity: mode, group and HA password

Each unit gets the same four cluster settings on **System > High
Availability**:

| Setting | Purpose |
|---|---|
| Mode | **Active-Passive** turns the unit into a cluster member; **Standalone** is a single firewall. |
| Group Name | A name for the cluster, for example *Office-HA*. Units only join when the names match. |
| Group ID | A number from 1 to 255. It separates clusters that share a network and is part of the virtual MAC address (below). |
| HA Password | 8 to 128 characters. Units prove to each other that they know it before they exchange anything else. |

Together with the same **Heartbeat Interfaces**, matching settings are all a
unit needs to join: there is no join code, no list of peer addresses and no
administrator account of the other unit. Each unit also has a **Device
Priority** of its own (0 to 255, default 128): the unit with the higher
priority becomes the primary.

### Shared addresses and the virtual MAC address

The interfaces of a cluster have no address of their own on each unit. The
address entered on an interface, for example 192.0.2.1/25 on the LAN, is the
**Cluster Address**: it belongs to the cluster and is answered by whichever
unit is primary. The interface editor labels the field *Cluster Address* on
a clustered unit.

The primary answers for the cluster addresses with a **virtual MAC
address**, `00:00:5e:00:01:` followed by the group ID in hexadecimal: for
group ID 10 this is `00:00:5e:00:01:0a`. Because the MAC address does not
change when the role moves, the ARP and neighbour caches of clients and
routers stay valid across a failover. The new primary announces itself at
once (gratuitous ARP for IPv4, unsolicited neighbour advertisement for IPv6)
and then sends an advertisement every second from the virtual MAC address,
which keeps the MAC address tables of the switches pointing to it.

The secondary has only an IPv6 link-local address on the shared interfaces.
It does not answer for the cluster addresses and cannot be reached on them.

### Heartbeat

The heartbeat ports connect the units directly (cables) or through an
isolated network. They are bundled into one heartbeat link, which carries:

- the **advertisements** that decide which unit is primary,
- the **cluster communication**: joining, status, and the configuration
  sent by the primary, over SSH with keys exchanged at join time,
- **session synchronisation**.

The heartbeat ports are not assigned to an interface and get no address that
you configure: the units use IPv6 link-local addresses on them, created
automatically. One port is enough; a second port on another cable adds
redundancy. How the ports are bundled is set with **Heartbeat Connection**:
*Direct cables (load balance)* spreads the traffic over all ports, *Switch
with LACP* forms an LACP group with a switch, and *Switch without LACP
(failover in port order)* uses one port at a time in the listed order.

The heartbeat must run on a trusted network: a direct cable or a switch
VLAN used for nothing else. Session synchronisation has no protection of its
own against forged messages.

### Joining a cluster

```mermaid
flowchart TD
    A(["Save Active-Passive with group,<br/>HA password and heartbeat ports"]) --> B{"Another unit of this group<br/>on the heartbeat?"}
    B -- "no, for 60 seconds" --> F["This unit founds the cluster<br/>and becomes primary"]
    B -- yes --> C{"Group ID, group name, mode,<br/>version, heartbeat ports and<br/>HA password match?"}
    C -- no --> N["Not joined: the reason is shown<br/>on both units"]
    C -- yes --> D{"Is the other unit already<br/>part of a cluster?"}
    D -- yes --> J["This unit takes over the cluster's<br/>configuration and becomes secondary"]
    D -- "no, both are new" --> P["The unit with the higher priority<br/>founds the cluster, the other joins it"]
    classDef decision stroke:#C03E14,stroke-width:2px
    class B,C,D decision
```

A unit that is not part of a cluster yet never takes the primary role from
a running cluster. When it finds a unit of the same group that already
belongs to a cluster, it **takes over the cluster's configuration**,
whatever its own priority; only its host name, its device priority and its
management interface are kept. The configuration it had before is kept as a
revision (**User menu > Configuration > Revisions**).

Until a unit has joined or founded a cluster, its interface addresses stay
ordinary addresses of that unit. They become cluster addresses when it joins
or founds the cluster; the unit reloads its services at that moment.

### Configuration synchronisation

All changes are made on the primary. After every saved change (two seconds
after the last of several quick changes) the primary sends its complete
configuration to the secondary over the heartbeat. The secondary checks it,
keeps its own settings, saves it as a revision named *High Availability:
configuration from* followed by the primary's host name, and applies it.

The primary also compares a checksum of the configuration with the
secondary every five minutes and sends it again when they differ.
**Synchronise configuration** on **System > High Availability** sends it at
once.

| Synchronised (the same on both units) | Kept on each unit |
|---|---|
| Everything else: interfaces and their cluster addresses, zones, routes, SD-WAN, firewall policies, NAT, objects, security profiles, VPNs, users and administrators, certificates, DNS, DHCP, WiFi, logging settings, and the cluster settings (mode, group, HA password, override, heartbeat, monitored interfaces, link monitors, session synchronisation) | Host name, Device Priority, Management Interface Reservation and the interface settings of that management interface (its address and gateway) |

Files that are not part of the configuration are not copied: logs, reports,
DHCP leases and the downloaded security databases stay on each unit.

### Read-only secondary

A secondary takes its configuration from the primary, so it does not accept
changes. Every page except **System > High Availability** opens read only
with the badge *Read only (HA secondary)*, and the REST API refuses changes
with *This unit is a secondary of a High Availability cluster: make changes
on the primary* followed by the primary's host name. On **System > High
Availability** the secondary still accepts its own settings, such as its
device priority and management interface.

### Session synchronisation

With **Session Synchronisation** on (the default), the primary copies every
firewall session to the secondary as it is created, updated and removed:
TCP, UDP and ICMP sessions, including their NAT translations. After a
failover the new primary already knows the sessions, so established
connections continue without being reset.

Sessions that depend on a process running on the primary start again after
a failover: connections inspected by the proxy (for example AntiVirus and
Web Filter in proxy mode), intrusion prevention's view of a connection, and
VPN tunnels, which are established again with their peers.

### Management interface reservation

Each unit can reserve one interface as its **management interface**: an
interface with an address of its own (and a gateway if needed) on a
management network. It is never shared, never moves with a failover and
keeps its settings when the configuration is synchronised. It is the only
way to reach the web interface of the secondary, which has no address on the
shared interfaces. Without one, the secondary is reached from the primary's
console with `ha manage` (see [Monitoring and
failover](monitoring.md#console-commands)).

### Services on the primary only

The DHCP server and the IPv6 router advertisements of the interfaces run on
the primary only; the secondary starts them when it becomes primary. See
[DHCP on a cluster](dhcp.md).

## Requirements

- Two units with the same port names: the same appliance model, or virtual
  machines with the same number and order of network adapters. The
  configuration refers to ports by name, so a port must mean the same
  network on both units.
- The same Boundgate version on both units. A unit with another version does
  not join, and configuration synchronisation pauses while the versions
  differ.
- At least one free port on each unit for the heartbeat, with the same name
  on both units, not assigned to an interface.
- Static addresses on the interfaces that carry traffic through the
  cluster: only static IPv4 and IPv6 addresses become cluster addresses.
  Internet connections that get their address by DHCP or PPPoE cannot be
  shared by a cluster.
- Every network the cluster serves is attached to both units, with the
  same VLANs.
- Each unit is installed on its own. A copy of an installed unit (for
  example a cloned virtual machine) has the same host ID as the original and
  is refused with *same host ID as this unit (cloned installation)*.

## Why it works

### Election and failover

The cluster uses the Common Address Redundancy Protocol (CARP) of the
operating system on every shared interface and on the heartbeat link. Each
unit sends an advertisement every second; the unit that advertises the
better value is master and owns the addresses. The device priority sets that
value: priority *p* is advertised as a skew of 255 - *p*, and the lower skew
wins, so priority 200 beats priority 100. All shared interfaces of a cluster
use the group ID as their CARP group and the virtual MAC address
`00:00:5e:00:01:<group ID>`.

The advertisements on the heartbeat decide the role of the whole unit. They
are authenticated with a key derived from the HA password, so only units
that know it take part. When the unit becomes master there, it takes over
all its shared addresses at once, not interface by interface. A unit that
stops advertising (power loss, crash, all links down) is replaced after about
three missed advertisements, around three seconds.

The failover triggers work by lowering the advertised value of the current
primary (a *demotion*) so that the other unit wins the election:

| Reason | Effect |
|---|---|
| A monitored interface loses its link | The unit is demoted until the link is back |
| A remote link monitor target stops answering | The unit is demoted for the flip timeout |
| **Fail over to another unit** on the status page | The unit is demoted until **Undo failover** |
| The unit has not joined a cluster yet | Demoted until it belongs to a cluster |
| Session table not yet received after start | Demoted until the bulk transfer of the sessions is complete |

**Override** decides what happens when the unit with the higher priority
comes back. Off (the default): the new primary raises its own value after a
failover, so it keeps the role and the returning unit becomes secondary;
the cluster changes roles only once. On: the unit with the higher priority
always takes the role back.

#### Election order

**Override** is a cluster setting: it is set on the primary and synchronised,
so it is always the same on every unit. The units compare, in this order:

| Step | Override on | Override off (default) |
|---|---|---|
| 1 | **Health**: a unit without demotion wins against a demoted one. Demotions add up, so a unit with two failure reasons loses against a unit with one. | The same. |
| 2 | **Device Priority**: the higher priority wins. | **Current primary**: the healthy primary keeps the role, whatever its priority. |
| 3 | **Already primary**: with equal health and priority, the current primary keeps the role. | **Device Priority**: decides only when there is no healthy primary, for example when both units start or after the primary failed. |
| 4 | **First to start**: when equal units start at the same time, the first to send an advertisement becomes primary. | The same. |

Examples, with *fw-a* priority 200 and *fw-b* priority 100:

| Event | Override on | Override off |
|---|---|---|
| *fw-a* fails, *fw-b* takes over, *fw-a* returns | *fw-a* becomes primary again (a second, short failover) | *fw-b* stays primary, *fw-a* is secondary |
| *fw-b* is primary and loses a monitored interface | *fw-a* becomes primary | *fw-a* becomes primary |
| Both units have priority 150 | The unit that is primary stays primary | The same |

Use the same priority on both units when the role should never move back
by itself; use different priorities with **Override** on when one unit should
be primary whenever it is healthy.

### Keys instead of passwords

Neither unit stores the HA password. On save it is turned into a 256-bit key
with PBKDF2-HMAC-SHA256 (600 000 rounds, the group ID as salt); the CARP key
of the heartbeat and the password of the join account are derived from that
key. When two units meet on the heartbeat, each logs in to the other's join
account with the derived password; a unit only becomes a member through its
own successful login, so keys are never taken from an unauthenticated
answer. During the join the units exchange their SSH keys; from then on the
cluster communication uses only these keys, on a dedicated SSH service that
listens on the heartbeat link only.

Changing the HA password on the primary creates new keys on both units. The
units keep the previous key until both accept the new one, so the cluster
stays connected during the change.

### Local-In rules for the cluster

Clustered units add their own implicit Local-In rules: on the heartbeat link
only CARP, session synchronisation and the cluster's TCP ports 703 and 8001
from IPv6 link-local addresses are accepted. The CARP advertisements on the shared
interfaces are allowed in both directions and leave the unit without routing,
so they always reach the other unit on the same network. These rules are
listed in the group *Implicit - Other* of the
[Local-In policy](../local-in-policy.md).

## Limitations

- A cluster runs in active-passive mode: the secondary does not carry
  traffic.
- Interfaces with an address from DHCP or PPPoE are not shared.
- The secondary has no address on the shared interfaces; its web interface
  is reachable only through its management interface.
- Proxy-inspected connections and VPN tunnels are established again after a
  failover.

## Related guides

- [Interfaces & Zones](../interfaces-zones.md)
- [Local-In Policy](../local-in-policy.md)
- [Backup & Restore](../system/backup-restore.md)
- [Logs & Reports](../../monitoring/logs.md)
