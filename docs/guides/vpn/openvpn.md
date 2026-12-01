# OpenVPN

**Menus:** VPN > OpenVPN (Instances, Client Overrides); Dashboard > OpenVPN Monitor

## Instances

An instance is an OpenVPN server or client, for remote access or
site-to-site, in TUN or TAP mode. Settings include listen interface, protocol
and port, certificates, tunnel networks, split or full tunnel, pushed networks
and DNS.

## Remote access

- Each instance allows one [user group](../users-authentication.md) of local,
  LDAP or RADIUS users. Users that no firewall policy allows are refused.
- Login lockout and idle logout are available.
- The client configuration is downloaded from the instance editor.

## Client overrides

Per user group, user or certificate name: block access, add networks, set DNS
or assign a fixed tunnel address.

## VPN provider as WAN

A VPN provider profile can be imported and used as a WAN gateway.

## Monitoring

**Dashboard > OpenVPN Monitor** lists sessions, users and transferred bytes
and can end sessions.

## Planned

Single sign-on with an OpenID Connect identity provider is implemented but not
yet validated and is therefore considered planned. Per-user client
certificates and a tls-crypt key option are planned.
