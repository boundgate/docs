# Set up a cluster

**Menus:** System > High Availability; Network > Interfaces; System >
Settings

## What it is

This page builds an active-passive cluster from two units, step by step:
the first unit (*fw-a*) is configured completely and founds the cluster, the
second unit (*fw-b*) gets only its own settings and the cluster settings,
joins, and takes over the configuration of *fw-a*. The concepts are
explained in the [High Availability overview](index.md).

## The example network

![Two units with direct heartbeat cables: fw-a is the primary, fw-b the secondary](../../assets/diagrams/high-availability/direct-heartbeat.svg)

| Item | fw-a | fw-b |
|---|---|---|
| Host name | fw-a | fw-b |
| Device Priority | 200 | 100 |
| port1 (LAN) | Cluster address 192.0.2.1/25 | the same (synchronised) |
| port2 (WAN, ISP-A) | Cluster address 203.0.113.2/24, gateway 203.0.113.1 | the same (synchronised) |
| port4 (MGMT) | 192.0.2.226/28, own address | 192.0.2.227/28, own address |
| port7, port8 | Heartbeat, direct cables to fw-b | Heartbeat, direct cables to fw-a |
| Cluster | Group Name *Office-HA*, Group ID 10, the same HA Password | the same |

Both units are the same appliance model (or virtual machines with the same
adapters, see [Virtual machine requirements](topologies/virtual-machines.md)) and run the same
Boundgate version.

## How it works

1. *fw-a* is set to **Active-Passive**. It finds no other unit on the
   heartbeat, waits 60 seconds and founds the cluster: its interface
   addresses become cluster addresses and it becomes **Primary**.
2. *fw-b* is set to **Active-Passive** with the same group, password and
   heartbeat ports. It finds *fw-a* on the heartbeat, both units check each
   other's settings and password, and exchange keys.
3. *fw-a* sends its configuration. *fw-b* keeps its host name, priority and
   management interface, takes over everything else and becomes
   **Secondary**.

From then on, every change saved on *fw-a* reaches *fw-b* within seconds.

## Configuration example

### 1. Cable the units

1. Connect port7 of *fw-a* to port7 of *fw-b*, and port8 to port8, with
   direct cables. One cable is enough; the second one keeps the heartbeat
   up when a cable or port fails.
2. Connect port4 of both units to the management network.
3. Leave the data ports (port1, port2) of *fw-b* disconnected until it has
   joined: before it joins, its own interface addresses would conflict with
   those of *fw-a*.

### 2. Prepare the first unit (fw-a)

1. Configure *fw-a* as a standalone firewall: run the
   [setup wizard](../../getting-started/setup-wizard.md) with the host name
   *fw-a*, then configure the interfaces, policies, NAT, VPNs and everything
   else. The LAN and WAN interfaces need **Manual** (static) addresses: only
   static addresses become cluster addresses.
2. Add the management interface. Go to **Network > Interfaces**, create an
   interface on *port4* with the **Name** *MGMT*, **Addressing mode**
   **Manual**, **IP/Netmask** `192.0.2.226/28`, and **Administrative
   Access** HTTPS (and SSH or PING if needed). Save.

    !!! note "Same management interface on both units"
        The management interface is reserved per unit, but it must be the same
        interface entry on both units: the same port and the same name, added
        in the same order. On new units, add it first, right after the setup
        wizard, before any other interface.

3. Leave port7 and port8 unassigned. **System > High Availability** lists
   only ports that are not assigned to an interface as heartbeat ports.

### 3. Enable High Availability on fw-a

Go to **System > High Availability** on *fw-a*. The page shows the cluster
status at the top and the settings below.

**Cluster Settings**

| Field | Value | Description |
|---|---|---|
| Mode | Active-Passive | **Standalone**: a single firewall, the other fields are hidden. **Active-Passive**: the unit is a member of a cluster; the primary forwards all traffic, the secondary takes over when it fails. |
| Group Name | Office-HA | 1 to 32 letters, digits, dots, dashes or underscores. The same on both units. |
| Group ID | 10 | 1 to 255, the same on both units. Separates clusters on the same networks; the cluster addresses use the virtual MAC address `00:00:5e:00:01:` with the group ID in hexadecimal (`0a` for 10). |
| HA Password | (8 to 128 characters) | The same on both units. Only a key derived from it is stored; the field stays empty after saving (*Leave empty to keep the stored password*). Changing the group ID needs the password again, because the group ID is part of the key. |
| Device Priority | 200 | This unit only, 0 to 255 (default 128). The unit with the higher priority becomes the primary. |
| Override | Off | Cluster setting, the same on every unit. **On**: the unit with the highest priority always takes the primary role back when it returns. **Off**: after a failover the new primary keeps the role. See [Election order](index.md#election-order). |
| Management Interface Reservation | MGMT | This unit only. An interface with its own address that is never shared or failed over and keeps its own settings during synchronisation. **None**: no management interface. It cannot be a monitored interface. |

**Heartbeat**

| Field | Value | Description |
|---|---|---|
| Heartbeat Interfaces | port7, port8 | The heartbeat ports, chosen from the Ethernet ports that are not assigned to an interface. One port is enough, more add redundancy. They must have the same names on both units. |
| Heartbeat Connection | Direct cables (load balance) | **Direct cables (load balance)**: the ports connect the units directly; traffic is spread over all of them. **Switch with LACP**: the ports form an LACP group with the switch. **Switch without LACP (failover in port order)**: one port at a time, in the listed order. See [Topologies](topologies/index.md). |

**Failover**

| Field | Value | Description |
|---|---|---|
| Monitor Interfaces | LAN, WAN | Physical ports and aggregates only. The primary hands over its role when one of them loses its link; an aggregate loses its link when all its members are down. VLAN and VPN interfaces have no link of their own: monitor the port or aggregate that carries them. |
| Remote Link Monitor | 203.0.113.1 | Addresses the primary pings, one per row (**Add address**), for example the ISP gateway. When one of them stops answering, the primary hands over its role. Empty: no remote link monitor. |
| Failover Threshold | 3 | Shown when a remote link monitor address is set. Missed answers in a row before the primary hands over; one ping every 10 seconds, so 3 means about 30 seconds. 1 to 60. |
| Flip Timeout (minutes) | 60 | Shown when a remote link monitor address is set. After a failover caused by the remote link monitor, the unit stays out of the primary role this long, so a flapping link does not move the role back and forth. 1 to 1440. |
| Session Synchronisation | On | Firewall sessions, including NAT, are copied to the other unit so connections continue after a failover. |

Click **Save**. Changing the mode, the group ID, the HA password, the
priority, the heartbeat ports or the management interface reloads all
services of the unit, which interrupts its traffic for a moment; the other
fields apply without a reload.

The panel on the right (**Info**) summarises how the cluster works and links
to **Network > Interfaces**.

After saving, the status at the top shows the notice *This unit has not
joined a cluster yet*. After 60 seconds without another unit, *fw-a* founds
the cluster: the role changes to **Primary**, and the interface editor shows
*Cluster Address* instead of *IP/Netmask* for every interface except the
management interface.

### 4. Prepare the second unit (fw-b)

1. Install *fw-b* with the same Boundgate version. Run the setup wizard with
   the host name *fw-b*. The LAN and WAN settings of the wizard are replaced
   when *fw-b* joins.
2. Add the management interface exactly as on *fw-a*: interface on *port4*,
   **Name** *MGMT*, **IP/Netmask** `192.0.2.227/28`, administrative access
   HTTPS. Use this address for the next steps.
3. Leave port7 and port8 unassigned.

### 5. Join fw-b to the cluster

Go to **System > High Availability** on *fw-b* (through `https://192.0.2.227`)
and set:

| Field | Value |
|---|---|
| Mode | Active-Passive |
| Group Name | Office-HA |
| Group ID | 10 |
| HA Password | the same as on fw-a |
| Device Priority | 100 |
| Management Interface Reservation | MGMT |
| Heartbeat Interfaces | port7, port8 |
| Heartbeat Connection | Direct cables (load balance) |

The failover settings do not need to be entered: they arrive with the
configuration of *fw-a*. Click **Save**.

Within about a minute *fw-b* finds *fw-a* on the heartbeat, joins, receives
the configuration and reloads. Its role changes to **Secondary**, the
status shows *This unit is a secondary: its configuration comes from the
primary*, and every other page shows the badge *Read only (HA secondary)*.

### 6. Connect the data ports

Connect port1 and port2 of *fw-b* to the LAN and WAN switches. The secondary
does not answer for the cluster addresses, so it does not disturb the
primary.

## Result

**System > High Availability** on *fw-a*:

- Status line: **Primary**, *This unit: fw-a · Priority 200*, *Heartbeat:*
  port7 and port8 shown as connected.
- Member list:

| Member | Role | Priority | Configuration Sync | Session Synchronisation | Version |
|---|---|---|---|---|---|
| fw-a (this unit) | Primary | 200 | Source of the configuration | In sync | (version) |
| fw-b | Secondary | 100 | In sync | In sync | (the same version) |

On *fw-b* the same list shows *fw-b (this unit)* as **Secondary** with
**Configuration Sync** *In sync*. **User menu > Configuration > Revisions**
on *fw-b* lists the revision *High Availability: configuration from fw-a*.

To check the synchronisation, change something on *fw-a*, for example add an
address object, and open the same page on *fw-b*: it appears within a few
seconds.

The **HA Status** widget on the dashboard shows the mode *Active-Passive*,
both members with their roles, *2 of 2 members reachable* and the heartbeat
ports. See [Monitoring and failover](monitoring.md).

## Why it works

### Founding and joining

A unit that has not joined a cluster is demoted: it never wins the
election against a running cluster, and its interface addresses stay
ordinary addresses so they do not compete for the virtual MAC address. If it
sees no other unit of its group for 60 seconds, it founds the cluster.
When two new units start at the same time, the one with the higher priority
founds the cluster (with equal priorities, the one on which High
Availability was enabled first), and the other one joins it.

The joining unit always takes the configuration of the cluster, whatever its
priority: the configuration on *fw-a* is never replaced by the near-empty
configuration of a new *fw-b*.

### What fw-b keeps

When the configuration of *fw-a* arrives, *fw-b* puts back its own host
name, its own High Availability settings of this unit (device priority and
management interface reservation) and the interface entry of its
management interface before it saves and applies the result. Everything
else is the configuration of *fw-a*, including the administrators, the
certificates and the cluster settings.

### Why the data ports wait

Before *fw-b* joins, the addresses from its setup wizard are ordinary
addresses. Connected to the LAN, its LAN address could be the same as an
address in use there. After joining, it has the cluster addresses of *fw-a*,
which only the primary answers for.

## Change or remove a cluster

| Task | How |
|---|---|
| Change a cluster setting (monitored interfaces, link monitor, session synchronisation, override, heartbeat connection) | On the primary; it is synchronised to the secondary. |
| Change the HA password | On the primary. Both units create new keys and stay connected. A unit that was switched off during the change no longer matches: enter the new password on it and it joins again. |
| Change the priority or the management interface of a unit | On that unit, through its management interface. |
| Take a unit out of the cluster | Set its **Mode** to **Standalone** and save, then disconnect its data ports: it keeps the cluster's configuration and addresses as ordinary addresses. On the remaining unit, select the old member in the list and choose **Remove**. |

## Limitations

- A cluster has two units.
- Secondary IP addresses and additional IPv6 addresses of an interface are
  not cluster addresses: they are configured on both units. Use only the
  main IPv4 address and the static IPv6 address on clustered interfaces.
- Interfaces with an address from DHCP or PPPoE are not shared.

## Related guides

- [High Availability overview](index.md)
- [Topologies](topologies/index.md)
- [Interfaces & Zones](../interfaces-zones.md)
- [Setup wizard](../../getting-started/setup-wizard.md)
