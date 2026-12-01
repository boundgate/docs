# Local-In Policy

**Menu:** Policy & Objects > Local-In Policy (tabs **Local-In Policy** and
**Settings**)

Local-In policies decide traffic that is addressed to the firewall itself:
the web interface and SSH, ping, SNMP, the DNS and NTP services the firewall
offers to its networks, DHCP, and the VPN connections it terminates. Traffic
that passes *through* the firewall is handled by
[Firewall Policy](firewall-policy.md).

The page brings together everything that decides such traffic: the
policies you create, the services the firewall opens on its own, the
protections that run before them, and the implicit deny at the end. The
**Settings** tab adds Geo Blocking for the firewall itself and the automatic
blocking of port scanners.

## Concepts

### Opening and restricting

Two settings work together:

- **Administrative Access** on each interface
  ([Interfaces & Zones](interfaces-zones.md#administrative-access)) *opens*
  a management service: HTTPS, HTTP (redirect to HTTPS), SSH, PING or SNMP,
  separately for IPv4 and IPv6. The service listens on that interface and is
  allowed there.
- **Local-In policies** *restrict*. A **DENY** policy drops the traffic it
  matches. An **ACCEPT** policy opens nothing; it exempts the traffic it
  matches from the DENY policies below it.

To let only one workstation manage the firewall, tick HTTPS and SSH in the
Administrative Access of the interface, then add an ACCEPT policy for the
workstation followed by a DENY policy for everyone else. A service that is
not ticked in the Administrative Access stays closed whatever the policies
say.

The Administrative Access is enforced while **Enable Local-In policy** is on
(Settings tab). While it is off, the page shows that the policies are not
enforced, and traffic to the firewall is handled by the system's own rules.

### Evaluation order

Traffic to the firewall is checked in this order; the first entry that
decides ends the evaluation:

1. **Scan protection**: sources blocked for scanning (when enabled).
2. **Geo Blocking** of the Settings tab (when a profile is selected).
3. **System protections**: packets to port 0, the table of hosts that
   triggered the virus protection, bogon and private networks where the
   interface blocks them, and the hosts locked out after failed logins.
4. System services marked *Evaluated before the Custom policies*, for
   example the DHCP server and client.
5. **Custom**: the Local-In policies, from the lowest ID to the highest.
6. **Implicit - Admin**: the Administrative Access of each interface.
7. **Implicit - Network provided** and **Implicit - Other**: the services the
   firewall offers (see [Implicit services](#implicit-services)).
8. **Implicit Deny**.

Steps 1 and 2 apply also while the Local-In policies are switched off.

### Implicit services

The firewall opens the services it needs for its own configuration. They are
listed read-only below the custom policies, each with the interface (**From**
column), service, port and protocol:

| Group | Entries |
|---|---|
| Implicit - Admin | The Administrative Access of each interface (one row per service and IP version); a row *Anti-lockout: admin ports not ticked* where a management port is blocked because it is not ticked in the interface's Administrative Access |
| Implicit - Network provided | DHCP and DHCPv6 (server on interfaces with a DHCP server, client on interfaces that get their address by DHCP), DNS and NTP where the firewall serves them, IPv6 neighbour and router discovery |
| Implicit - Other | System protections, DHCP relay, DNS over TLS / HTTPS listeners of **Network > DNS Servers**, VPN listeners (IKE and ESP of IPsec tunnels, OpenVPN servers, WireGuard interfaces), certificate validation for ACME HTTP-01 while a certificate is requested, high availability (CARP, state synchronisation), traffic redirected to local services |
| Implicit - Default | The implicit deny |

These rows follow the configuration: adding a DHCP server or a VPN tunnel
adds its row, removing it removes the row. They cannot be edited or deleted;
a custom DENY policy above them can restrict them.

### Implicit deny

Traffic that no policy, Administrative Access entry or implicit service
accepted is handled by the **Implicit deny** setting:

| Value | Behaviour |
|---|---|
| System | Traffic falls through to the automatic system rules and then the system default deny. |
| Strict | Everything else is blocked at the end of the Local-In policy; only the services listed as implicit pass. |

**Log implicit deny** records the traffic blocked by the implicit deny in
**Log & Report > Local Traffic**.

### Protection against lock-out

Changes to traffic to the firewall can cut off the administrator's own
session. Several safeguards prevent that:

- Before an apply, the firewall checks whether the change would remove the
  management access of the current session and refuses it if so.
- Every apply runs with a **60-second rollback timer**. The browser confirms
  the change automatically once it has checked that the session still
  reaches the firewall. If the confirmation does not arrive in time, the
  previous Local-In configuration is restored.
- The confirmation is refused when the current session would be blocked by a
  policy or by Geo Blocking; the change is then rolled back.
- Addresses on the **Never lock out** list (**System > Settings**, Login
  lockout) are never blocked by Geo Blocking or scan protection.

## The Local-In policy list

![Local-In policy list with the custom policies and the implicit groups](../assets/screenshots/local-in-policy/localin-list.png)

The **Custom** group holds the policies in evaluation order; drag a policy to
move it. The implicit groups below it are collapsible bands with the number
of entries.

| Column | Content |
|---|---|
| ID | Position of the policy; policies are evaluated from the lowest ID |
| Name | Name of the policy (optional column) |
| From | Interface the traffic arrives on; *any* for custom policies |
| Source | Address objects, networks, devices, threat feeds or countries; *all* when unrestricted |
| Destination | *This Firewall* or specific firewall addresses |
| Service/Port | Services and service groups; *ALL* when unrestricted |
| Schedule | *always*, or the schedule that limits the policy |
| Action | ACCEPT or DENY |
| IP version, Log, Bytes / Hits | Optional columns |

Select a policy for its action bar (Edit, Clone, Disable, Delete), or
right-click it to insert a policy above or below it. When a policy still
names the fixed HTTPS or SSH service while the management port of the
firewall was changed, a banner offers **Use ADMIN-HTTPS / ADMIN-SSH**: the
built-in services *ADMIN-HTTPS*, *ADMIN-HTTP*, *ADMIN-SSH* and *ADMIN-SNMP*
always follow the configured management ports.

The **Takeover report** band lists how the firewall rules of an earlier
configuration were converted to Local-In and firewall policies when the
product was installed.

## Create a Local-In policy

1. Go to **Policy & Objects > Local-In Policy**.
2. Click **Create new**, or right-click a policy and insert
   the new one above or below it.
3. Enter a name and select the source, destination and services.
4. Select the action and, for ACCEPT, an optional Geo Blocking profile.
5. Click **Save**. The list opens and applies the change with the rollback
   timer.

![Editing a Local-In policy](../assets/screenshots/local-in-policy/localin-edit.png)

| Field | Description |
|---|---|
| Name | Up to 64 characters, no commas. |
| Source | Addresses and address groups, networks (for example *Guest network*), devices, threat feeds or countries; *all* matches every source. **Negate** (one entry only) matches everything except the selected source. |
| Destination | **This Firewall** matches every address of the firewall and the broadcasts and multicasts it receives. **Specific addresses** limits the policy to selected firewall addresses, for example the WAN address; type an address of the firewall in the search box to add it. **Negate** (one entry only) matches every firewall address except the selected one. |
| Service | Services and service groups. Empty matches all traffic (*ALL*). |
| Schedule | *always*, or a schedule object; outside the schedule the policy does not match. |
| Action | **ACCEPT** exempts the traffic from later DENY policies. **DENY** drops it silently. |
| Geo Blocking | ACCEPT policies only: a [Geo Blocking](security-profiles/geo-blocking.md) profile. Traffic of this policy from blocked countries is dropped before the policy applies. The Never lock out list and private addresses are never blocked. |
| IP version | **IPv4 + IPv6** (default), **IPv4** or **IPv6**. Objects without an address of the selected version are hidden in the pickers. |
| Log traffic | **All sessions** logs the traffic the policy handles to **Log & Report > Local Traffic**; **Off** logs nothing. |
| Comments | Optional description, shown under the name. |
| Enable this policy | A disabled policy stays in the list but is not evaluated. |

Local-In policies apply to traffic arriving on any interface. To limit a
policy to one side of the firewall, select that side's address as
destination, or select the networks of that side as source.

The panel on the right of an existing policy shows its ID and counters
(hits, bytes, active sessions, evaluations), how changes are applied and
links to related pages.

## Configure the Local-In settings

The **Settings** tab holds the settings that apply to all traffic to the
firewall. **Save** applies them with the same rollback timer.

![Local-In settings](../assets/screenshots/local-in-policy/localin-settings.png)

### General

| Field | Description |
|---|---|
| Enable Local-In policy | Switches the Local-In policies and the enforcement of the Administrative Access on. Before switching it on, a warning shows that traffic no policy, Administrative Access entry or system service accepts will be blocked. |
| Implicit deny | **System** or **Strict**, see [Implicit deny](#implicit-deny). |
| Log implicit deny | Logs traffic blocked by the implicit deny. Keep it on when scan protection is used: the detection reads these log entries. |

### Geo Blocking

Geo Blocking on this tab blocks connections to the firewall from the
countries of a profile: VPN listeners, administrative access and every other
service, before the Local-In policies and also while they are switched off.
The profile itself is defined under **Security Profiles > Geo Blocking**.

| Field | Description |
|---|---|
| Geo Blocking profile | **Off** (default) or a profile. A block-list profile blocks its countries; an allow-list profile allows only its countries. |
| Interfaces | Shown once a profile is selected: where the profile applies, usually the internet-facing interfaces. Internal interfaces are not needed: their clients have private addresses, which are never blocked. |
| Also connections from this firewall | Also blocks connections the firewall opens itself towards blocked countries on these interfaces, for example to VPN peers, update servers or DNS servers. Off by default. |

Below the fields the page shows whether the current session would be
blocked, and why not (private address, exception of the profile, Never lock
out list, network of the interface, country not blocked, or connection on
another interface). A change that would block the current session is
rolled back.

### Scan protection

Scan protection blocks sources that probe the firewall or the networks
behind it. A source whose blocked connection attempts reach many different
ports within the detection window is put on a block list for the block
duration, on the selected interfaces, for traffic to the firewall and
through it (for example to a published server). See also
[Scan Protection](security-profiles/scan-protection.md).

| Field | Description |
|---|---|
| Block port scanners | Switches scan protection on. Off by default. |
| Interfaces | Interfaces that are watched and protected, usually the internet-facing interfaces. |
| TCP port scan: ports | Number of different TCP ports with blocked connection attempts (SYN) within the window that blocks the source. 0 turns TCP detection off. Default 10. |
| UDP scan: ports | Number of different UDP ports with blocked datagrams within the window that blocks the source. Traceroute probes (ports 33434-33534) and late answers from DNS, NTP, QUIC and STUN servers are not counted. 0 turns UDP detection off. Default 10. |
| Detection window (seconds) | Period over which the ports are counted. Default 300, so that slow scanners that try one port every few seconds are caught as well. |
| Block duration (minutes) | How long a detected source stays blocked. Default 60. |
| Log blocked traffic of blocked sources | Also logs every packet dropped because its source is blocked. The block itself is always recorded as a security event. Off by default. |
| Exceptions | Address objects, groups and addresses that are never blocked, in addition to the Never lock out list. |

Private addresses, the networks of the firewall's interfaces, the Never lock
out list and the exceptions are never blocked. Only blocked attempts count:
connections to open ports never trigger a block. Detection reads the logged
blocks, so the default deny (or, with **Strict**, the implicit deny) must be
logged.

**Blocked sources** lists the sources currently blocked with the detection
(protocol, number of ports, interface), the time of the block and the time
remaining. **Unblock** releases the selected sources, **Unblock all**
releases every source, and **Refresh** reloads the list. A note shows
whether the current address of the administrator is exempt.

## Examples

### Management only from the administration workstation

In the demo configuration, the LAN interface has HTTPS and SSH ticked in its
Administrative Access, and the administration workstation is the address
object *Admin PC* (192.0.2.10). Guests on VLAN 30 must never reach the
management services:

| Policy | Source | Destination | Service | Action |
|---|---|---|---|---|
| Admin PC management | Admin PC | This Firewall | ADMIN-HTTPS, ADMIN-SSH | ACCEPT |
| Block guest management | Guest network | This Firewall | ADMIN-HTTPS, ADMIN-SSH, PING | DENY, logged |

1. Create *Admin PC management* with source *Admin PC*, services
   *ADMIN-HTTPS* and *ADMIN-SSH*, action ACCEPT.
2. Create *Block guest management* with source *Guest network* (Networks
   tab of the picker), services *ADMIN-HTTPS*, *ADMIN-SSH* and *PING*,
   action DENY and **Log traffic** set to **All sessions**.
3. Keep the order: the ACCEPT policy first.

To restrict management to the workstation entirely, change the source of the
second policy to *all*. The ACCEPT policy above keeps the workstation
exempt; check that the current session comes from *Admin PC* before applying,
otherwise the apply is refused or rolled back.

### Keeping SSH closed on the internet side

Leave SSH unticked in the Administrative Access of WAN and WAN2. Nothing else
is needed: a service that is not ticked is not reachable on that interface.
A DENY policy is only needed to restrict a service that is ticked, for
example to allow HTTPS on the WAN address only from the branch office.

### Blocking known attackers

Enable a block list under **Policy & Objects > Threat Feeds**, then create a
DENY policy with the threat feed as source, destination *This Firewall* and
service *ALL*. Place an ACCEPT policy for the management sources above it, so
that a feed listing an administrator's address cannot cut off management.

### Blocking scanners on the internet side

On the **Settings** tab, switch **Block port scanners** on, select WAN and
WAN2 and keep the defaults. A source that tries ten different closed ports
within five minutes is blocked for an hour on both interfaces.

## Verification

- **Bytes / Hits** in the list and the counters in the editor's side panel
  show whether a policy matches.
- **Log & Report > Local Traffic** shows the sessions of policies with
  logging on and the traffic dropped by the implicit deny.
- **Log & Report > Security** lists each scan protection block as a *Port
  scan* event, with the protocol, number of ports and interface.
- **Settings > Scan protection > Blocked sources** shows the sources blocked
  at the moment.
- The Geo Blocking section of the Settings tab shows whether the current
  session would be blocked.

## Limitations

- Local-In policies only restrict. A management service is opened only by
  the Administrative Access of an interface.
- A Local-In policy matches traffic on all interfaces; there is no interface
  selection.
- Existing sessions are not ended when a policy changes; the new policy
  applies to new connections.
- Scan protection counts distinct ports within a window, not packet rates;
  floods to a single port are not detected.
- The Geo Blocking field of a policy is available on ACCEPT policies only.

## Related guides

- [Interfaces & Zones](interfaces-zones.md#administrative-access): Administrative Access
- [Firewall Policy](firewall-policy.md): traffic through the firewall
- [Objects](objects.md): addresses, services and schedules used in policies
- [Geo Blocking](security-profiles/geo-blocking.md): country profiles
- [Monitoring & Logs](../monitoring-logs.md): Local Traffic and Security logs
- [DHCP](dhcp.md) and [DNS](dns.md): the services behind the implicit rows
- [Diagnostics](diagnostics.md#debug-flow): Debug Flow shows which rule handles a packet
