# Boundgate documentation

Boundgate is a free and open-source NGFW (next-generation firewall) based on
OPNsense. It organises the firewall around ordered policies between interfaces, with source NAT set on
each policy (or, in the optional Central SNAT mode, in one central table),
security profiles attached to policies and a log view per session, while
keeping the configuration format and packages of its upstream platform.

## Where to start

- [Install](getting-started/install/index.md): images, installation on hardware and on Proxmox VE, Hyper-V, VMware ESXi and KVM, first login and the [setup wizard](getting-started/setup-wizard.md).
- [Firewall Policy](guides/firewall-policy.md): how traffic through the
  firewall is allowed, denied and logged.
- [NAT](guides/central-snat.md) and
  [Local-In Policy](guides/local-in-policy.md): NAT modes, source and
  destination NAT, and traffic to the firewall itself.
- [Monitoring & Logs](monitoring-logs.md): sessions, events and dashboards.

## Conventions

- Menu paths are written as **Menu > Page**, for example
  **Policy & Objects > Firewall Policy**.
- Example addresses use the documentation ranges of RFC 5737 (IPv4, for
  example `192.0.2.0/24`) and RFC 3849 (IPv6, `2001:db8::/32`).

## Versions

Documentation is versioned per platform series. Use the version selector in
the header to switch between series; `latest` always points to the newest one.
