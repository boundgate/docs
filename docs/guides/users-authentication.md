# Users & Authentication

**Menu:** User & Authentication (User Definition, User Groups, Guest
Management, LDAP Servers, RADIUS Servers, Authentication Settings)

Firewall users and groups are used in [firewall policies](firewall-policy.md),
the [captive portal](captive-portal.md) and VPN access. They are separate from
the firewall's administrators and cannot log in to the web interface, SSH or
the console.

## Users

- **Local users:** password, optional one-time password (TOTP), expiry date.
- **LDAP users** and **RADIUS users:** authenticated by a server configured
  under **LDAP Servers** or **RADIUS Servers**.
- **Guest accounts:** created in **Guest Management** with sponsor, company and
  lifetime; user names and passwords can be generated.

## Groups

A firewall or guest group contains local users and remote entries: a whole
LDAP or RADIUS server, an LDAP group, or a RADIUS Class value. LDAP groups can
be browsed from the server.

## User-based policies

Users and groups can be selected in the source of a firewall policy. A policy
with users only applies to addresses where one of those users is known to be
signed in. Users are learned from:

- the [captive portal](captive-portal.md) and VPN connections;
- **logged-on user detection** for Windows Active Directory: the firewall reads
  sign-in events from the domain controllers' Security log over WinRM. No
  software is installed on the domain controllers or workstations; a
  low-privilege service account is sufficient.

**Dashboard > Firewall User Monitor** shows signed-in users and can sign them
out. The traffic log shows the user of each session.

## Planned

RADIUS over TLS, SAML, nested LDAP groups and delivery of guest credentials by
e-mail or SMS are planned.
