# Users & Authentication

**Menu:** User & Authentication (User Definition, User Groups, Guest
Management, LDAP Servers, RADIUS Servers, Authentication Settings);
Dashboard > Firewall User Monitor

Firewall users are the people who use the network: employees, contractors,
visitors. The firewall authenticates them when they sign in to a VPN, to the
[captive portal](captive-portal.md) or to the web filter, and it can
recognise them on their computers through
[logged-on user detection](users-authentication/user-identity.md). Once a user
is known on an address, [firewall policies](firewall-policy.md) can allow or
deny traffic by user and user group instead of by address alone.

Firewall users are separate from the administrators of the firewall
(**System > Administrators**). A firewall user can never log in to the web
interface, SSH or the console, even when the password is the same.

## Building blocks

| Object | Menu | Purpose |
|---|---|---|
| Users | User & Authentication > User Definition | Individual accounts: local users with a password stored on the firewall, or remote users whose password is checked by an LDAP or RADIUS server. |
| User groups | User & Authentication > User Groups | What policies, VPNs and the captive portal refer to. A group lists users, whole directory servers or directory groups (LDAP group, RADIUS Class), or holds guest accounts. |
| Guest accounts | User & Authentication > Guest Management | Temporary accounts of a guest group, created in batches with generated names and passwords. |
| LDAP servers | User & Authentication > LDAP Servers | Directory servers, for example Windows Active Directory, that check passwords and provide group membership. Active Directory servers can also detect logged-on users. |
| RADIUS servers | User & Authentication > RADIUS Servers | RADIUS servers that check passwords and return a Class attribute used as group. |
| Authentication settings | User & Authentication > Authentication Settings | The timeout of identified users that have no lifetime of their own. |

## How a user is authenticated

When someone signs in with a user name and password, the firewall checks, in
this order:

1. **User Definition.** If a user of that name exists, it decides: a local
   user is checked against the stored password (and the two-factor code), a
   remote user against its LDAP or RADIUS server. A disabled or expired user
   is refused.
2. **Remote entries of user groups.** If no user of that name exists, the
   LDAP and RADIUS servers named in user groups are asked in turn. The first
   server that accepts the password admits the user.

The user then belongs to every group that lists it as a member, and to every
group with a remote entry that matches the server that checked the password
(and, for directory groups, the user's LDAP groups or RADIUS Class).
A failed sign-in always takes about two seconds, however many servers were
asked, and every server's answer is written to the log.

Only the servers named in users and user groups are used for firewall users.
The servers configured for the administrator login (**System > Settings**)
are independent of them.

## Where users and groups are used

| Feature | What it uses |
|---|---|
| [Firewall Policy](firewall-policy.md) | Users and user groups in the source of a policy: the policy only matches addresses where one of them is signed in. |
| [IPsec](vpn/ipsec/remote-access.md) dial-up tunnels | One user group per tunnel; local members sign in with EAP-MSCHAPv2 when the group allows IPsec IKEv2 EAP. |
| [OpenVPN](vpn/openvpn.md) | One user group per remote-access instance. |
| [WireGuard](vpn/wireguard.md) | Device peers linked to a user; allowed user groups per interface. |
| [Captive Portal](captive-portal.md) | All firewall users, or only the members of selected groups, may sign in. |
| Web filter | User groups for the authenticate and override actions. |
| System > Administrators | Remote administrators are matched through a user group with remote entries. |

## Guides

- [Users and groups](users-authentication/users-groups.md): local and remote
  users, two-factor authentication, user groups with directory members,
  guest accounts.
- [LDAP and RADIUS servers](users-authentication/ldap-radius.md): connecting
  Active Directory, other LDAP directories and RADIUS servers.
- [User identity](users-authentication/user-identity.md): how users are
  recognised on their addresses, logged-on user detection for Active
  Directory, and policies by user and group.
- [Authentication settings](users-authentication/settings.md).
- [Captive Portal](captive-portal.md): sign-in page on an interface.
