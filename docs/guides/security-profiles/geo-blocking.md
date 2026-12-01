# Geo Blocking

**Menu:** Security Profiles > Geo Blocking

A Geo Blocking profile blocks traffic by country. You list countries and
choose whether they are blocked (**Block-list**) or are the only ones allowed
(**Allow-list**). The same profile can then be used in three places:

- on **firewall policies**, for traffic through the firewall;
- on **Local-In policies**, for selected traffic to the firewall itself;
- in the **Local-In settings**, for all traffic to the firewall on chosen
  interfaces, including VPN listeners and administrative access.

The country of an address comes from the GeoIP database of the firewall.

## Concepts

### Block-list and Allow-list

| Mode | Blocked | Passes |
|---|---|---|
| Block-list | Addresses in the listed countries | All other addresses, including addresses without a country |
| Allow-list | Every public address outside the listed countries, including addresses without a country | Addresses in the listed countries |

A Block-list suits a few countries you never exchange traffic with. An
Allow-list suits services that are only used from a known set of countries,
for example remote access for staff who work in two or three countries.

Addresses without a country in the GeoIP database are mostly unused or
reserved address space. A Block-list lets them pass, an Allow-list blocks
them.

### What is never blocked

- Private and special-use ranges: the RFC 1918 private networks, shared
  address space (RFC 6598), loopback, link-local and multicast addresses, and
  their IPv6 equivalents (unique local, link-local, multicast).
- The **Exceptions** of the profile.
- For traffic to the firewall itself, also the **Never lock out** list
  (**System > Settings**, login lockout) and, for the Local-In setting, the
  networks connected to the selected interface.

### Which address is checked

For firewall policies, the profile's **Check** setting decides whether the
source, the destination or both addresses of a connection are looked up.
Policies for traffic arriving from the internet usually check the source;
policies for outbound traffic usually check the destination. For traffic to
the firewall itself, the remote address is always checked.

### How a profile acts on a policy

A Geo Blocking profile adds an implicit DENY in front of the policy that uses
it. Connections of the policy from or to a blocked country are dropped; the
rest of the policy's traffic is handled by the policy as usual, including its
other security profiles. The profile never makes a policy match more traffic
than before.

Geo Blocking is available in both inspection modes. In a proxy-based policy,
web and DNS traffic that is handed to the proxy is checked by its source
address only.

### Traffic to the firewall

The Local-In setting is evaluated before the Local-In policies and the
firewall policies, and it works also while the Local-In policies are
switched off. It covers everything addressed to the firewall on the selected
interfaces: IPsec, OpenVPN and WireGuard listeners, the web interface, SSH,
DNS, NTP and ping. A VPN client in a blocked country is dropped before it can
authenticate. Optionally, connections the firewall opens itself towards
blocked countries are blocked as well.

Traffic inside a VPN tunnel is not traffic to the firewall: it is handled by
the firewall policies of the tunnel interface, which can use the same profile.

### Country data

Countries are looked up in the GeoIP database. Its source is set under
**System > Firmware & Updates** on the **Update Settings** tab, and it is
refreshed automatically. Without a database the country tables stay empty:
Block-lists then block nothing and Allow-lists are not applied, and the
profile list shows a note. See [Security updates](security-updates.md).

## The profile list

![Geo Blocking profile list](../../assets/screenshots/geo-blocking/profile-list.png)

| Column | Description |
|---|---|
| Name | Name of the profile, with the **GEO** badge. Disabled profiles are greyed out. |
| Mode | Block-list or Allow-list. |
| Countries/Regions | The selected countries, with flags. |
| Check | Source, Destination or Source and destination. |
| Entries | Number of address ranges in the profile's country table, compared with the firewall's table-entries limit. |
| Comments | Free text. |
| Ref. | Number of firewall policies, Local-In policies and settings that use the profile. Click it to list them. |

Select profiles to **Edit**, **Clone**, **Enable**, **Disable** or
**Delete** them. A profile in use can not
be deleted; the message names the policies that use it.

## Create a Geo Blocking profile

1. Go to **Security Profiles > Geo Blocking** and click **Create New**.
2. Enter a **Name** and, optionally, **Comments**.
3. Under **Countries/Regions**, choose the **Mode** and select the countries.
   Type to search; a continent heading selects all its countries.
4. Choose what to **Check**.
5. Add **Exceptions** for public addresses that must never be blocked.
6. Leave **Log blocked traffic** on to see the blocks in Log & Report.
7. Click **Save**. Then attach the profile to policies or to the Local-In
   settings as described below.

![Editing the Geo Blocking profile Office countries](../../assets/screenshots/geo-blocking/profile-edit.png)

### Profile settings

| Field | Description |
|---|---|
| Name | Up to 35 letters, digits, spaces, dots, dashes and underscores. Must be unique. |
| Comments | Free text shown in the list. |
| Status | **On**: the profile is active wherever it is used. **Off**: it blocks nothing. |
| Mode | **Block-list**: traffic from or to the listed countries is blocked, everything else passes. **Allow-list**: only the listed countries pass, every other public address is blocked. |
| Countries/Regions | One or more countries or regions (required). Continent headings select all their countries. |
| Check | Which address of a policy's traffic is looked up: **Source**, **Destination** or **Source and destination**. Traffic to the firewall is always checked by the remote address. |
| Exceptions | Address objects and addresses that this profile never blocks, for example the public addresses of administrators, partners or monitoring services. One per row. |
| Log blocked traffic | Records blocked connections: Log & Report (security events, forward and local traffic) and the Security dashboard show them with the profile and the country. On by default. |

The **Additional Information** panel next to the form explains how the
profile acts, lists the objects that use it under **References** and links
the related pages: Firewall Policy, Local-In Policy, the GeoIP database and
the geography address objects. **API Preview** shows the request that saving
the form sends.

## Apply a profile to a firewall policy

1. Go to **Policy & Objects > Firewall Policy** and open an ACCEPT policy.
2. Under **Security Profiles**, switch on **Geo Blocking** and select the
   profile.
3. Click **Save**.

The policy list marks policies with a Geo Blocking profile with the **GEO**
badge. DENY policies carry no security profiles.

## Block countries for traffic to the firewall

1. Go to **Policy & Objects > Local-In Policy** and open the **Settings** tab.
2. In the section **Geo Blocking**, select the profile under **Geo Blocking
   profile**.
3. Select the **Interfaces**, usually the internet-facing interfaces.
   Internal interfaces are not needed: their clients have private addresses,
   which are never blocked.
4. Optionally switch on **Also connections from this firewall**.
5. Check the note below the fields: it tells you whether your current
   address would be blocked.
6. Click **Save** and confirm the change within the rollback time.

| Field | Description |
|---|---|
| Geo Blocking profile | The profile whose countries are blocked (or, with an Allow-list, the only ones allowed) for connections to this firewall. **Off** by default. |
| Interfaces | Interfaces on which traffic to the firewall is checked. |
| Also connections from this firewall | Also blocks connections that the firewall opens itself towards blocked countries on these interfaces, for example to site-to-site VPN peers, update or DNS servers. Off by default. Connections of the web proxy, which carry the traffic of proxy-based policies, are not affected. |

The change is part of the Local-In settings and is applied with their
rollback timer. A confirmation from an address that the new setting would
block is refused, and the change is rolled back.

### On a single Local-In policy

An ACCEPT Local-In policy can carry its own Geo Blocking profile, for
example to restrict one service to a few countries while the rest of the
firewall stays open. Open the policy under **Policy & Objects > Local-In
Policy** and select the profile under **Geo Blocking**. This applies only
while the Local-In policies are switched on.

## Examples

### Remote access only from the countries of the offices

The demo configuration contains the profile *Office countries*:

| Setting | Value |
|---|---|
| Mode | Allow-list |
| Countries/Regions | United Kingdom, Ireland, Netherlands, Belgium, Germany, France |
| Check | Source |
| Exceptions | Branch LAN |
| Log blocked traffic | On |

Selected in the Local-In settings for the *WAN* and *WAN2* interfaces, it
drops IPsec, WireGuard and administrative connections from every public
address outside these countries, before any authentication takes place. The
branch office network is listed as an exception so that the site-to-site
tunnel keeps working whatever the GeoIP data says about it.

### Keep internal clients away from a few countries

Create a Block-list profile with the countries and **Check** set to
**Destination**, and attach it to the outbound policy, for example *LAN to
Internet*. Connections to addresses in those countries are dropped; all
other internet traffic is inspected as before.

### Protect a published server

On the policy that publishes a server, a Block-list profile with **Check**
set to **Source** drops visitors from the listed countries.

## Verification

- **Profile list:** **Entries** must be greater than zero. Zero entries mean
  the GeoIP database is not loaded yet.
- **Ref. column:** shows where the profile is used.
- **Local-In settings:** the note below the Geo Blocking fields states
  whether your current address is blocked and why it is not.
- **Log & Report > Security:** every blocked connection is a security event
  of the engine *Geo Blocking*, naming the profile, whether the source or the
  destination was checked, the country and the policy. Blocks of traffic to
  the firewall name the Local-In policy or *Local-In: Geo Blocking*.
- **Log & Report > Forward Traffic** and **Local Traffic:** the blocked
  connections appear as denied sessions with their country.
- **Dashboard > Security:** the tile *Geo Blocking blocked* counts the
  blocks, and the *Geo Blocking* widget lists them per country and per
  profile.

## Limitations

- Connections that are already open are not ended when a profile starts
  blocking; only new connections are checked.
- Country data is only as accurate as the GeoIP database. Addresses of
  mobile networks, cloud providers and VPN services can be registered in a
  different country from where they are used.
- In proxy-based policies, web and DNS traffic handed to the proxy is checked
  by its source address only.
- Geo Blocking of traffic to the firewall is recorded in Log & Report only
  while the collection of local traffic is switched on.
- The **Policy Test** of the firewall policy list does not evaluate Geo
  Blocking.

## Related topics

- [Security Profiles](index.md)
- [Firewall Policy](../firewall-policy.md)
- [Local-In Policy](../local-in-policy.md)
- [Threat Feeds](threat-feeds.md)
- [Scan protection](scan-protection.md)
- [Security updates](security-updates.md)
- [Diagnostics](diagnostics.md)
