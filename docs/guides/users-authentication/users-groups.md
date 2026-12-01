# Users and groups

**Menus:** User & Authentication > User Definition; User & Authentication >
User Groups; User & Authentication > Guest Management

Users and user groups describe who may use the network. Groups are what the
rest of the configuration refers to: a [firewall policy](../firewall-policy.md)
allows a group, a VPN admits a group, the
[captive portal](../captive-portal.md) can be restricted to groups. Users are
added to groups individually, or a group admits the users of a directory
server as a whole, so that people do not have to be created on the firewall
one by one.

## Concepts

### User types

| Type | Password checked by | Typical use |
|---|---|---|
| Local User | The firewall (stored as an Argon2id hash) | Small sites, service accounts, contractors, users who need two-factor authentication on the firewall |
| Remote LDAP User | An [LDAP server](ldap-radius.md#ldap-servers), for example Active Directory | A directory user who needs settings of their own on the firewall, for example an expiry date or a WireGuard peer |
| Remote RADIUS User | A [RADIUS server](ldap-radius.md#radius-servers) | As for LDAP, with a RADIUS server |

A remote user only needs to be created when the user must be referred to by
name: in a policy, a WireGuard peer or a remote administrator. Otherwise it
is enough to add the directory server, or a group of the directory, to a
user group: everyone the server accepts is then admitted with that group.

### Group types

| Type | Members |
|---|---|
| Firewall | Users of User Definition, and **remote groups**: every user of an LDAP or RADIUS server, or only the members of a directory group. |
| Guest | The guest accounts created in **Guest Management**. The group defines how the accounts are named, their password and their lifetime. |

A user's groups are worked out at every sign-in: the groups that list the
user, the guest group of a guest account, and the groups whose remote entry
matches the server that accepted the password and the groups the server
returned for the user (LDAP group membership or RADIUS Class).

### Factory objects

A new firewall has the local user **guest** with a random password nobody
knows, and the firewall group **Guest-group** with that user as member. Both
can be deleted when nothing refers to them.

## User Definition

![User & Authentication > User Definition](../../assets/screenshots/users-authentication/users-list.png)

| Column | Content |
|---|---|
| Name | User name; the comment is shown on hover. Users in a group that allows IPsec IKEv2 EAP whose password hash for EAP is still missing are marked *EAP password missing*. |
| Type | Local, LDAP or RADIUS, with the server of remote users |
| Two-factor Authentication | Enabled or Disabled |
| Status | Enabled, disabled or expired |
| User Groups | Groups that list the user |
| Expiry | Last day the account can sign in |
| E-mail, Comments | Optional columns (column menu) |
| Ref. | Number of places that refer to the user (groups, policies, VPN peers); a referenced user cannot be deleted |

**By type** groups the list by user type.

### Create a local user

1. Go to **User & Authentication > User Definition** and click **Create
   New**.
2. Choose **Local User** and click **Next**.

    ![Choosing the user type](../../assets/screenshots/users-authentication/user-type.png)

3. Fill in the user's settings and click **OK**.

![Local user erin with two-factor authentication](../../assets/screenshots/users-authentication/user-local.png)

| Field | Description |
|---|---|
| User Type | Local User, Remote RADIUS User or Remote LDAP User. Can be changed later. |
| Username | Letters, digits and `. _ @ -`, at most 64 characters. The name the user signs in with. |
| Password / Confirm Password | Required for a new local user. When editing, leave both empty to keep the stored password. |
| IPsec IKEv2 EAP | Shown when a group of the user allows IPsec IKEv2 EAP: *Ready*, or a warning that the password must be set once more (see [Passwords for IPsec EAP](#passwords-for-ipsec-eap)). |
| Two-factor Authentication | Time-based one-time password (TOTP) from an authenticator app, local users only. |
| Authenticator | The QR code and the seed (base32) for the authenticator app. **Generate new seed** replaces the seed; the user must then scan the new code. |
| E-mail | Optional contact address. |
| User Account Status | **Enabled** or **Disabled**. A disabled user cannot sign in, and its WireGuard peers are suspended. |
| Expiry | Last day on which the account can sign in. Empty: never expires. |
| Comments | Free text. |

#### Two-factor authentication

With two-factor authentication on, the user enters the six-digit code of the
authenticator app **directly in front of the password**, without a space:
for the password `Example-Pass` and the code `123456` the user types
`123456Example-Pass`. This works wherever a user name and a password are
asked for (captive portal, VPN, web filter sign-in), also with VPN clients
that have no field for a code.

To set it up, switch on **Two-factor Authentication**. The firewall creates a
seed and shows its QR code; scan it with the authenticator app on the
user's phone, then click **OK**. The seed is stored on the firewall, so it can be
shown again later when the user replaces the phone.

Remote users use the two-factor method of their server, if it has one.

### Create a remote user

Choose **Remote LDAP User** or **Remote RADIUS User** in the first step.
The server must already exist under **LDAP Servers** or **RADIUS Servers**.

![Remote LDAP user dave](../../assets/screenshots/users-authentication/user-remote.png)

| Field | Description |
|---|---|
| Username | The name used on the firewall and at sign-in. |
| Server | The LDAP or RADIUS server that checks the password. |
| Name on the server | Only needed when the account has another name on the server. Empty: the same as the username. |
| User Account Status, Expiry, E-mail, Comments | As for local users. A remote user who is disabled or expired on the firewall is refused even if the server accepts the password. |

The password of a remote user is never stored on the firewall.

### Passwords for IPsec EAP

IPsec dial-up tunnels with EAP use EAP-MSCHAPv2, which needs a second hash of
the password (the NT hash). The firewall stores it only for local users in a
group that allows **IPsec IKEv2 EAP**, when the password is set. For users
whose password was set before they joined such a group, the list shows
*EAP password missing* and a notice names them. Either set the password once
more (the same password is fine), or the hash is stored at the user's next
sign-in with the password to another service of the firewall, for example the
captive portal or OpenVPN. Switching IPsec IKEv2 EAP off in the group deletes
the stored hashes.

Users of LDAP servers cannot sign in with EAP-MSCHAPv2; RADIUS users sign in
through their RADIUS server.

## User Groups

![User & Authentication > User Groups](../../assets/screenshots/users-authentication/groups-list.png)

| Column | Content |
|---|---|
| Name | Group name |
| Group Type | Firewall or Guest |
| Members | Users of the group, servers whose users all belong to it (*all users*), or the number of guest accounts |
| Remote Groups | Directory groups, as server and group name. LDAP groups are shown by their common name; the full distinguished name appears on hover. |
| Ref. | Number of policies, VPNs, captive portals, security profiles and administrators that use the group |

Groups are referred to by name. A group that is in use cannot be renamed or
deleted.

### Create a firewall group

1. Go to **User & Authentication > User Groups** and click **Create New**.
2. Enter the name, keep the type **Firewall** and add members or remote
   groups.
3. Click **OK**.

![Group Directory Staff with remote groups](../../assets/screenshots/users-authentication/group-remote.png)

| Field | Description |
|---|---|
| Name | Letters, digits, spaces and `. _ -`, at most 64 characters. |
| Type | **Firewall** or **Guest**. |
| Members | Users of User Definition (local and remote). |
| Remote Groups | One row per entry: **Remote Server** and **Group Name**. An empty group name admits every user the server accepts; a group name admits only members of that directory group. **Add server** adds a row. |
| Comments | Free text. |
| IPsec IKEv2 EAP | **Allow**: local members may sign in to IPsec dial-up tunnels with EAP-MSCHAPv2 using their password. Members whose EAP password hash is missing are listed below the switch. |

#### Remote group names

| Server | Group Name | Matches |
|---|---|---|
| LDAP | Distinguished name, for example `CN=FW-Staff,OU=Groups,DC=example,DC=com`, or only its common name `FW-Staff` | Users whose group membership attribute (normally `memberOf`) contains the group |
| RADIUS | A value, for example `Staff` | Users for whom the server returns this value in the Class attribute of its Access-Accept |

**Browse...** (LDAP) searches the groups of the directory: choose **Search
in** (the whole directory or one container), enter part of the name, select
one or more groups and click **Add Selected**. Each selected group becomes a
row. Groups that cannot be matched are listed but cannot be selected, with
the reason: POSIX groups (their members are not in the user's `memberOf`)
and Active Directory primary groups such as *Domain Users*. At most 500
groups are listed; refine the search for more.

**Seen values...** (RADIUS) lists the Class values the firewall has received
from the server so far, with how often and when they were last seen (sign-ins
and **Test User Credentials**). RADIUS servers cannot list their groups, so a
value can also be typed.

Only direct membership counts: a user in a group that is itself a member of
*FW-Staff* is not a member of *FW-Staff* for the firewall. Add the nested
group as a row of its own.

### Create a guest group

Choose the type **Guest**. The section **Guest Accounts** defines the
accounts created for this group in Guest Management.

![Guest group Guests](../../assets/screenshots/users-authentication/group-guest.png)

| Field | Description |
|---|---|
| User ID | **Auto-generate** (a name of the form *prefix*-*four characters*), **E-mail** (the guest's e-mail address is the user name) or **Specify** (names entered when the accounts are created). |
| Name prefix | Prefix of generated names, for example *visitor* gives *visitor-k7mp*. |
| Password | **Auto-generate** (eight random characters per account) or **Specify** (one password entered when the accounts are created, at least four characters). |
| Expire after (minutes) | Lifetime of each account from its creation, from 5 minutes to 365 days. |
| Sponsor | **Disabled**, **Optional** or **Mandatory**: whether the person responsible for the guest is recorded. |
| Maximum accounts | Upper limit for accounts in the group. 0: no limit. |

## Guest Management

Guest Management is where reception staff create and remove guest accounts.
It shows the accounts of one guest group at a time, selected at the top of
the page.

![User & Authentication > Guest Management](../../assets/screenshots/users-authentication/guests-list.png)

| Column | Content |
|---|---|
| User ID | Name of the account |
| Status | Enabled or expired |
| Expires | Date and time the account stops working |
| Created | When the account was created |
| Sponsor, Company, E-mail | Details entered at creation |

**Purge expired** deletes the expired accounts of the group. Expired
accounts cannot sign in; they stay in the list until they are purged or
deleted.

### Create guest accounts

1. Go to **User & Authentication > Guest Management**, select the guest
   group and click **Create New**.
2. Fill in the form and click **OK**.
3. The new user names and passwords are shown **once**. Copy them with
   **Copy all** or print them with **Print** (one card per account with
   group, user ID, password and expiry), then click **Done**.

| Field | Description |
|---|---|
| Guest group | The group the accounts belong to. |
| Number of accounts | With generated user IDs: how many accounts to create (1 to 500). |
| User IDs | With e-mail or specified user IDs: one name per row. |
| Password | With a specified password: the password of every account created now. |
| Sponsor | The person responsible for the guests (when the group records sponsors). |
| Company | The guests' organisation. |
| E-mail | Contact address (when the user ID is not the e-mail address). |
| Comments | Free text. |

Only the hash of a guest password is stored. A lost password cannot be shown
again: delete the account and create a new one.

## Example: staff from the directory, contractors and visitors

The demo configuration uses:

| Object | Settings |
|---|---|
| Group *Staff* (firewall) | Local users *alice*, *bob* and *carol*; IPsec IKEv2 EAP allowed for the [remote-access tunnel](../vpn/ipsec/remote-access.md) |
| Group *Directory Staff* (firewall) | Remote groups *Example-AD*: `CN=FW-Staff,OU=Groups,DC=example,DC=com` and *Example-RADIUS*: `Staff` |
| User *dave* | Remote LDAP user of *Example-AD*: named in policies although no group lists him |
| User *erin* | Local user with two-factor authentication and the expiry date 2027-12-31: a contractor |
| Group *Guests* (guest) | Generated names with the prefix *visitor*, generated passwords, 24 hours lifetime, optional sponsor, at most 50 accounts |

With these groups, a policy for employees lists the source user groups
*Staff* and *Directory Staff*, and the
[captive portal](../captive-portal.md) of the guest network is restricted to
the group *Guests*.

## Verification

1. **Test User Credentials** in the editor of an LDAP or RADIUS server checks
   a directory user's password and shows the groups the server returns
   ([LDAP and RADIUS servers](ldap-radius.md#test-a-server)).
2. Sign in as the user, for example on the captive portal or a VPN, then open
   [**Dashboard > Firewall User Monitor**](../../monitoring/firewall-user-monitor.md): the user appears with the address,
   the source of the sign-in, the method (Local, LDAP or RADIUS, with the
   server) and the user's groups.
3. **Log & Report > Events**, type *User*: every sign-in and every refused
   sign-in is logged with the reason, for example *wrong password*,
   *disabled*, *expired* or the answer of each server asked.

## Limitations

- User names have at most 64 characters; group names at most 64.
- Two-factor authentication is available for local users only.
- Remote groups match direct membership only; nested directory groups are
  not expanded. POSIX groups and Active Directory primary groups cannot be
  used as remote groups.
- For RADIUS, groups are matched on the Class attribute only.
- Guest passwords are shown only when the accounts are created. Guest
  account details are printed from the browser; they are not sent by e-mail
  or text message.
- Expired guest accounts stay in the list until **Purge expired** or delete.
- Users of LDAP servers cannot sign in to IPsec with EAP-MSCHAPv2.

## Related guides

- [LDAP and RADIUS servers](ldap-radius.md)
- [User identity and user-based policies](user-identity.md)
- [Captive Portal](../captive-portal.md)
- [IPsec](../vpn/ipsec/index.md), [WireGuard](../vpn/wireguard.md),
  [OpenVPN](../vpn/openvpn.md)
