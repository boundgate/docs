# WireGuard

**Menus:** VPN > WireGuard (Interfaces, Peers); Dashboard > WireGuard Monitor

## Interfaces

A WireGuard interface has a listen port, tunnel addresses and a key pair
generated on the firewall (keys can be rotated). It also holds the defaults for
remote-access devices and the user groups allowed to connect.

## Peers

There are two peer types:

- **Remote access device:** a phone or computer. A peer can be linked to a
  local, LDAP or RADIUS user, so that
  [firewall policies](../firewall-policy.md) can match it by user; the peer is
  suspended when the user is disabled.
- **Site-to-site:** another WireGuard endpoint with networks behind it.

Each peer has its public key, an optional pre-shared key, tunnel addresses,
allowed networks, endpoint and keepalive.

**Add device** creates a configuration that is shown as a QR code or
downloaded as a file. The peer list shows when a device configuration is out of
date. Peer configurations can also be imported.

## VPN provider as WAN

A configuration from a VPN provider can be imported and used as a WAN gateway.

## Planned

WireGuard interfaces as [SD-WAN](../sd-wan.md) members and static routes to
WireGuard interfaces are planned.
