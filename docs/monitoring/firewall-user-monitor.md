# Firewall User Monitor

**Menu:** Dashboard > Firewall User Monitor

The Firewall User Monitor lists the firewall users the firewall currently
knows by address: users signed in to the captive portal or a VPN, users who
authenticated for the web filter, and Windows domain users found by logged-on
user detection. User-based [firewall policies](../guides/firewall-policy.md)
match exactly these users and addresses.

How users are identified and how the identification sources are configured is
described in [Users & Authentication](../guides/users-authentication.md).

![Dashboard > Firewall User Monitor](../assets/screenshots/monitoring/user-monitor.png)

## The list

There is one row per user, identification source and device. A device with
several addresses (for example IPv4 and IPv6) is one row with all its
addresses.

| Column | Content |
|---|---|
| User Name | The user. Hovering shows the user's groups. The list icon opens the user's forward traffic of the last 24 hours in **Log & Report**. |
| IP Address | The addresses of the device that the user is known for |
| Source | How the user was identified: *Captive portal*, *IPsec*, *OpenVPN*, *WireGuard*, *VPN*, *Windows logon*, *Web filter sign-in* or *Web filter override* |
| Method | How the user was authenticated: *Local*, *LDAP* or *RADIUS* with the server name, *EAP*, *Peer key* (WireGuard), or *DC event log* / *Server event log* for Windows logons |
| Duration | Time since the sign-in |
| Expires in | Time until the identification ends unless it is renewed (for example a portal session timeout or the lifetime of a logon mapping) |
| Since | Start time (hidden by default; choose it with the column button) |

For Windows logons with the workstation check, the Method column also shows
its result: *checking* (not used by policies yet), *verified* (the user is
signed in on this computer) or *unverified* (the computer could not be
asked, with the reason on hover).

The views **List** and **By user** (grouped by user) are available, and the
list refreshes every 30 seconds. **Export** saves the list as CSV.

In the example above, *alice* is connected through the WireGuard peer
*alice-laptop*, identified by its peer key, with its IPv4 and IPv6 tunnel
addresses in one row. A user connected through the IPsec dial-up tunnel shows
the source *IPsec* and the method *EAP (Local)*.

## Deauthenticate users

1. Select one or more rows.
2. Click **Deauthenticate** and confirm.

The selected identifications end at once: their next request asks for a
sign-in again (captive portal), and user-based policies no longer match their
addresses. For VPN users, the tunnel session is ended on the VPN's own monitor
([VPN monitors and VPN Map](../guides/vpn/monitors.md)).

Deauthenticate needs Read/Write on User & Authentication in the
administrator's profile; administrators with Read see the list only.

## Verification

1. Sign in on the captive portal or connect a VPN client: the user appears
   within 30 seconds with the expected source and address.
2. **Log & Report > Forward Traffic**: sessions from that address show the
   user in the **User** column.
3. Deauthenticate the user: the row disappears, and a captive portal user is
   asked to sign in again.

## Related pages

- [Users & Authentication](../guides/users-authentication.md)
- [Captive Portal](../guides/captive-portal.md)
- [Logs and reports](logs.md)
