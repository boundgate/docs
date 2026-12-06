# Same rack

**Menu:** System > High Availability

## What it is

Both units stand next to each other, in the same rack, and are connected to each other with two heartbeat cables. The data ports of both units connect to the same WAN and LAN switches. This is the simplest cluster and the starting point for the other topologies.

![Two units with direct heartbeat cables: port7 and port8 of fw-a connect to port7 and port8 of fw-b](../../../assets/diagrams/high-availability/direct-heartbeat.svg)

## How it works

port7 and port8 of *fw-a* connect to port7 and port8 of *fw-b* with two
cables. With **Heartbeat Connection** *Direct cables (load balance)* the
two ports form one heartbeat link that spreads its traffic over both
cables. When a cable fails, both units see the link loss at the same time
and continue on the other cable; the status line shows the failed port as
disconnected.

The data ports of both units connect to the same switches: port2 to the WAN
switch, port1 to the LAN switch.

## Configuration example

| Field (both units) | Value |
|---|---|
| Heartbeat Interfaces | port7, port8 |
| Heartbeat Connection | Direct cables (load balance) |
| Monitor Interfaces | LAN, WAN |

## Result

- A failed heartbeat cable: the cluster continues on the other cable, no
  failover.
- A failed LAN or WAN cable on the primary: the monitored interface loses
  its link and the secondary takes over in less than a second.
- A failed primary: the secondary takes over after about three seconds.

## Why it works

On a direct cable both ends lose the link at the same moment, so neither
unit keeps sending on a dead cable. Through a switch this is different (see [Switched](switched.md)), which is why *Direct cables (load balance)* is only for cables that
run from unit to unit.

Use two heartbeat cables. If every heartbeat link fails while both units
are running, they no longer see each other and both take the primary role:
both answer for the cluster addresses, and traffic is disturbed until a
heartbeat link is back. Two cables on different ports make this unlikely.

## Related guides

- [Topologies overview](index.md)
- [Set up a cluster](../setup.md)
- [Monitoring and failover](../monitoring.md)
