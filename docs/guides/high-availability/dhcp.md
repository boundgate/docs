# DHCP on a cluster

**Menu:** System > High Availability

## What it is

The DHCP server configured on an interface (**Network > Interfaces**,
section **DHCP Server**), and the router advertisements for IPv6, run on the
primary only. The secondary stops them when it becomes secondary and starts
them when it becomes primary.

| Situation | What clients see |
|---|---|
| Normal operation | The primary hands out leases from the cluster address. |
| After a failover | The new primary starts its DHCP server on the same cluster address. Clients keep using their addresses until their next renewal, which the new primary answers. Because the leases are not copied, a client without a reservation can receive a different address then. |
| Reservations | Devices with a [reservation](../dhcp.md#reserve-addresses) always receive their reserved address, on either unit. |

The lease database is kept on each unit and is not copied to the other unit.
Give devices that must always keep the same address a reservation: the
reservation is part of the configuration and therefore known to both units.

## Related guides

- [High Availability overview](index.md)
- [Topologies](topologies/index.md)
- [DHCP](../dhcp.md)
