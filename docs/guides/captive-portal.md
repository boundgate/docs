# Captive Portal

**Menu:** Network > Interfaces > (interface) > Security mode: Captive Portal

A captive portal asks the people on a network to sign in on a web page
before the firewall forwards their traffic. It is typically used on guest
and visitor networks, in shared offices and on networks for personal
devices. The portal is switched on per interface, in the interface editor.

The portal only authenticates. What a signed-in user may reach is still
decided by the [firewall policies](firewall-policy.md) of the interface,
which can also refer to the user and the user's groups.

## Concepts

### What is captured

While a device on a portal interface has not signed in:

| Traffic | Behaviour |
|---|---|
| Web requests (HTTP) to other networks | Answered with a redirect to the login page. |
| HTTPS to other networks | With the HTTPS login page: answered with the login page's certificate and a redirect to the login page (the browser shows a certificate warning first). Without it: rejected. |
| Other traffic to other networks | Rejected at once (TCP reset or ICMP unreachable), so applications fail quickly instead of waiting. |
| DNS and DHCP of the firewall, the login page | Allowed. |
| Management of the firewall (Administrative Access, Local-In policies) | Never captured. |
| Traffic matching a **Network Exemption** | Passes without sign-in, subject to the policies. |

After the sign-in, all addresses of the device (its IPv4 address and its
IPv6 addresses, identified by the device's MAC address) are admitted
together, and the device's traffic continues to the firewall policies.

### Operating system detection

Phones, tablets and computers check for a portal when they join a network,
by requesting a known test page. Before the sign-in, these requests receive
the redirect to the login page, so the device opens the login page by
itself. After the sign-in they receive the normal answer, and the device
reports the network as connected.

With the HTTPS login page, the firewall also announces the portal through
DHCP: option 114 (DHCPv4) and option 103 (DHCPv6) carry the address of the
captive portal API (RFC 8908). Devices that support it learn about the portal
before they send any request, and ask the API whether they are still
captive.

### Who can sign in

| User access | Who is admitted |
|---|---|
| Allow all | Every firewall user who signs in with a valid password: local users, remote users, and users of the LDAP and RADIUS servers named in user groups. |
| Restricted to Groups | Only members of the selected [user groups](users-authentication/users-groups.md), including the users admitted through remote groups of LDAP and RADIUS servers. |

Two-factor users enter the code in front of the password. Guest accounts
created in **Guest Management** sign in like other users while they have not
expired.

### Sessions

A session ends when the user clicks **Sign out**, when the idle or hard
timeout expires, when an administrator deauthenticates the user in the
Firewall User Monitor, or, with **One device per user**, when the same user
signs in on another device. The device is then captured again.

## Requirements

The **Security mode** is available on LAN, DMZ and VLAN interfaces with a
manual (static) IPv4 address. It is not available on:

- WAN interfaces (interfaces with a gateway or a dynamic address);
- tunnel interfaces (IPsec, WireGuard, OpenVPN and similar);
- interfaces without a manual IPv4 address.

The editor shows the reason instead of the switch. Redirecting IPv6 web
requests also needs a static IPv6 address on the interface; without one,
IPv6 traffic of devices that have not signed in is rejected.

## Enable the captive portal

The steps use the demo guest network: VLAN 30 *Guest* (192.0.2.160/27) with
the guest group *Guests*.

1. Go to **Network > Interfaces** and edit the interface, for example
   *Guest*.
2. In the section **Network**, switch **Security mode** to **Captive
   Portal**.
3. Choose the authentication portal, the user access and the page opened
   after the login, and
   open **Advanced options** for the login page and the timeouts.
4. Add **Network Exemptions** for traffic that must pass before the sign-in.
5. Click **Save**.

![Interface Guest with the captive portal](../assets/screenshots/captive-portal/interface-portal.png)

| Field | Description |
|---|---|
| Security mode | **Captive Portal** or **Disabled**. |
| Authentication portal | **Local**: the login page of the firewall. **External**: devices are sent to a login page on your own web server. |
| URL | With **External**: address of the external login page, for example `https://portal.example.com/login`. |
| User access | **Allow all** or **Restricted to Groups**. |
| User Groups | With **Restricted to Groups**: the user groups whose members may sign in. Groups with remote entries are marked *remote*. |
| After login, open | **Requested page**: the page the user wanted to open. **This URL**: always the same page. |
| URL | With **This URL**: the page opened after the sign-in. |

Advanced options:

| Field | Description |
|---|---|
| HTTPS login page | On (default): the login page and the captive portal API are served over HTTPS; plain HTTP requests are redirected to it, and DHCP option 114 / DHCPv6 option 103 announce the API. Off: the login page is plain HTTP and the API is not announced. |
| Certificate | With HTTPS: the certificate of the login page. Default: the certificate of the web interface. |
| Host name | Name used in the links to the login page instead of the interface address. It must be in the certificate and resolve to the interface address on the guest network, for example through a DNS host override. |
| Page title | Title of the login page. Default: *Network access*. |
| Message | Plain text above the login form, for example the terms of use. |
| Disclaimer | Users must tick **I accept the terms above** before they can sign in. |
| Timeout | **Authentication settings**: the timeout of [Authentication Settings](users-authentication/settings.md). **Specify**: own values below. |
| Idle timeout (min) | With **Specify**: the session ends after this many minutes without traffic. 0: no idle timeout. Up to 10080 (7 days). |
| Hard timeout (min) | With **Specify**: the session ends this many minutes after the sign-in. 0: no hard timeout. Up to 10080. |
| Concurrent logins | **Allowed** (default): a user may be signed in on several devices. **One device per user**: a new sign-in of the same user ends the older session. |

If you are connected to the firewall from the interface you are editing, a
note reminds you that management of the firewall stays reachable, but your
own traffic through the firewall needs a sign-in or a Network Exemption
after saving.

### Network Exemptions

Network Exemptions let traffic pass without a sign-in: printers and other
devices that cannot sign in, a terms-of-use page on your own web server, the
external login server, or update services. Exempted traffic is still subject
to the firewall policies.

![Network Exemptions of the Guest interface](../assets/screenshots/captive-portal/exemptions.png)

Click **Create New** in the section **Network Exemptions**, fill in at least
one field and click **OK**. Empty fields mean *all*.

| Field | Description |
|---|---|
| Source address | Address objects, networks, or MAC address objects of devices that never need to sign in. |
| Destination address | Address objects or networks that may be reached before the sign-in. |
| Service | Services or service groups, alone or together with addresses. |

An exemption needs a source, a destination or a service: an entry that
matches everything would switch the portal off.

### HTTPS and certificates

Browsers check the certificate of the login page. For a login page without
warnings:

1. Choose a host name for the portal, for example `portal.example.com`.
2. Get a certificate for that name from a public certificate authority and
   import it in **System > Certificates**, or use a certificate of your own
   authority that the devices trust.
3. Add a DNS host override that resolves the name to the interface address
   for the guest network.
4. Select the certificate and enter the **Host name** in the portal
   settings.

Before the sign-in, an HTTPS request to another site is answered with the
login page's certificate, which does not match that site; the browser shows a
warning, and sites with HTTP Strict Transport Security cannot be opened at
all. Devices find the login page through their own portal detection (plain
HTTP) and through DHCP option 114, so users rarely meet this warning in
practice.

### External login page

With **External**, the firewall redirects devices to your web server. The
redirect carries the parameters `login` (the address the page posts the user
name and password to), `logout` and `redirurl` (the page the user wanted).
Your page posts the user's credentials to the login address. The external
server must be reachable before the sign-in: add it as a Network Exemption
(when the URL contains an address instead of a name, this happens
automatically).

## The login page

![Login page of the Guest network](../assets/screenshots/captive-portal/login-page.png)

The login page shows the title, the message, the fields **Username** and
**Password**, the disclaimer checkbox when it is required, and **Sign in**.
After the sign-in it shows *You are signed in* with **Continue** (to the
requested page or the configured URL) and **Sign out**. A refused sign-in shows
*Sign-in failed. Check your username and password.*; the reason is logged on
the firewall only.

## Example: guest network with accounts from reception

The demo guest network:

| Setting | Value |
|---|---|
| Interface | Guest (VLAN 30, 192.0.2.161/27, DHCP server on) |
| Authentication portal | Local |
| User access | Restricted to Groups: *Guests* |
| After login, open | Requested page |
| HTTPS login page | On, with the certificate of the web interface |
| Page title | Guest network |
| Message | Sign in with the guest account you received at reception. By signing in you accept the terms of use. |
| Disclaimer | On |
| Timeout | Specify: idle 30 minutes, hard 480 minutes |
| Network Exemption | Destination *Web Server*, services HTTP and HTTPS (the visitor information page) |

Reception creates accounts in **User & Authentication > Guest Management**
for the group *Guests* (generated names *visitor-...*, 24 hours lifetime)
and hands out the printed cards. The policy *Guest internet* allows the
guest network to the internet, and *Block guests to internal* keeps guests
away from the internal networks; both apply after the sign-in.

To give employees on the guest network more access, add a policy above
*Guest internet* with the source group *Staff* and allow the group *Staff* on
the portal as well: employees then sign in with their own account and are
matched by the user-based policy.

## Verification

1. **Network > Interfaces**: the interface editor shows the portal settings
   after saving, without an error about applying the portal.
2. Connect a device to the network. The device opens the login page by
   itself, or the next HTTP request is redirected to it.
3. Sign in. [**Dashboard > Firewall User Monitor**](../monitoring/firewall-user-monitor.md) shows the user with the
   source *Captive portal*, the method and the device's addresses.
4. **Log & Report > Events**, type *User*: sign-ins are logged with the
   interface, the method and the groups, for example *firewall user
   visitor-k7mp authenticated (captive portal Guest, local), groups: Guests;
   user access granted by group Guests*; refused
   sign-ins with the reason; sign-outs with the reason (user request, idle
   timeout, session timeout, administrator reset).
5. **Log & Report > Forward Traffic**: the sessions of the device show the
   user. Traffic of devices that have not signed in is not forwarded.
6. Select the user in the Firewall User Monitor and click
   **Deauthenticate**: the device is captured again and its next web request
   opens the login page.

## Limitations

- The portal is available on non-WAN interfaces with a manual IPv4 address,
  not on tunnel interfaces.
- The built-in login page offers the title, the message and the disclaimer;
  for a fully custom page use an external login page.
- IPv6 web requests are redirected only when the interface has a static IPv6
  address. The links to the login page use the interface's IPv4 address
  unless a **Host name** is set; IPv6-only devices need a host name with an
  AAAA record.
- Devices that have not signed in cannot open HTTPS sites without a
  certificate warning; sites with HTTP Strict Transport Security cannot be
  opened until the user has signed in.
- DHCP option 114 and DHCPv6 option 103 are announced only with the HTTPS
  login page.

## Related guides

- [Users and groups](users-authentication/users-groups.md) (guest groups and
  Guest Management)
- [Authentication settings](users-authentication/settings.md)
- [User identity](users-authentication/user-identity.md)
- [Interfaces & Zones](interfaces-zones.md)
- [Firewall Policy](firewall-policy.md)
- [DHCP](dhcp.md#captive-portal-uri-option-114): the captive portal URI handed out by DHCP
