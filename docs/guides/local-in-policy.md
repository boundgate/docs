# Local-In Policy

**Menu:** Policy & Objects > Local-In Policy

Local-In policies control traffic addressed to the firewall itself, such as
management access and VPN connections. Traffic *through* the firewall is
handled by [Firewall Policy](firewall-policy.md).

## Management access

Management services are opened per interface with the **Administrative
access** setting in **Network > Interfaces** (HTTPS, HTTP redirecting to
HTTPS, SSH, PING, SNMP; separately for IPv4 and IPv6). System services that are
in use, such as DHCP, DNS, NTP and VPN listeners, are allowed automatically.

## Local-In policies

Local-In policies are evaluated in order; the first match decides.

- **DENY** drops the matching traffic.
- **ACCEPT** does not open a service; it exempts the matching traffic from
  later DENY policies.

Each policy matches interface, IP version, source (can be negated),
destination (the firewall or one of its addresses), service and schedule, and
can carry a [Geo Blocking](security-profiles/geo-blocking.md) profile.

## Settings

- Enable or disable Local-In policies.
- Implicit deny: the system default, or **Strict** (deny everything not
  explicitly allowed).
- Logging of implicitly denied traffic.
- A Geo Blocking profile for traffic to the firewall on selected interfaces.
- **Block port scanners:** temporarily blocks sources that hit too many
  distinct blocked ports within a time window (off by default).

## Protection against lock-out

Changes are applied with a 60-second rollback timer: if the change is not
confirmed, the previous configuration is restored.
