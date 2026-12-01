# SD-WAN

**Menu:** Network > SD-WAN (SD-WAN Zones, SD-WAN Rules, Performance SLAs)

SD-WAN combines several WAN links into one zone, measures the health of each
link and selects a link for each new session according to rules. Sessions are
moved away from a link that fails.

## SD-WAN zones and members

A member is an interface with its gateway (IPv4 and/or IPv6), with cost,
priority, weight, volume ratio and spillover settings. A default zone always
exists.

- [Firewall policies](firewall-policy.md) and [Central SNAT](central-snat.md)
  use the zone as an interface. A member interface cannot be used directly in
  policies.
- Static routes, including the default route, can point to a zone.

## Performance SLAs

Health checks per member using ping, HTTP(S), DNS or TCP connect, with
interval, timeout, number of probes, failure and recovery times. SLA targets
can be set for latency, jitter and packet loss. Measurements are shown as
charts per member.

## SD-WAN rules

Rules are evaluated in order when a session starts; the first match decides.
A rule matches source, destination, service, internet service and ToS, and
selects a member with one of these strategies:

- **Manual:** a fixed member order.
- **Best quality:** the member with the best measured quality.
- **Lowest cost:** the cheapest member that meets the SLA, optionally with
  load balancing.

Sessions that match no rule are load-balanced by the implicit rule (source IP,
sessions, spillover, volume or source-destination).

A recovered member is used again after a hold-down time. An **SD-WAN** widget
is available on **Dashboard > Status**.

## Planned

Application-based steering, VPN tunnels as SD-WAN members, users and groups in
rules, DSCP marking and HA synchronisation are planned.
