# Application Control

**Menu:** Security Profiles > Application Control, Security Profiles >
Application Signatures

An application control profile recognises the applications in the traffic of
a firewall policy, such as remote access tools, file sharing services, video
streaming or social networks, and decides per application or per category
whether the traffic is allowed, monitored, blocked or reset. Unlike a firewall
policy, which matches addresses and ports, application control identifies the
application even when it uses common ports such as 443.

Profiles are attached to ACCEPT policies in
[Firewall Policy](../firewall-policy.md). They work in flow-based and
proxy-based policies.

## Concepts

### How applications are identified

Identification runs in the inspection instance of the policy, the same
engine process that runs its [IPS](intrusion-prevention.md) and certificate
inspection profiles. Each application in the catalogue is described by one or
more of the following:

| Method | Description |
|---|---|
| Server name | The name a client announces when it opens a TLS or QUIC connection (SNI), and the host name of plain HTTP requests. Most web and cloud applications are recognised this way. |
| Protocol | Protocols the engine recognises by their content, for example SSH, RDP, VNC, SMB, FTP or Telnet, on any port. |
| Signatures | Content patterns of the application, including referenced signatures of the downloaded IPS rule set. |
| Address lists | The published address ranges of the service in the [Internet Service Database](internet-service-database.md). |

The catalogue entry of an application also lists its **default ports**. They
are used by the option that blocks applications on non-standard ports.

### Categories and attributes

Every application belongs to one category:

Business, Cloud/IT, Collaboration, Email, Game, General Interest,
Generative AI, IoT / Smart Home, Network Service, P2P,
Proxy/VPN/Anonymizer, Remote Access, Social Media, Cloud Storage, Update,
Video/Audio and VoIP.

In addition, each application has a **risk** (Low, Medium, Elevated, High,
Critical), a **popularity** (one to five), a **vendor**, one or more
**technologies** (Browser-Based, Client-Server, Network-Protocol,
Peer-to-Peer) and optional **behaviors** (Excessive-Bandwidth, Evasive,
Tunneling, Cloud, File-Transfer). Filter exceptions select applications by
these attributes.

### Actions

| Action | Effect |
|---|---|
| Allow | The traffic passes. With **Log allowed applications** the application is named in the traffic log. |
| Monitor | The traffic passes and a security event is recorded. |
| Block | The traffic is dropped. The client waits until it times out. |
| Reset | The traffic is dropped and TCP connections are reset, so the client fails at once. Non-TCP traffic is dropped. |

### Order of evaluation

For each application the profile decides in this order:

1. An **application override** for this application.
2. The first **filter override** whose attributes match the application.
3. The action of the application's **category**.
4. **Allow**, when none of the above applies.

### Flow-based and proxy-based policies

In a **flow-based** policy, blocked connections are dropped or reset and the
browser shows a connection error. In a **proxy-based** policy the profile
also inspects every web request that passes through the proxy: plain HTTP
always, and HTTPS when the policy uses full SSL inspection. A blocked web
application then receives an *Application blocked* page naming the
application, its category, the profile and the policy. HTTPS that is not
decrypted is judged by its server name and ends with a connection error.

## The Application Control page

![Application control profiles](../../assets/screenshots/application-control/profile-list.png)

| Column | Description |
|---|---|
| Name | Profile name. |
| Categories | Summary of the category actions, the number of application overrides and the number of filter overrides, or *All applications allowed*. |
| Options | **QUIC inspected** or **QUIC blocked**, **Default ports enforced**. |
| Status | State of the inspection instance that runs the profile (**Running**, **Starting**, **Stopped**, **Failed**, **Not enough memory**) with its port, or *Not in use*. |
| Comments | Description. |
| Ref. | Number of firewall policies that use the profile. |

## Create an application control profile

1. Go to **Security Profiles > Application Control** and click **Create
   New**, or select a profile and choose **Clone**.
2. Enter a **Name** and, optionally, **Comments**.
3. Under **Categories**, select one or more categories with their check
   boxes and click **Allow**, **Monitor**, **Block** or **Reset** above the
   table. The **Action** menu in the **All Categories** row sets the same
   action for every category at once; **Search categories** narrows the
   table.
4. Under **Application and Filter Exceptions**, add single applications and
   filters with their own action (see below).
5. Set the **Options**.
6. Click **Save**.
7. Attach the profile to a policy: open the policy in **Policy & Objects >
   Firewall Policy**, switch on **Application Control** under **Security
   Profiles** and select the profile.

![Editing the application control profile Office](../../assets/screenshots/application-control/profile-edit.png)

### General and categories

| Field | Description |
|---|---|
| Name | Up to 35 letters, digits, dots, dashes and underscores; unique. |
| Comments | Free text shown in the list. |
| Categories | One action per category: **Allow**, **Monitor**, **Block** or **Reset**. Each row shows the number of applications in the category. Categories without a setting allow their applications. |

### Application and Filter Exceptions

| Field | Description |
|---|---|
| Application overrides | Single applications with their own action. They take precedence over filter overrides and categories. **Add Signatures** opens the catalogue: search by application, vendor or server name, select the applications, choose the action and click **Use Selected Signatures**. |
| Filter overrides | Filters with an action for every application that has the selected attributes. **Add Filter** opens the filter editor with **Risk**, **Popularity**, **Technology**, **Behavior** and **Vendor**; the editor shows how many applications of the catalogue the filter matches. Within one attribute any selected value matches; all selected attributes must match. The first matching filter wins. |

### Options

| Field | Description |
|---|---|
| Block applications on non-standard ports | An allowed or monitored application that uses a port outside its default ports (for example SSH on port 443) is blocked. Off by default. |
| Always allow DNS (logged) | DNS queries are never blocked by this profile (default). When off, the DNS lookups of blocked applications are dropped as well: clients fail faster, but a domain shared with other services can break them. |
| QUIC | **Inspect** (default): QUIC (HTTP/3 over UDP) passes and is identified by its server name. **Block**: QUIC is dropped, browsers fall back to TLS over TCP, where applications are identified reliably. |
| Show a block page for blocked web applications | Information only: flow-based policies cannot show a page. Use a proxy-based policy for block pages. |
| Log allowed applications | Names the application of allowed traffic in the traffic log (**Application Name** column in **Log & Report > Forward Traffic**). When off, only monitored and blocked applications are recorded. On by default. |

The right-hand pane summarises the applications per action, shows the
catalogue version, explains how applications are identified and lists the
policies that use the profile.

## Application Signatures

**Security Profiles > Application Signatures** lists every application of
the catalogue.

![Application Signatures](../../assets/screenshots/application-control/signatures.png)

At the top, three charts show the applications by **Category**,
**Technology** and **Risk**. Click an entry of a chart legend to filter the
list by it. The search field finds applications by name, vendor or server
name.

| Column | Description |
|---|---|
| Name | Application name, with its vendor below. |
| Category | Application category. |
| Technology | Browser-Based, Client-Server, Network-Protocol and / or Peer-to-Peer. |
| Popularity | One to five stars. |
| Risk | Low, Medium, Elevated, High or Critical. |

Click an application to see its details: default ports, server names
(*exact* marks names that match only that host, not its subdomains),
protocols, signatures, Internet Service Database address lists and notes.
This tells you exactly what the profile looks for, which is useful when an
application is not recognised as expected.

The footer names the catalogue version and its origin. The catalogue is
shipped with the firewall and is updated together with the other security
data; see [Security updates](security-updates.md).

## Examples

### Remote access tools in the office

In the demo configuration, the policy *LAN to Internet* uses the profile
*Office*:

| Application | Action | Reason |
|---|---|---|
| SSH | Monitor | Allowed for administrators, but every connection is recorded. |
| FTP | Monitor | Legacy file transfers are allowed and recorded. |
| Telnet | Block | Unencrypted remote logins are not permitted. |

All categories allow their applications, and **Log allowed applications** is
on, so the traffic log names every recognised application.

1. Create the profile *Office* with the comment *Remote access
   applications*.
2. Under **Application and Filter Exceptions**, click **Add Signatures**,
   search for `ssh`, select *SSH*, choose **Monitor** and click **Use
   Selected Signatures**. Do the same for *FTP*.
3. Add *Telnet* with the action **Block**.
4. Save and select the profile under **Application Control** in the policy
   *LAN to Internet*.

The demo clients open SSH, FTP and Telnet sessions to a server on the
internet. **Log & Report > Security** shows events such as *Application:
FTP (Cloud Storage) monitored by Application Control 'Office'*, and the
Telnet connections are dropped. Because SSH is recognised by its protocol,
it is also recorded when it runs on a port other than 22.

### Blocking risky categories

To block anonymizers and peer-to-peer file sharing for all users:

1. Set the categories **Proxy/VPN/Anonymizer** and **P2P** to **Block**.
2. Add a filter override with **Risk** *Critical* and the action
   **Block**, so critical applications of other categories are blocked too.
3. Set **QUIC** to **Block**, so browsers use TLS and the server names are
   always visible.
4. Switch on **Block applications on non-standard ports**, so allowed
   applications cannot be misused as tunnels on other ports.

### Allowing one application of a blocked category

If the category **Video/Audio** is blocked but a training platform must
work, add the platform as an application override with **Allow**. Application
overrides take precedence over categories.

## Verification

- **Status:** the profile list shows the instance state. An instance is
  shared with the IPS and certificate inspection profiles of the same
  policies; see **Security Profiles > Intrusion Prevention**, tab
  **Inspection Instances**.
- **Events:** **Log & Report > Security** (view *Application Control*) lists
  monitored and blocked applications with the policy and profile. The
  **Security** dashboard counts them, and **Log & Report > Top Views**
  ranks applications.
- **Traffic log:** with **Log allowed applications**, **Log & Report >
  Forward Traffic** shows the **Application Name** of allowed sessions.
- **Catalogue:** **Security Profiles > Application Signatures** shows what
  an application is recognised by.
- **Lookup:** **Security Profiles > Diagnostics** shows what each profile
  does for a host name; see [Diagnostics](diagnostics.md).

## Troubleshooting

| Symptom | What to check |
|---|---|
| A blocked application still works | Is the profile's instance **Running**? While it is down and fail open, traffic passes uninspected. Does the application use QUIC? Set **QUIC** to **Block**. Does the client reach the application through a VPN or proxy? Then only the tunnel is visible. |
| An application is not named in the logs | Is **Log allowed applications** on? Is the server name the client uses listed for the application in **Application Signatures**? |
| Another service broke after blocking an application | The two may share a domain. With **Always allow DNS (logged)** off, DNS lookups of the shared domain are dropped too: switch the option on, or allow the affected application with an application override. |
| A tool stopped working on a custom port | **Block applications on non-standard ports** is on and the tool uses a port outside its default ports. Switch the option off for this profile or use a separate policy for the tool. |

## Limitations

- Identification uses server names, protocols, signatures and address
  lists. Traffic without a visible server name is not identified unless a
  protocol signature or address list matches: connections with Encrypted
  Client Hello, traffic inside VPNs and proxies, and applications that only
  use bare IP addresses or their own encryption over UDP.
- Functions inside an application (for example chat versus file upload)
  are not distinguished.
- Content delivered from shared content delivery networks under the
  network's own names is not attributed to the application.
- Flow-based policies cannot show a block page.
- A profile runs in the inspection instance of the policy, which needs
  memory; each different combination of profiles used by policies runs in
  its own instance.

## Related

- [Security Profiles](index.md)
- [Intrusion Prevention](intrusion-prevention.md)
- [SSL/SSH and certificate inspection](ssl-inspection.md)
- [Internet Service Database](internet-service-database.md)
- [Firewall Policy](../firewall-policy.md)
