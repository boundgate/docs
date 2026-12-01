# LDAP and RADIUS servers

**Menus:** User & Authentication > LDAP Servers; User & Authentication >
RADIUS Servers

LDAP and RADIUS servers let the firewall check the passwords of users who
are managed elsewhere, typically in Windows Active Directory, and learn the
groups they belong to. A server is defined once and used wherever users are
checked:

- [user groups](users-groups.md#user-groups) with remote groups (every user
  of the server, or members of a directory group);
- remote users of [User Definition](users-groups.md#create-a-remote-user);
- remote administrators and the administrator login (**System >
  Administrators**, **System > Settings**);
- VPN sign-ins and the [captive portal](../captive-portal.md), through the
  user groups they admit.

An Active Directory server can also identify users on their computers
without a sign-in: see
[logged-on user detection](user-identity.md#logged-on-user-detection).

## Concepts

### How an LDAP sign-in works

With the bind type **Regular**, the firewall connects to the directory with a
bind account, searches the user below the **Distinguished Name** by the
**Common Name Identifier** attribute (for Active Directory
`sAMAccountName`), then connects again as the user with the password that
was entered. If this second bind succeeds, the password is correct. The
groups of the user come from the **group membership attribute**, normally
`memberOf`, which lists the distinguished names of the user's groups.

The bind account needs read access to the user objects only. Use an ordinary
directory account, not an administrator.

### How a RADIUS sign-in works

The firewall sends an Access-Request with the user name and password,
protected by the shared secret, and the server answers with Access-Accept or
Access-Reject. Group information comes from the **Class** attribute of the
Access-Accept: configure the RADIUS server (for example a network policy
server) to return a Class value per group of users, such as `Staff`.

### Transport security

LDAP passwords travel to the directory in the bind request. Use **LDAPS**
(TLS from the start, port 636) or **STARTTLS** (TLS on port 389) and keep
**Verify server certificate** on, so that the firewall talks to the real
directory. Active Directory refuses unprotected simple binds when LDAP
signing is enforced. RADIUS protects the password with the shared secret;
use a long random secret.

## LDAP Servers

![User & Authentication > LDAP Servers](../../assets/screenshots/users-authentication/ldap-list.png)

| Column | Content |
|---|---|
| Name | Server name, used in user groups and users |
| Server | Host name or address, and port |
| Common Name Identifier | Attribute that holds the login name |
| Distinguished Name | Base of the user search |
| Bind Type | Regular or Anonymous |
| Secure Connection | Off, STARTTLS or LDAPS |
| User detection | Off, or On with the number of domain controllers read (Active Directory only) |
| Administrator login | *Used* when the server is selected for the administrator login |
| Ref. | Number of user groups, users, VPNs, captive portals and administrators that use the server |

A server that is in use cannot be deleted or renamed. A server used for the
administrator login can only be changed by an administrator with full
access, and the editor shows a warning that changes affect logins to the
firewall.

### Create an LDAP server

1. Go to **User & Authentication > LDAP Servers** and click **Create New**.
2. Choose the **Server type**. It fills in the usual attribute values of the
   directory.
3. Enter the connection and the bind account.
4. Click **Test Connectivity**, then **Test User Credentials** with a user of
   the directory (see [Test a server](#test-a-server)).
5. Click **OK**.

![LDAP server Example-AD](../../assets/screenshots/users-authentication/ldap-edit.png)

| Field | Description |
|---|---|
| Name | Up to 64 letters, digits, spaces and `_ + - .`. |
| Server type | **Windows Active Directory** (`sAMAccountName`, `memberOf`, only enabled user accounts) or **Generic LDAP** (`uid`, `memberOf`), for example OpenLDAP. The values stay editable. Only Active Directory servers offer logged-on user detection. |
| Server IP/Name | Host name or address of the directory server. With certificate verification use the name in the server's certificate (for a domain controller its fully qualified name), not its address. |
| Server Port | Default 389; 636 is set when **LDAPS** is chosen. |
| Common Name Identifier | Attribute holding the login name: `sAMAccountName` (Active Directory), `uid` (OpenLDAP) or `cn`. |
| Distinguished Name | Base of the user search, for example `DC=example,DC=com`. **Test Connectivity** lists the containers of the directory; click one to use it. |
| Bind Type | **Regular**: search the user with a bind account, then bind as the user (required by Active Directory). **Anonymous**: search without an account. |
| Username (bind DN) | Distinguished name of the bind account, for example `CN=svc-fw-ldap,OU=Service Accounts,DC=example,DC=com`. |
| Password | Password of the bind account. It is never shown; leave the field empty to keep the stored password. |
| Secure Connection | **Off**, **STARTTLS** or **LDAPS**. |
| Verify server certificate | The server certificate must be signed by a trusted certificate authority and name the server. Off: encrypted, but the server's identity is not checked (a warning is shown). |
| Certificate | Certificate authority trusted for this server, from **System > Certificates**, or **System trust store (all trusted CAs)** (default). |

Advanced options:

| Field | Description |
|---|---|
| Search scope | **Entire subtree** (default) or **One level** below each search container. |
| Search containers | Containers searched for users, separated by `;`. Empty: the distinguished name. |
| Extended query | Additional LDAP filter for users, for example `&(objectClass=person)`. The Active Directory preset excludes disabled accounts. |
| Group membership attribute | Attribute listing the user's groups, normally `memberOf`. |

### Logged-on user detection

Active Directory servers have a second section, **Logged-on user detection**.
When **Detect logged-on users** is on, the firewall reads the logon events of
the domain controllers and maps users to the addresses of their computers.
Its settings and the preparation of the domain controllers are described in
[User identity](user-identity.md#logged-on-user-detection).

## RADIUS Servers

![User & Authentication > RADIUS Servers](../../assets/screenshots/users-authentication/radius-list.png)

| Column | Content |
|---|---|
| Name | Server name |
| Server | Host name or address, and port |
| Authentication method | PAP or MS-CHAPv2 |
| Accounting | Whether accounting requests are sent |
| NAS IP | Source address of the requests, when set |
| Administrator login, Ref. | As for LDAP servers |

### Create a RADIUS server

1. Go to **User & Authentication > RADIUS Servers** and click **Create
   New**.
2. Enter the name, the server and the shared secret.
3. Add the firewall as a client on the RADIUS server, with the same secret
   and the address the firewall sends from (see **NAS IP**).
4. Test the server and click **OK**.

![RADIUS server Example-RADIUS](../../assets/screenshots/users-authentication/radius-edit.png)

| Field | Description |
|---|---|
| Name | Up to 64 letters, digits, spaces and `_ + - .`. |
| Authentication method | **Default** (PAP) or **Specify**. |
| Protocol | With **Specify**: **PAP** or **MS-CHAPv2**, for servers that accept only MS-CHAPv2. |
| NAS IP | Optional source address of the requests, for RADIUS servers that identify their clients by address. |
| IP/Name | Host name or address of the RADIUS server (section **Primary Server**). |
| Secret | Shared secret. Never shown again; leave empty to keep the stored secret. |
| Port | Authentication port. Default 1812. |

Advanced options:

| Field | Description |
|---|---|
| Timeout (seconds) | How long to wait for an answer, 1 to 60. Default 5. |
| Accounting | Send accounting requests to the server, for example for captive portal sessions. |
| Accounting port | Default 1813. |

## Test a server

The buttons below the settings use the values in the editor, so a server can
be checked before it is saved. Secrets that are not entered again are taken
from the saved server.

| Button | What it does |
|---|---|
| **Test Connectivity** | LDAP: connects, binds with the bind account and lists the containers below the distinguished name. RADIUS: sends a request for a user that does not exist; any answer proves that the server is reachable and the secret matches. |
| **Test User Credentials** | Signs in with the user name and password entered next to the button and shows the result and the groups the server returned: the `memberOf` values (LDAP) or the Class values (RADIUS). |

A successful credential test with RADIUS also records the Class values, so
that **Seen values...** in the user group editor can offer them.

## Example: Active Directory with group-based access

The demo configuration has the server *Example-AD*:

| Setting | Value |
|---|---|
| Server type | Windows Active Directory |
| Server IP/Name | dc1.example.com |
| Secure Connection | LDAPS, port 636, certificate verified against the system trust store |
| Distinguished Name | DC=example,DC=com |
| Bind | Regular, `CN=svc-fw-ldap,OU=Service Accounts,DC=example,DC=com` |

and the user group *Directory Staff* with the remote group
`CN=FW-Staff,OU=Groups,DC=example,DC=com` of *Example-AD*. A member of
*FW-Staff* in the directory can sign in with the directory password on the
captive portal or a VPN that admits *Directory Staff*, without a user
on the firewall. Users who are not in *FW-Staff* are refused, even though the
directory accepts their password.

For RADIUS, the server *Example-RADIUS* (192.0.2.30) returns the Class value
`Staff` for the same people; the second remote group row of *Directory Staff*
admits them.

## Verification

1. **Test Connectivity** and **Test User Credentials** succeed, and the
   credential test lists the expected groups.
2. Sign in as a directory user on a service that admits the group, then open
   **Dashboard > Firewall User Monitor**: the method shows *LDAP* or
   *RADIUS* with the server name, and the user's groups include the group
   with the remote entry.
3. **Log & Report > Events**, type *User*: refused sign-ins name every
   server that was asked and its answer, for example a wrong password or a
   server that did not answer in time.

| Symptom | Cause |
|---|---|
| Test Connectivity: bind failed | Wrong bind DN or password, or Active Directory requires TLS: use LDAPS or STARTTLS. |
| Certificate verification failed | The CA is not imported in **System > Certificates**, or **Server IP/Name** is not the name in the certificate. |
| User accepted, but not in the group | The group name does not match the `memberOf` value or the Class value; compare with the groups shown by **Test User Credentials**. Nested groups are not expanded. |
| RADIUS: no answer | The firewall is not a client on the RADIUS server, the secret differs, or the request comes from another address than expected (set **NAS IP**). |

## Limitations

- One RADIUS server address per server entry; for a second RADIUS server,
  add another server and another remote group row.
- RADIUS groups are matched on the Class attribute only.
- LDAP group membership is read from the user's membership attribute:
  nested groups are not expanded, and POSIX groups (`memberUid`) are not
  matched.
- Users of LDAP servers cannot sign in to IPsec with EAP-MSCHAPv2.

## Related guides

- [Users and groups](users-groups.md)
- [User identity](user-identity.md)
- [Captive Portal](../captive-portal.md)
