# User identity

**Menus:** User & Authentication > LDAP Servers (Logged-on user detection);
Dashboard > Firewall User Monitor; Policy & Objects > Firewall Policy
(Source, tab User)

The firewall forwards packets, and packets carry addresses, not names. To
allow or deny traffic by user, the firewall keeps a table of which user is
signed in on which address. Every sign-in adds an entry; the entry ends when
the user signs out, disconnects or times out. Policies with users or user
groups in their source match only the addresses in this table.

## Concepts

### Sources of user identity

| Source | How the user is learned | Entry ends |
|---|---|---|
| Captive portal | Sign-in on the [captive portal](../captive-portal.md) of an interface | Sign-out, idle or hard timeout of the portal, deauthentication |
| VPN | Connection to an IPsec dial-up tunnel, an OpenVPN remote-access instance or a WireGuard peer linked to a user; the address is the client's tunnel address | Disconnection |
| Web filter sign-in and override | Sign-in on the web filter's authentication or override page | The lifetime set in the web filter profile |
| Windows logon | [Logged-on user detection](#logged-on-user-detection): the logon events of the Active Directory domain controllers | Idle timeout of the detection, or a logon of another user on the same address |

The Firewall User Monitor shows each entry with its source and method.

### One device, several addresses

A device usually has an IPv4 address and one or more IPv6 addresses, some of
them temporary. The firewall stores the device's MAC address with every
entry and treats the addresses of one device together: a user who signs in
over IPv4 is also identified on the IPv6 addresses of the same device.

### Policies by user and group

The **Source** of a [firewall policy](../firewall-policy.md) can list users
and user groups (tab **User** of the source picker) next to addresses. Such a
policy matches traffic only when:

- the source address is in the policy's source addresses, **and**
- one of the listed users, or a member of one of the listed groups, is
  signed in on that address.

Traffic from addresses without a known user does not match the policy and
continues to the next policies, down to the implicit deny. Place policies by
user above general policies for the same traffic.

A policy with users cannot also negate its source; such a policy is not
applied, and this is logged.

### Several users on one address

On terminal servers and other shared hosts several people are signed in at
the same time. Such addresses are shown as *(multiple users)* without groups,
so policies with users never match them. List these hosts as **Multi-user
hosts** or **Member servers** in logged-on user detection.

## Logged-on user detection

Users of a Windows Active Directory domain sign in to their computers, not
to the firewall. Logged-on user detection identifies them without a second
sign-in: the firewall reads the logon events in the Security event log of
the domain controllers over Windows Remote Management (WinRM) and maps each
user to the address of the computer the logon came from. Nothing is
installed on Windows, and the account that reads the events has no
administrator rights.

Each domain controller logs only the logons it handled, so the firewall reads
every domain controller that authenticates users.

### Events used

| Event | Meaning | Used for |
|---|---|---|
| 4768 | Kerberos ticket-granting ticket requested | A user logs on to the domain: user name and client address |
| 4624 | Successful logon (network, interactive, remote desktop, unlock) | Network logons, including clients that use NTLM; sign-ins on a domain controller |
| 4769 | Kerberos service ticket requested | The user is still active: keeps the entry alive |

Computer accounts, anonymous and system logons, accounts matching the
ignored patterns and the reading account itself are never mapped, nor are
the firewall's own addresses.

Only internal addresses are mapped: addresses in the networks behind the
firewall's non-WAN interfaces (connected networks, static and VPN routes,
IPsec dial-up pools and remote networks). A logon from any other address,
for example a remote desktop client on the internet, is logged and ignored.

### Prepare the domain controllers

On every domain controller that authenticates users:

1. **Audit policy.** In the Group Policy that applies to the domain
   controllers, under *Advanced Audit Policy Configuration*, set
   *Account Logon > Audit Kerberos Authentication Service*,
   *Account Logon > Audit Kerberos Service Ticket Operations* and
   *Logon/Logoff > Audit Logon* to **Success**. Make the Security log large
   enough to hold a few hours of events.
2. **Service account.** Create an ordinary domain user for the firewall, for
   example `svc-fw-events`, with a long random password, and make it a member
   of the built-in groups **Event Log Readers** and **Remote Management
   Users**. Do not add it to any administrator group. Accounts named
   `svc-...` are ignored by default, so the firewall's own sessions are never
   mapped as a user.
3. **WinRM permission.** On a default domain controller the WinRM root
   permission does not include *Remote Management Users*. Grant that group
   *Read* and *Execute* (for example with `winrm configSDDL default`).
4. **WinRM listener.** HTTPS (port 5986) with the domain controller's
   certificate is recommended. The HTTP listener (port 5985) also works: every
   message is still encrypted by Kerberos or NTLM.
5. **Windows Firewall.** Allow the WinRM port from the firewall's address
   only. With Kerberos, the firewall also needs TCP and UDP port 88 to the
   domain controllers, and both clocks must be within five minutes of each
   other.

### Configure detection

1. Import the certificate authority of the domain controllers' certificates
   in **System > Certificates**.
2. Open the Active Directory server in **User & Authentication > LDAP
   Servers** (server type **Windows Active Directory**).
3. In the section **Logged-on user detection**, switch on **Detect logged-on
   users** and fill in the settings below.
4. Click **Test domain controllers and member servers**. The firewall logs on
   to every listed server with the values in the editor and shows the newest
   logon events it read.
5. Click **OK**. The **Server status** table then shows the state of every
   domain controller.

![Logged-on user detection of Example-AD](../../assets/screenshots/users-authentication/ldap-detection.png)

| Field | Description |
|---|---|
| Detect logged-on users | Reads the logon events of the domain controllers and maps users to their computers. |
| Domain controllers to read | One host per row: every domain controller that authenticates users. With Kerberos or certificate verification use their fully qualified names, for example `dc1.example.com`. Empty: the server of the LDAP connection. |
| Account for reading events | **Separate account** (recommended) or **Use the bind account** (the LDAP bind account, if it has the two group memberships). |
| Username / Password | The separate account, as `EXAMPLE\svc-fw-events` or `svc-fw-events@example.com`. |
| Authentication | **Kerberos** (recommended): both sides prove their identity, also over HTTP. Needs the domain controllers by name, port 88 and synchronised clocks; the firewall does not join the domain. **NTLM**: also works with addresses, but does not authenticate the domain controller. |
| Fall back to NTLM | With Kerberos: use NTLM when no Kerberos logon is possible (key distribution centre unreachable, clock difference, no service principal). A wrong password never falls back. Off by default. |
| Protocol | **HTTPS** (default) or **HTTP**. |
| Port | WinRM port. Empty: 5986 for HTTPS, 5985 for HTTP. |
| Verify HTTPS certificate | The WinRM certificate of every domain controller must be signed by a trusted certificate authority and name the host. |
| Certificate | Advanced: the certificate authority of the WinRM certificates. Default: the one of the LDAP connection. |
| Poll interval (seconds) | Time between two reads of a domain controller. Default 10. |
| Idle timeout (minutes) | A user stays mapped to an address until no logon activity was seen for this long. Default 480 (8 hours). A logon of another user on the address replaces the entry earlier. |
| Logon history (hours) | Advanced: hours of past events read the first time a domain controller is read. Default 8; 0 reads only new logons. |
| Ignored accounts | Accounts never mapped: one regular expression per row, matching the whole name, case insensitive. Default: computer accounts, anonymous and system logons and `svc-.*`. |
| Ignored addresses | Source addresses never mapped, one network per row. |
| Multi-user hosts | Terminal servers and other shared hosts, one network or address object per row: shown as *(multiple users)* and never mapped to one user. |
| Member servers | Servers people sign in to with remote desktop or at the console, one host name, address or address object per row. Their own Security log is read: one user signed in maps that user to the server's addresses, several users give *(multiple users)*, nobody signed in removes the entry. |
| Workstation check | Before a user is mapped to a computer, the firewall asks the computer itself who is signed in there (it reads the computer's own Security log), and asks again every check interval. |
| Check interval (minutes) | How often a mapped computer is asked again, 1 to 120. Default 5. |
| Unverified mappings | For computers that cannot be asked (no WinRM, missing rights, not Windows): **Keep** maps the user and marks the entry *unverified*; **Drop** does not map the user. |
| Server status | Per domain controller and member server: connection (protocol, port and authentication), state, time of the last event, events per minute and the last error. With the workstation check, its counters (checks, verified, unverified, corrected, removed). |

Several Active Directory servers can have detection on, for example one per
domain. A domain controller listed by two of them is read once, by the first
server in alphabetical order; the other shows it as *Read by* that server.

### Users signed in on a domain controller or a server

A console or remote desktop session on a domain controller runs on the
domain controller itself: such a user is mapped to the domain controller's
own addresses, never to the address of the remote desktop client.

Remote desktop sessions on member servers (terminal servers, jump hosts) are
logged by the server, not by the domain controllers. Without an entry under
**Member servers**, the domain controller only sees the server request a
ticket for the user, and the user is mapped to the server's address as if it
were a workstation. List such servers as member servers, or as multi-user
hosts.

### Workstation check

The domain controllers see who requested a ticket from which address, not
who is sitting at the computer. When an administrator types credentials into
a remote desktop prompt on alice's computer, the domain controller sees a
logon of the administrator from that computer. With the workstation check
on, the firewall asks the computer who is signed in there: alice. The address
stays mapped to alice, and the administrator's logon is not mapped.

Until a computer has answered, its new entry is *checking* and not used by
policies. Afterwards it is *verified*, moved to the user actually signed in,
or *unverified* (kept or dropped as configured).

The member servers and the checked computers need the same preparation as
the domain controllers, applied for example by Group Policy: the logon
audit, a WinRM listener, the account in the **local** groups *Event Log
Readers* and *Remote Management Users*, and the WinRM port open for the
firewall. Computers that do not run Windows cannot be asked and are always
*unverified*.

## Example: web access by department

Two policies of the demo configuration and one added for this example
(*Directory staff to DMZ*), simplified:

| Policy | Source | Destination | Action |
|---|---|---|---|
| Remote access to LAN | Remote Users, group *Staff* | Office LAN, DMZ Servers | Accept |
| Directory staff to DMZ | Office LAN, group *Directory Staff* | DMZ Servers | Accept |
| LAN to Internet | Office LAN | all | Accept |

When detection maps a member of the directory group *FW-Staff* to
192.0.2.20, traffic from 192.0.2.20 to the DMZ servers matches *Directory
staff to DMZ*. Traffic from 192.0.2.21, where nobody from that group is
signed in, does not match it and continues to the next policies.

## Verification

1. **Server status** in the LDAP server editor: every domain controller is
   *Connected*, and the time of its last event is recent.
2. Sign in to a domain computer as a test user. Within a few seconds the
   user appears in **Dashboard > Firewall User Monitor** with the source
   *Windows logon*, the method *DC event log* and the domain controller, and
   with the user's groups.
3. **Log & Report > Forward Traffic**: the **User** column shows the user of
   each session; the filter `user:` or `group:` lists a user's sessions.
4. **Log & Report > Events**, type *User*: logons mapped, replaced and
   ended, domain controllers connected or unreachable, and logons that were
   not mapped with the reason.

The [Firewall User Monitor](../../monitoring/firewall-user-monitor.md) lists every signed-in
user with addresses, source, method, duration and remaining time; select
entries and click **Deauthenticate** to end them. A deauthenticated captive
portal user must sign in again; a user found by logged-on user detection is
mapped again at the next logon activity.

| Server status / symptom | Cause |
|---|---|
| Access denied for the account | Wrong password, the account is not in *Remote Management Users*, or the WinRM permission lacks that group. |
| Access denied reading the Security log | The account is not in *Event Log Readers* (new memberships apply to new logons). |
| No WinRM answer for this protocol | **Protocol** and **Port** do not match the listener. |
| Certificate verification failed | The CA is not imported, or the host is not listed by the name in its certificate. |
| Kerberos: clock skew | The clocks differ by more than five minutes; use NTP on the firewall and the domain controllers. |
| Kerberos: no service principal for an address | The domain controller is listed by address; enter its fully qualified name. |
| Connected, but users do not appear | Audit policy missing, the account matches an ignored pattern, the address is ignored, a multi-user host or not in the internal networks. |
| Entry *unverified* | The computer could not be asked; hover the method in the Firewall User Monitor for the reason. |

## Limitations

- Logged-on user detection is available for Windows Active Directory servers.
- Logoff events of workstations are not seen on the domain controllers:
  without the workstation check, an entry ends at the idle timeout or when
  another user logs on from the same address.
- Only internal addresses are mapped.
- The workstation check reads interactive sign-ins of the last 7 days; an
  older session that was never unlocked since stays *unverified*.
- Addresses without a known user do not match policies with users; there is
  no sign-in prompt for them.

## Related guides

- [Users and groups](users-groups.md)
- [LDAP and RADIUS servers](ldap-radius.md)
- [Firewall Policy](../firewall-policy.md)
- [Captive Portal](../captive-portal.md)
- [Firewall User Monitor](../../monitoring/firewall-user-monitor.md)
