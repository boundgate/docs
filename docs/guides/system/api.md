# REST API

**Menus:** System > Administrators (Create New > REST API Admin); API Preview
in every editor

Everything the web interface does goes through the firewall's REST API, under
`https://<firewall>/api/`. Scripts, monitoring systems and configuration tools
use the same API with an **API key**. Each key belongs to an administrator and
gets exactly the access of that administrator's admin profile.

## Concepts

### REST API administrators

A **REST API Admin** is an account for scripts and other systems. Like an
administrator it has an [admin profile](administrators.md#admin-profiles-and-areas)
and trusted hosts, but it authenticates with API keys only: its password is
random and unknown, it has no shell, and web interface, SSH and console
sign-ins are refused.

Local administrators can have API keys as well; their keys get the same access
as the administrator.

### Keys and secrets

An API key is a pair of a **key** and a **secret**. The client sends them with
HTTP basic authentication: the key as user name, the secret as password. The
firewall stores only a hash of the secret, so the secret is shown once, when
the key is created. A lost secret cannot be recovered; generate a new key
instead.

### Access checks

Every request is checked against:

1. the **trusted hosts** of the account: a request from another address gets
   *403*, also for endpoints every administrator may call;
2. the **admin profile**: areas with *None* answer *403*; areas with *Read*
   answer read requests, and requests that change something get *403* with a
   message that names the area.

A key that is revoked, expired or wrong gets *401*.

## Create a REST API administrator

The example creates the account *monitoring* for a monitoring server at
192.0.2.10 that only reads status and configuration.

1. Go to **System > Administrators** and choose **Create New > REST API
   Admin**.
2. Fill in the fields and click **OK**.
3. The dialog **New API key** shows the account, the key and the secret, an
   example `curl` request and the HTTP header. Copy the secret now, then
   confirm with **I have copied the secret**.

![REST API administrator monitoring](../../assets/screenshots/system/api-admin-edit.png)

| Field | Description |
|---|---|
| Username | Letters, digits and `. - _`, at most 32 characters. |
| Comments | Free text. |
| Administrator profile | The privileges of the keys. New accounts start with *read_only*. With *super_admin* the keys have full access, including administrators and configuration restore; the editor warns about it. Prefer a profile with only the areas the client needs. |
| Allow logins only from trusted hosts | On by default. Without trusted hosts a key works from every address that reaches the web interface port, and the editor warns about it. |
| Trusted Hosts | Addresses, networks and address objects the API client uses, one per row. Example: 192.0.2.10. |
| API keys | The keys of the account with the start of the key, the creation time and the last use (time and address). **Generate new key** adds a key; **Regenerate** creates a new key and revokes the old one; **Revoke** ends a key at once. |
| Status | Enabled or Disabled. |
| Expiry | The keys stop working after this day. Empty: never expires. |

Generating, using and revoking keys is recorded in **Log & Report > Events**.
Deleting the account revokes all its keys.

## Use the API

### Authentication

```sh
curl -u 'KEY:SECRET' https://203.0.113.2/api/core/menu/search
```

or with the header:

```text
Authorization: Basic <base64 of KEY:SECRET>
```

Add `-k` (or the CA of the firewall's certificate) while the web interface
uses a self-signed certificate; see [Certificates](certificates/index.md).

### Finding the endpoint for a task

Every editor of the web interface shows **API Preview** under **Additional
Information**. It lists the method, URL and JSON body that the form sends when
it is saved, filled with the values currently in the form, and a **Copy**
button.

![API Preview of the System Settings page](../../assets/screenshots/system/api-preview.png)

To build a request for a change:

1. Open the editor and enter the change, without saving.
2. Click **API Preview** and copy the request.
3. Send it from the script with the API key. Configuration changes of most
   pages become active after the page's apply request, as in the web
   interface (for example the **Apply** banner of the policy list).

Read requests follow the same paths: lists use `search` endpoints, single
objects `get` endpoints with the object's UUID.

### Example: read the firewall policies

```sh
curl -s -u 'KEY:SECRET' https://203.0.113.2/api/policy/policy/search_policy
```

The answer is JSON with one row per policy. With the profile *read_only* the
same key gets *403* for `add_policy` or `set_policy`.

## Verification

1. **System > Administrators**: the account is listed with the type
   *REST API Admin* and the access *API*.
2. Send a read request from the trusted host: the answer is *200*.
   **Last login** of the account and **Last used** of the key show the time
   and address.
3. Send the same request from another address: *403*.
4. **Log & Report > Events**: key generation and use are listed.

## Limitations

- Keys are key and secret pairs sent with basic authentication; the API has
  no bearer tokens.
- The API sends no cross-origin (CORS) headers: browser pages of other origins
  cannot call it.
- Client certificate authentication is not available.
- Each key has the access of the whole admin profile; there are no
  per-endpoint keys.

## Related guides

- [Administrators and admin profiles](administrators.md)
- [Settings](settings.md): HTTPS port and certificate of the web interface
- [Local-In Policy](../local-in-policy.md)
