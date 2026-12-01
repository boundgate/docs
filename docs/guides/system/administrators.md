# Administrators and admin profiles

**Menus:** System > Administrators; System > Admin Profiles

Administrators are the accounts that manage the firewall: they sign in to the
web interface, to SSH or the console, or use the REST API with API keys. What
an administrator may see and change is set by its **admin profile**, which
grants *None*, *Read* or *Read/Write* for each top-level section of the menu.

Administrators are separate from firewall users. Firewall users
(**User & Authentication > User Definition**) sign in to the captive portal,
VPNs and user-based policies and never get access to the management
interfaces. Both share one name space: a name can be used only once.

## Concepts

### Admin profiles and areas

Each top-level menu section is an **area**: Dashboard, Network, Policy &
Objects, Security Profiles, VPN, User & Authentication, System, Log & Report
and To Sort (pages that have no place in the other sections). A profile sets
one access level per area:

| Level | Effect |
|---|---|
| None | The area's menu entries are hidden. Its pages and API endpoints are refused. |
| Read | The pages are shown without Create, Edit, Delete, Save or Apply; editors open read only. The firewall refuses changes in the area, also through the API. |
| Read/Write | Full access to the pages of the area. |

Some functions stay with **super_admin** whatever a profile says: the
Administrators and Admin Profiles pages (other administrators with System
access may view them), management of administrators and users of the
management interfaces, configuration restore, and the CLI console.

An action on a dashboard monitor that changes configuration needs Read/Write
on the area that holds that configuration. For example, **Reserve** in the
DHCP Monitor needs Network Read/Write, and **Deauthenticate** in the Firewall
User Monitor needs User & Authentication Read/Write. Buttons the profile cannot
use are hidden.

### Built-in profiles

| Profile | Access |
|---|---|
| super_admin | Everything, including administrators, admin profiles, configuration restore and the shell. Cannot be changed. |
| prof_admin | Read/Write on every area; no administrator or user management, no restore, no shell. |
| read_only | Read on every area. |

The built-in profiles cannot be renamed or deleted; prof_admin and read_only
can be changed. A profile that is assigned to an administrator cannot be
deleted (the **Ref.** column counts the administrators).

### Administrator types

| Type | Sign-in |
|---|---|
| Local User | Password, SSH keys and the optional one-time password are stored on this firewall. |
| Remote user (one account) | An account with this name whose password is checked by the LDAP or RADIUS servers of a user group. |
| Remote group (all members) | Every member of the user group signs in with the selected profile. An administrator record is created at the member's first sign-in. |
| REST API Admin | API keys only; see [REST API](api.md). |

Remote administrators sign in to the web interface only (no SSH or console).
Local administrators are always tried first, so they keep working when the
directory servers are not reachable.

### Trusted hosts

**Allow logins only from trusted hosts** limits an administrator to source
addresses: web interface sign-in, SSH and API keys are accepted only from the
listed addresses, networks and address objects. The check applies to every
request, so a session or API key used from another address is refused. The
local console and the root account are never restricted.

## The administrator list

![System > Administrators](../../assets/screenshots/system/admins-list.png)

The list groups the administrators by profile (**By profile**) or shows them
as one list; **By type** separates system administrators from REST API
administrators.

| Column | Content |
|---|---|
| Name | User name; *you* marks your own account |
| Trusted Hosts | Addresses the administrator may sign in from, or *any* |
| Type | Local, Remote, Remote group (all users) or REST API Admin |
| Two-factor Authentication | Enabled or Disabled |
| Access | Where the account can sign in: GUI, API (an API key exists), SSH, Console |
| Status | Enabled, Disabled or Expired |
| Expiry | Date after which the account can no longer sign in |
| Last login | Time, address and method of the last sign-in or API key use |

**Export** downloads the list as CSV.

## Create an administrator

The example creates the administrator *netadmin* for the network team. It may
change interfaces, routing, DHCP and DNS, may read policies, VPN and logs, and
may sign in from the office network only.

### 1. Create the admin profile

Go to **System > Admin Profiles** and click **Create New**.

![Admin profile network_admin](../../assets/screenshots/system/profile-edit.png)

| Field | Description |
|---|---|
| Name | Up to 35 letters, digits and `_ . -`. Example: *network_admin*. |
| Comments | Free text, shown in the list. |
| Access Permissions | None, Read or Read/Write per area. **Set All** sets every area at once. The help of each area lists the pages it contains. |
| Permit SSH / console shell | Administrators with this profile may get a shell on SSH and the console when their own **Shell access** is on. The areas of the profile do not apply inside the shell: a restricted profile gets an unprivileged shell, super_admin a full one. |

For the example, set Dashboard *Read*, Network *Read/Write*, Policy & Objects
*Read*, VPN *Read*, Log & Report *Read* and the other areas *None*, then click
**OK**.

### 2. Create the administrator

Go to **System > Administrators** and choose **Create New > Administrator**.

![Administrator netadmin](../../assets/screenshots/system/admin-edit.png)

| Field | Description |
|---|---|
| Username | Letters, digits and `. - _`, at most 32 characters. Fixed for your own account and for root. |
| Type | Local User, Remote user (one account), or Remote group (all members). Fixed after the account is created. |
| Remote User Group | For the remote types: a user group with LDAP or RADIUS servers (**User & Authentication > User Groups**). The servers check the password; the user must match the group. |
| Password / Confirm Password | Local administrators. Required for a new account; leave empty to keep the current password. |
| Comments | Free text, up to 255 characters. |
| Administrator profile | The admin profile. Your own profile and root's cannot be changed. |
| Two-factor Authentication | A time-based one-time password (TOTP) for web interface and SSH password sign-ins. Turning it on shows a QR code and the seed (base32) for an authenticator app; **Generate new seed** replaces it. At sign-in, the six-digit code is entered in front of the password. |
| Allow logins only from trusted hosts | Turns the trusted hosts on. |
| Trusted Hosts | IPv4 and IPv6 addresses, networks and host or network address objects, one per row. When you edit your own account, the address you are connected from must stay in the list. |
| Shell access | SSH and console sign-in with a shell, when the admin profile permits it. The hint below the switch shows what the account gets. |
| SSH public keys | OpenSSH public keys for key-based SSH sign-in, one per row. |
| Status | Enabled or Disabled. Your own account and root cannot be disabled. |
| Expiry | The account cannot sign in after this day. Empty: never expires. |

For the example: Username *netadmin*, Type *Local User*, a password, Comments
*Network team*, Administrator profile *network_admin*, trusted hosts
192.0.2.0/25 and 2001:db8:0:10::/64, Shell access off. Click **OK**.

Changing the profile or the trusted hosts of an administrator, disabling it or
letting it expire ends its open sessions.

### Remote administrators

To let directory users manage the firewall without local accounts:

1. Configure the LDAP or RADIUS server and a user group that refers to it, see
   [Users & Authentication](../users-authentication.md).
2. Create an administrator with the type **Remote group (all members)** and
   select the group as **Remote User Group**, or use **Remote user (one
   account)** with a single user name.
3. Select the admin profile the members get.

Remote administrators have no local password, shell or SSH keys.

## Built-in safeguards

- root always keeps the console menu and cannot be renamed, restricted,
  disabled or given an expiry date.
- Your own account cannot be renamed, disabled, given an expiry date or moved
  to another profile.
- When the user and group records underneath the administrators were changed
  outside these pages, a notice at the top of the list names the differences;
  **Re-sync** writes the privileges, shells and memberships from the admin
  profiles again. Every save on Administrators or Admin Profiles does the
  same.

## API Preview

Every editor of the product shows **API Preview** under **Additional
Information**. It opens a panel with the method, the URL and the JSON body of
the request the form sends when it is saved, with a **Copy** button. Use it to
see which endpoint and fields a script needs for the same change; see
[REST API](api.md).

![API Preview of an editor](../../assets/screenshots/system/api-preview.png)

## Verification

1. Sign in as the new administrator from an address in its trusted hosts: the
   menu shows only the areas of its profile.
2. Open a page of a *Read* area: it shows no Create, Edit or Delete buttons,
   and editors open read only.
3. Sign in from an address outside the trusted hosts: the sign-in is refused.
4. **System > Administrators**: **Last login** shows the sign-in with time and
   address.
5. **Log & Report > Events** (System Events): administrator sign-ins, failed
   sign-ins and changes to administrators are listed.

## Limitations

- Areas are the top-level menu sections; access cannot be set per page.
- Profile areas do not apply inside an SSH or console shell; give the shell
  only to profiles that need it.
- Remote administrators of the type *Remote group (all members)* get the profile selected
  on the administrator; a profile per directory attribute is not applied.
- Client certificate (PKI) sign-in of administrators is not available.
- Two-factor authentication uses time-based one-time passwords; there is no
  e-mail or SMS delivery.

## Related guides

- [REST API](api.md)
- [Settings](settings.md): ports, idle timeout and login lockout
- [Users & Authentication](../users-authentication.md)
- [Local-In Policy](../local-in-policy.md): which addresses reach the
  management services
