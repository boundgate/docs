# Boundgate documentation

Boundgate is a firewall operating system based on OPNsense. It organises the
firewall around ordered policies between interfaces, a central source NAT
table, security profiles attached to policies and a log view per session,
while keeping the configuration format and packages of its upstream platform.

!!! info "Status"
    No Boundgate release has been published yet. This documentation describes
    the 2026.12 series (platform 26.7) and is written ahead of the first
    release. Pages marked *coming soon* will be completed with that release.

## Where to start

- [Install](getting-started/install.md) and
  [Switch from OPNsense](getting-started/switch-from-opnsense.md): how a
  firewall becomes a Boundgate firewall.
- [Firewall Policy](guides/firewall-policy.md): how traffic through the
  firewall is allowed, denied and logged.
- [Central SNAT](guides/central-snat.md) and
  [Local-In Policy](guides/local-in-policy.md): source NAT and traffic to the
  firewall itself.
- [Monitoring & Logs](monitoring-logs.md): sessions, events and dashboards.

## Conventions

- Menu paths are written as **Menu > Page**, for example
  **Policy & Objects > Firewall Policy**.
- Example addresses use the documentation ranges of RFC 5737 (IPv4, for
  example `192.0.2.0/24`) and RFC 3849 (IPv6, `2001:db8::/32`).
- Features that are not available yet are marked as *planned*.

## Versions

Documentation is versioned per platform series. Use the version selector in
the header to switch between series; `latest` always points to the newest one.
