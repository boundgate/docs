# Authentication settings

**Menu:** User & Authentication > Authentication Settings

Authentication Settings hold the defaults for firewall user sign-ins that
have no lifetime of their own. They apply to firewall users only; the login
settings of administrators are under **System > Settings**.

![User & Authentication > Authentication Settings](../../assets/screenshots/users-authentication/settings.png)

## Authentication timeout

The authentication timeout decides how long a signed-in user stays
identified. It is used by every [captive portal](../captive-portal.md) whose
**Timeout** is set to **Authentication settings** (the default). A portal
with the timeout **Specify** uses its own idle and hard timeouts instead.

| Field | Description |
|---|---|
| Authentication timeout (minutes) | 1 to 4320 minutes. Default 5. |
| Timeout type | **Idle**: the session ends when the device has sent no traffic for the timeout. **Hard**: the session ends the timeout after the sign-in, whether the device is active or not. |

Choose the type by how the network is used:

- **Idle** suits offices and guest networks: users stay signed in while they
  work and are signed out soon after they leave. Five minutes is short for
  devices that sleep; 30 to 60 minutes avoid repeated sign-ins.
- **Hard** suits paid or time-limited access: every user signs in again after
  a fixed period, for example 480 minutes for a working day.

Other sources of user identity have their own lifetimes:

| Source | Lifetime |
|---|---|
| VPN connections | Until the client disconnects |
| Logged-on user detection | The idle timeout of the LDAP server's detection settings |
| Web filter sign-in and override | The intervals of the web filter profile |
| Captive portal with **Specify** | The portal's idle and hard timeout |

## Change the settings

1. Go to **User & Authentication > Authentication Settings**.
2. Change the values and click **OK**.

## Example

The demo guest network uses its own portal timeouts (idle 30 minutes, hard
480 minutes). A second portal on another interface with **Timeout** set to
**Authentication settings** would use the values of this page, for example
an idle timeout of 60 minutes:

| Field | Value |
|---|---|
| Authentication timeout (minutes) | 60 |
| Timeout type | Idle |

## Verification

1. Sign in on a captive portal that uses the authentication settings.
2. **Dashboard > Firewall User Monitor** shows the user with the source
   *Captive portal*.
3. Leave the device idle for longer than the timeout: the entry disappears,
   and the next web request of the device opens the login page again.
   **Log & Report > Events**, type *User*, logs the sign-out with the reason.

## Related guides

- [Captive Portal](../captive-portal.md)
- [User identity](user-identity.md)
- [Users and groups](users-groups.md)
