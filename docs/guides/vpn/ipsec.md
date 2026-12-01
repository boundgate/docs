# IPsec

**Menus:** VPN > IPsec Tunnels; Dashboard > IPsec Monitor

## Site-to-site tunnels

Site-to-site tunnels are route-based: each tunnel has its own tunnel
interface, created automatically. Which traffic uses the tunnel is decided by
static routes and [firewall policies](../firewall-policy.md) that use the
tunnel interface.

Settings include IKEv1 or IKEv2, authentication by pre-shared key or
certificate, local and peer identifiers, phase 1 proposals and DH groups, dead
peer detection, NAT traversal and MOBIKE. Phase 2 selectors define the
networks, proposals, PFS and lifetimes.

## Remote access

Remote-access (dial-up) tunnels assign client addresses from IPv4 and IPv6
pools and can push DNS settings and split-tunnel networks.

- Authentication: IKEv2 with EAP-MSCHAPv2 (local or RADIUS users) or
  certificates; IKEv1 with XAuth.
- Each tunnel is limited to one [user group](../users-authentication.md).
  A user is only admitted if a firewall policy allows that user.
- Client profiles can be downloaded for the built-in VPN clients of common
  operating systems.

## Monitoring

**Dashboard > IPsec Monitor** shows phase 1 and phase 2 status and traffic
counters, and can bring tunnels up or down and disconnect remote users.

## Planned

A tunnel wizard and IPsec tunnels as [SD-WAN](../sd-wan.md) members are
planned.
