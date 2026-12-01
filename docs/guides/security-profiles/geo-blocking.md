# Geo Blocking

**Menu:** Security Profiles > Geo Blocking

A Geo Blocking profile allows or blocks traffic by country.

## Settings

- **Mode:** block-list (block the selected countries) or allow-list (allow only
  the selected countries).
- **Direction:** source, destination or both.
- **Exceptions** and **logging**.

## Where profiles apply

- **Traffic through the firewall:** attach the profile to
  [firewall policies](../firewall-policy.md).
- **Traffic to the firewall** (VPN, web interface, SSH): select the profile in
  **Policy & Objects > Local-In Policy > Settings** for chosen interfaces, or
  on individual [Local-In policies](../local-in-policy.md).

Private address ranges, the networks of the selected interface and the
addresses on the **Never lock out** list are never blocked. Changes to
Local-In Geo Blocking are applied with a rollback timer, and a change that
would block the administrator's own address is refused.

Country data comes from the GeoIP database configured on the firewall.
Blocked connections appear in [Log & Report](../../monitoring-logs.md).

## Limits

Existing connections are not ended when a profile changes. For web traffic handled
by the web proxy, only the source address is checked.
