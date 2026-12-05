# Remote access

**Menus:** VPN > IPsec Tunnels; User & Authentication > User Groups;
Policy & Objects > Firewall Policy; Dashboard > IPsec Monitor; Dashboard >
Firewall User Monitor

## What it is

A remote access tunnel, also called a **dial-up tunnel**, lets users reach
the internal networks from wherever they are: a notebook in a hotel, a phone
on a mobile network. The users connect with the VPN client that is built
into their operating system, sign in with their user name and password or a
certificate, and receive an address from the firewall for the duration of
the connection.

One dial-up tunnel serves any number of users. For the firewall policies it
is one interface named after the tunnel, and the policies decide, per user
or user group, which networks and services each user reaches. The concepts
are explained in the [IPsec overview](index.md).

## The example network

The examples use the demo configuration: the dial-up tunnel *Remote-Access*
on the head office firewall, for the members of the group *Staff*.

![Remote access topology: users on the internet connect to the firewall through the dial-up tunnel Remote-Access and reach the office LAN and the DMZ](../../../assets/diagrams/ipsec/remote-access.svg)

| Object | Value |
|---|---|
| Tunnel | *Remote-Access*, IKEv2, pre-shared key and EAP, outgoing interface port2 (WAN), 203.0.113.2 |
| Client address ranges | 192.0.2.240/28 and 2001:db8:0:60::/64 |
| DNS server | This firewall |
| Accessible networks (split tunnel) | 192.0.2.0/25 (Office LAN) and 192.0.2.128/27 (DMZ) |
| User group | *Staff* with the local users *alice*, *bob* and *carol*; IPsec IKEv2 EAP allowed |
| Policy | *Remote access to LAN*: from *Remote-Access* to the LAN and the DMZ, for the group *Staff* |
| Address object | *Remote Users*: the client address ranges of the VPN tunnels |

## How it works

### How users sign in

Two authentications take place: the **firewall** proves its identity to the
client (with a pre-shared key or its certificate), and the **user** or the
device proves its identity to the firewall. How the user signs in depends on
the IKE version and the tunnel's settings:

| IKE | Firewall authenticates with | User or device signs in with | Users from |
|---|---|---|---|
| IKEv2, **EAP** on | Pre-shared key or certificate | User name and password (EAP-MSCHAPv2) | Local members of the user group; or the RADIUS servers of the group, to which the EAP exchange is relayed |
| IKEv2, **EAP** off | Pre-shared key or certificate | The same pre-shared key, or a client certificate issued by the **Peer Certificate CA** | No user sign-in; the device is admitted |
| IKEv1, **XAUTH** on | Pre-shared key or certificate | Group key or certificate, then user name and password (XAuth) | Local members, and users of the LDAP and RADIUS servers of the user group |
| IKEv1, **XAUTH** off | Pre-shared key or certificate | The same pre-shared key, or a client certificate | No user sign-in |

Signing in with EAP looks like this; the admission check at the end applies
to every tunnel with user sign-in:

```mermaid
sequenceDiagram
    participant C as Client
    participant F as Firewall
    participant R as RADIUS server (optional)
    C->>F: IKE_SA_INIT: proposals, Diffie-Hellman, nonce
    F->>C: IKE_SA_INIT: chosen proposal, Diffie-Hellman, nonce
    C->>F: IKE_AUTH: client identity, configuration request, traffic selectors (no AUTH: EAP wanted)
    F->>C: IKE_AUTH: firewall identity and AUTH (key or certificate), EAP identity request
    C->>F: EAP identity: user name
    F->>C: EAP-MSCHAPv2 challenge
    C->>F: EAP-MSCHAPv2 response
    alt local user
        F->>F: check against the stored password hash
    else group with RADIUS servers
        F->>R: EAP relayed in Access-Request
        R->>F: Access-Accept with Class (group)
    end
    F->>C: EAP success
    C->>F: IKE_AUTH: AUTH from the EAP keys
    F->>C: IKE_AUTH: AUTH, address, DNS servers, accessible networks, child SA
    F->>F: Admission: user in the tunnel's user group and in an enabled policy from the tunnel?
    alt admitted
        F->>F: user listed in the IPsec Monitor and the Firewall User Monitor
    else refused
        F->>C: delete IKE SA (event "Dial-up user refused")
    end
```

### Who may connect

A user is admitted when all of the following apply:

1. the password (or certificate) is correct;
2. the user is a member of the tunnel's **User Group**: a local member, or a
   user that an LDAP or RADIUS row of the group accepts;
3. an **enabled accept policy** with the tunnel as incoming interface lists
   the user or one of the user's groups as source, or lists no users at all.

Users who pass the first two checks but appear in no such policy are
disconnected right after the tunnel comes up, and the event *Dial-up user
refused* names the reason. Tunnels without user sign-in admit every client
that authenticates.

Each user has one connection per tunnel: a new sign-in with the same user
name replaces the previous one.

### Addresses, DNS and accessible networks

With **Mode Config** (on by default), the firewall hands each client its
settings during IKE_AUTH:

- a **tunnel address** from the client address range of each IP version
  that has one (IPv4, IPv6 or both);
- the **DNS servers**: this firewall, specified servers, or none;
- with **Enable Split Tunnel**, the **accessible networks**: the client sends
  only traffic for these networks through the tunnel and everything else
  directly to the internet. Without split tunnel, all of the client's
  traffic goes through the tunnel.

The accessible networks are sent per IP version: as the IKEv2
configuration attributes for internal subnets, and with IKEv1 also as the
split-include attribute that IKEv1 clients read. Whether a client follows
them is up to the client; what it may reach is decided by the policies.

## Configuration example

### 1. Prepare the user group

Remote users sign in with EAP-MSCHAPv2, which needs an additional hash of
each local user's password. Prepare the group under **User &
Authentication > User Groups** (see [Users and
groups](../../users-authentication/users-groups.md)):

1. Create or edit the group, for example *Staff* with the members *alice*,
   *bob* and *carol*.
2. Set **IPsec IKEv2 EAP** to **Allow**.
3. Set the password of members that had one before the group allowed IPsec
   IKEv2 EAP once more (the same password is fine). The firewall stores the
   additional hash when the password is set; members without it are listed
   below the switch. See [Passwords for IPsec
   EAP](../../users-authentication/users-groups.md#passwords-for-ipsec-eap).

=== "IKEv2"

    - **Local users** sign in with EAP-MSCHAPv2 when the group allows IPsec
      IKEv2 EAP.
    - **RADIUS users**: add the RADIUS server as a remote group row of the
      group, with the Class value the server returns (for example *Staff*).
      When the group has RADIUS rows, all sign-ins to the tunnel are relayed
      to RADIUS; the RADIUS server must accept EAP-MSCHAPv2. Local members
      of such a group cannot sign in to this tunnel; give them a second
      tunnel.
    - **LDAP users** cannot sign in with EAP-MSCHAPv2. Put a RADIUS server
      in front of the directory, or use IKEv1 with XAuth.

=== "IKEv1"

    XAuth checks the password on the firewall: local members and the users
    of the group's LDAP and RADIUS rows can sign in. **IPsec IKEv2 EAP** is
    not needed.

### 2. Create the dial-up tunnel: Network

Go to **VPN > IPsec Tunnels**, click **Create New**, enter the name (for
example *Remote-Access*) and choose **Dialup User** as **Remote Gateway**.
The Network section then offers the client settings.

<figure markdown="span">
  ![Edit VPN Tunnel: Remote-Access with the Network section and the side panel with the client profiles](../../../assets/screenshots/ipsec/dialup-network.png)
  <figcaption markdown="span">**VPN > IPsec Tunnels**, editor of the dial-up tunnel *Remote-Access*: general settings and **Network** section with client address ranges, DNS and accessible networks; the side panel offers the [client profiles](#client-profiles)</figcaption>
</figure>

| Field | Description |
|---|---|
| IP Version | IP version of the outer address the clients connect to. |
| Remote Gateway | **Dialup User**. |
| Interface | The interface the clients connect to, for example port2 (WAN). |
| Local Gateway | **Interface Address**, or **Specify** another address of the interface. |
| Mode Config | Clients get an address, DNS servers and the accessible networks from the firewall. Keep it on: policies identify the tunnel's traffic by its client address ranges. |
| Client Address Range (IPv4) | A subnet or a range `start-end`, for example 192.0.2.240/28. It must not overlap the firewall's networks or the range of another dial-up tunnel. Leave it empty to give no IPv4 addresses. |
| Client Address Range (IPv6) | The same for IPv6, for example 2001:db8:0:60::/64. At least one of the two ranges is required. |
| DNS Server | **This Firewall**: the firewall's address on the internal network, reached through the tunnel; DNS from the client address ranges is allowed in Local-In automatically. **Specify**: up to four **DNS Servers**, one per row. **None**: clients keep their own DNS servers. |
| Enable Split Tunnel | On: only the **Accessible Networks** go through the tunnel. Off: all client traffic goes through the tunnel. |
| Accessible Networks | Address objects of type subnet, range or host, or networks, one per row, for example 192.0.2.0/25 and 192.0.2.128/27. |
| NAT Traversal | **Enable** or **Forced**. Most clients are behind NAT; detection is automatic. |
| Dead Peer Detection | Removes the SAs of clients that disappear without signing off. Keep it on. |
| DPD Retry Count / DPD Retry Interval (s) | As for [site-to-site tunnels](site-to-site.md#1-create-the-tunnel-network). |
| Add Route | Advanced. While a client is connected, a host route to its tunnel address points into the tunnel. On by default. |
| IKE Fragmentation, MOBIKE | Advanced. As for site-to-site tunnels; MOBIKE keeps IKEv2 clients connected when they move between networks. |
| Device Creation | Advanced, informational: all users share one interface named after the tunnel. |

With **This Firewall**, the firewall picks the address of an internal
interface that lies in the accessible networks (otherwise the first internal
interface), per IP version of the client address ranges.

### 3. Authentication

<figure markdown="span">
  ![Tunnel editor of Remote-Access: Authentication section](../../../assets/screenshots/ipsec/dialup-authentication.png)
  <figcaption markdown="span">Editor of *Remote-Access*, continued: the **Authentication** section with EAP and the user group *Staff*</figcaption>
</figure>

| Field | Description |
|---|---|
| Method | How the firewall authenticates itself: **Pre-shared Key** or **Signature** (certificate). |
| Pre-shared Key | The key the clients enter. Never shown again after saving. |
| Certificate | Signature: the firewall's certificate, issued for the name the clients dial. |
| Peer Certificate CA | Signature: the CA of the client certificates. Not needed when users sign in with EAP. |
| IKE | **Version 2** (default) or **Version 1**. |
| Accepted Peer ID | Empty: any client identity. Several dial-up tunnels on the same address and IKE version are told apart by the identity the clients send; see [Several dial-up tunnels](#several-dial-up-tunnels-on-one-address). |
| Peer ID Type | Shown when a peer ID is entered; **Automatic** reads `user@name` as a name (FQDN). |
| User Group | The group whose members may connect. Required with EAP or XAuth. The hint below it shows how the members sign in, for example *Local members (3) sign in with EAP-MSCHAPv2*. |

=== "IKEv2"

    | Field | Description |
    |---|---|
    | EAP | On (default): users sign in with user name and password (EAP-MSCHAPv2, relayed to RADIUS when the user group has RADIUS servers). Off: clients authenticate with the pre-shared key or a client certificate only. |
    | EAP Peer Identification | **Send EAP Identity Request** (default): the firewall asks for the user name in EAP. **Use IKEv2 IDi Payload**: the client's IKE identity is the user name, for clients that do not answer the identity request. |

=== "IKEv1"

    | Field | Description |
    |---|---|
    | Mode | **Main (ID protection)** or **Aggressive**. Clients that send a group name as identity together with a pre-shared key, such as the IKEv1 VPN type of Apple devices, use aggressive mode. |
    | XAUTH | **Disabled**, **PAP Server**, **CHAP Server** or **Auto Server**. All three server types ask the client for user name and password, which the firewall checks. |

    For a group name, enter it as **Accepted Peer ID** with **Peer ID Type**
    **Key ID**.

For the example, the tunnel *Remote-Access* uses a pre-shared key, IKE
version 2, EAP with **Send EAP Identity Request**, and the user group
*Staff*.

### 4. Phase 1 and phase 2

The **Phase 1 Proposal** section is the same as for site-to-site tunnels.
Keep proposals that the clients support; the defaults cover the clients built
into current operating systems. The Windows profile takes the first proposal
that Windows supports: in phase 1 AES or AES-GCM with SHA1, SHA256 or SHA384,
in phase 2 AES with SHA1 or SHA256, or AES-GCM, and Diffie-Hellman group 2,
14, 19 or 20 in both. If the tunnel has none, the script says so.

The phase 2 selector of a dial-up tunnel is created with `0.0.0.0/0` on both
sides and holds the phase 2 proposal, PFS and lifetimes. Its addresses are
not used: the local side of each client's SA covers everything, and the
remote side is the address the client received. With IKEv1, CHACHA20POLY1305
is not offered in phase 2.

Click **Save**.

### 5. Allow the users' traffic

Create a policy with the dial-up tunnel as incoming interface in **Policy &
Objects > Firewall Policy**:

| Field | Value |
|---|---|
| Name | Remote access to LAN |
| Incoming interface | Remote-Access |
| Outgoing interface | Internal, port4 (DMZ) |
| Source | Address *Remote Users* (the client address ranges) and the user group *Staff* |
| Destination | Office LAN, DMZ Servers |
| Service | HTTPS, SSH, RDP, Mail |
| NAT | Off |

Different groups can get different policies from the same tunnel, for
example a policy for the group *Engineering* to further servers. A user who
is in the tunnel's user group but in no policy from the tunnel is refused
when connecting.

### Internet access through the tunnel

With **Enable Split Tunnel** off, the clients send all their traffic through
the tunnel. Allow internet access with a second policy:

| Field | Value |
|---|---|
| Incoming interface | Remote-Access |
| Outgoing interface | SD-WAN |
| Source | Remote Users, group *Staff* |
| Destination | all |
| Service | ALL, or the services users may use |
| NAT | On |

Security profiles on this policy inspect the users' web traffic as for users
in the office.

### A certificate for the firewall

The VPN clients of Windows and Android verify the firewall by its
certificate; they cannot combine a pre-shared key with EAP. For them:

1. Create a certificate for the name the clients dial, for example
   `vpn.example.com`, with this name as DNS entry of the subject alternative
   names, in **System > Certificates** (see
   [Certificates](../../system/certificates/index.md)). A certificate from a
   public CA is trusted by the devices already; a certificate from an own CA
   needs that CA installed on every device.
2. In the tunnel, set **Method** to **Signature** and select the
   **Certificate**. Keep **EAP** on.
3. Publish the name in DNS with the firewall's public address.

Apple devices and the strongSwan client also work with a certificate, so
one tunnel with **Signature** and EAP serves all of these clients.

### Client certificates instead of passwords

For managed devices, the device can sign in with a certificate instead of a
user password:

1. Issue a certificate for each device from a CA, and import that CA on the
   firewall.
2. In the tunnel, set **Method** to **Signature**, select the firewall's
   **Certificate** and, as **Peer Certificate CA**, the CA of the devices.
3. Switch **EAP** (IKEv2) or **XAUTH** (IKEv1) off. No user group is needed.

Every device with a valid certificate of that CA is admitted; the policies
from the tunnel then apply to the client address ranges. To admit users
individually, keep EAP on in addition to the certificates.

### Several dial-up tunnels on one address

Several dial-up tunnels can use the same interface and IKE version, for
example one for staff with local users and one for contractors whose
group uses a RADIUS server. The firewall chooses the tunnel by the identity
that the client sends, so each tunnel needs its own **Accepted Peer ID**,
and at most one of them may accept any identity. Saving reports a conflict.
Keep the tunnel used by Windows clients on "any peer ID": Windows sends its
IP address as identity.

## Client setup

### Client profiles

The information panel of a saved dial-up tunnel offers configuration files
for the VPN clients built into the operating systems. Enter the name or
address the clients dial, or leave the field empty: the firewall then uses
the first DNS name of its certificate, else the **Local ID** if it is a name
or an address, else the interface address.

| Profile | Needs | Content |
|---|---|---|
| **Windows (PowerShell, IKEv2)** | IKEv2, **Signature** | A PowerShell script that creates the connection with EAP (or the machine certificate when EAP is off), sets the IPsec algorithms from the tunnel's proposals and adds the accessible networks as routes |
| **Apple (IKEv2 .mobileconfig)** | IKEv2 | A configuration profile with the server, identities, algorithms, EAP and PFS |
| **Apple (IKEv1)** | IKEv1, **Pre-shared Key**, XAUTH | A configuration profile with the server, group name (the **Accepted Peer ID**) and XAuth |

The pre-shared key is never part of a download. The Apple profiles contain
the placeholder `ENTER-THE-PRE-SHARED-KEY`: replace it with the key before
installing the profile, or distribute the profile through device management.
The profiles are not signed.

### Windows

- Use IKEv2 with **Signature** and EAP. The CA of the firewall's
  certificate must be in the computer's trusted root certification
  authorities, and the certificate must be issued for the name in the
  connection.
- Run the downloaded script in PowerShell as the user who connects (add
  `-AllUserConnection` to the first command, as administrator, for a
  connection for all users). Connect from the network menu and enter user
  name and password.
- Windows does not apply the accessible networks sent by the firewall; the
  script adds them as routes of the connection. Without the script, enable
  split tunnelling and add the routes on the connection.
- Windows sends its IP address as identity: leave **Accepted Peer ID** empty.

### macOS, iOS and iPadOS

- Install the IKEv2 profile (after entering the pre-shared key), or create
  the connection in the VPN settings: type IKEv2, the server name, as
  **Remote ID** the firewall's **Local ID** (or the server name), as
  **Local ID** the tunnel's **Accepted Peer ID** (or empty), user
  authentication by user name.
- A pre-shared key and EAP work together; with **Signature** the
  firewall's certificate must be trusted by the device.
- For the IKEv1 VPN type (group name, shared secret and user password), use
  an IKEv1 tunnel in **Aggressive** mode with XAUTH and the group name as
  **Accepted Peer ID** of type **Key ID**.

### Android

- The built-in VPN client offers IKEv2 with user name and password (EAP
  MSCHAPv2) and IKEv2 with a client certificate. Both verify the firewall
  by its certificate: use **Signature**, install the CA of the firewall's
  certificate on the device if it is not a public CA, and enter the name
  in the certificate as server identifier.
- The strongSwan app works in the same way: profile type IKEv2 EAP (user
  name and password) or IKEv2 certificate, with the server name of the
  firewall's certificate.

## Result

When a user has connected:

- **Dashboard > IPsec Monitor** shows *Remote-Access* with the number of
  connected users; expanding it lists each user with groups, sign-in method
  (for example *EAP · Local*), tunnel address, public address, traffic and
  uptime. **Disconnect** ends a user's session.

<figure markdown="span">
  ![Dashboard > IPsec Monitor with a site-to-site tunnel and a connected user](../../../assets/screenshots/ipsec/ipsec-monitor.png)
  <figcaption markdown="span">**Dashboard > IPsec Monitor**: *Branch-Office* up, and *Remote-Access* expanded with the connected user *alice*</figcaption>
</figure>

- **Dashboard > Firewall User Monitor** lists the user with the tunnel
  address, so policies with users or groups as source match the user's
  traffic and logs name the user.
- **Log & Report > Events**, type VPN Events, shows *Dial-up user connected*
  with the tunnel, user and public address.
- The client shows its tunnel address (for example 192.0.2.241), the
  firewall as DNS server, and routes for 192.0.2.0/25 and 192.0.2.128/27.

## Why it works

### Policy-based SAs on a shared interface

A dial-up tunnel does not get its own tunnel interface. Each client's child
SA is policy-based: its selectors are everything on the firewall's side and
the client's tunnel address on the remote side. The firewall offers
everything (`0.0.0.0/0`, `::/0` for the IP versions that have a client
address range) because many clients propose everything and some reject a
narrower answer; IKEv1 cannot narrow selectors at all. The accessible
networks therefore travel as configuration attributes, and the policies of
the tunnel interface decide what passes.

Decrypted packets of all dial-up tunnels arrive on one system interface. The
firewall assigns them to a tunnel by their source address in the tunnel's
client address ranges, which is why the ranges must not overlap and why the
policies refer to the tunnel by name. Replies are routed to the client's
tunnel address: **Add Route** installs a host route into the tunnel while the
client is connected.

### Admission after the sign-in

The password check is done by the IKE daemon (EAP-MSCHAPv2 against the
stored hash, relayed EAP for RADIUS) or, for XAuth, by the firewall's user
authentication. When the client's SA comes up, the firewall checks the
user against the tunnel's user group and the policies. Admitted users are
entered in the firewall's user identity table with their tunnel addresses,
which is how policies with users and groups as source and the logs know
them. When the SA goes down, the entries are removed.

### Why EAP-MSCHAPv2 needs the extra hash

EAP-MSCHAPv2 is a challenge-response method: the password is never sent, and
the firewall must compute the expected response from the NT hash of the
password. The firewall's normal password storage cannot be converted into
it, so the NT hash is stored in addition, only for local users in a group
that allows IPsec IKEv2 EAP, and deleted again when the group stops allowing
it. An LDAP directory does not return either the password or this hash,
which is why directory users sign in through RADIUS or with XAuth, where the
firewall receives the password itself.

## Verification

1. **Dashboard > IPsec Monitor**: the user is listed under *Remote-Access*.
2. **Dashboard > Firewall User Monitor**: the user appears with the tunnel
   address, the source *IPsec* and the method *EAP (Local)*.
3. **Policy & Objects > Firewall Policy**: the counters of *Remote access to
   LAN* increase; with logging on, **Log & Report > Forward Traffic** lists
   the sessions with the user name.
4. On the client: resolve an internal name through the firewall's DNS, and
   open a service in the LAN.

## Troubleshooting

| Symptom | Likely cause | What to check |
|---|---|---|
| The client reports an authentication failure before asking for the password | The client does not accept the firewall's authentication | Windows and Android need **Signature**; the certificate's name must match the server name in the client; the CA must be trusted on the device |
| The password is refused | Wrong password, user not in the group, or EAP hash missing | User & Authentication: the user is in the group, enabled, not expired; *EAP password missing* (set the password again); for RADIUS, the server's log |
| The client connects and is disconnected at once | Admission refused | **Log & Report > Events**, *Dial-up user refused*: the reason names the missing group membership or policy |
| A user of an LDAP directory cannot sign in with IKEv2 | EAP-MSCHAPv2 cannot be checked against LDAP | Use RADIUS in front of the directory, or IKEv1 with XAuth |
| Clients land in the wrong tunnel or fail with *no matching tunnel* | Several dial-up tunnels on one address | **Accepted Peer ID** of the tunnels and the identity the clients send |
| Connected, but internal names do not resolve | DNS server not reachable or not sent | **DNS Server** setting; with **Specify**, a policy from the tunnel to the DNS server |
| Connected, but no internal network reachable | Policy or client routes | The policy from *Remote-Access* (source addresses, user group, destination, service); the accessible networks on the client; Windows: the routes of the connection |
| Connected, but no internet access | Split tunnel off without an internet policy | Policy from *Remote-Access* to the SD-WAN zone with NAT |

## Limitations

- A dial-up tunnel admits the members of one user group; further groups
  can be distinguished by the policies.
- A tunnel's IKEv2 EAP sign-ins are either checked locally or relayed to
  RADIUS: a user group with RADIUS rows relays all sign-ins.
- Users of LDAP servers cannot sign in with EAP-MSCHAPv2.
- EAP-MSCHAPv2 sign-in of local users needs the password to have been set
  while the user's group allows IPsec IKEv2 EAP.
- The selectors of a dial-up SA always cover everything on the firewall's
  side; the accessible networks are sent to the clients as configuration
  attributes.
- The client profiles are not signed and never contain the pre-shared key.

## Related guides

- [IPsec overview](index.md), [Site-to-site tunnels](site-to-site.md),
  [Monitoring & troubleshooting](monitoring.md)
- [Users and groups](../../users-authentication/users-groups.md),
  [LDAP and RADIUS servers](../../users-authentication/ldap-radius.md),
  [User identity](../../users-authentication/user-identity.md)
- [Firewall Policy](../../firewall-policy.md),
  [Certificates](../../system/certificates/index.md)
- [Firewall User Monitor](../../../monitoring/firewall-user-monitor.md)
