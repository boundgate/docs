# Internet Service Database

**Menu:** Policy & Objects > Internet Service Database

The Internet Service Database (ISDB) turns well-known cloud and internet
services into ready-made policy objects. An internet service such as
*Microsoft-Office365.Exchange*, *GitHub-Git* or *Zoom-Meeting* combines the
addresses the service uses with the protocols and ports it needs. Used as the
destination of a firewall policy, it allows exactly that traffic: the
service's addresses on the service's ports, without address objects or
service objects to maintain.

The address data is published by the vendors themselves. Boundgate does not
ship it: each firewall downloads the lists directly from the vendors and
keeps them up to date on its own.

## Concepts

### Internet services

Each internet service has a name in the form *Vendor-Product*, optionally
with a part after a dot (*Microsoft-Office365.Teams*), and one or more
**entries**. An entry combines:

- a **protocol** (TCP, UDP, TCP/UDP or ICMP),
- the **destination ports** for that protocol,
- the **addresses** (IPv4 and IPv6 networks) the entry applies to.

A service whose vendor publishes different ports for different address sets,
such as Microsoft 365, has several entries. A policy with the service as
destination allows each address set only on its own ports.

### Direction

| Direction | Use |
|---|---|
| Destination | Used as destination of policies. Its ports are the only ports allowed; the Service field of the policy is not used. |
| Source | Identifies the peer of incoming connections, for example the webhook senders of a payment provider or the crawlers of a search engine. Used as source of policies; the Service field of the policy decides protocols and ports. |
| Both | Usable in either position. |

### Where the data comes from

The **Source** column of the list (also called origin) tells you how an
internet service is defined:

| Origin | Meaning |
|---|---|
| Vendor | Addresses (and for some services the ports) are published by the vendor and downloaded by this firewall. |
| Curated | Addresses or ports come from the catalogue: documented vendor facts, AS numbers or the documented default ports of the service. |
| Mixed | A combination of vendor-published and curated data, for example vendor addresses with documented default ports. |
| Custom | Defined on this firewall. |

The data sources are of four kinds:

- **Vendor lists:** address ranges published by the vendors, such as the
  Microsoft 365 endpoints web service, Azure service tags, AWS, Google,
  Oracle Cloud, Cloudflare, Fastly, GitHub, Atlassian, Zoom, Stripe and the
  Tor exit list. Each is checked at its own cadence, from hourly to weekly,
  and only downloaded again when it has changed.
- **AS numbers:** for services without a published list, the networks
  announced by the vendor's autonomous systems, taken from a public BGP
  routing table.
- **Host names:** for services that are only documented by host name, such
  as some consumer devices and messaging services, the firewall resolves the
  names with its own resolver every few minutes and keeps each address for
  some hours after it was last seen.
- **Curated prefixes:** a few address ranges taken from public vendor
  documentation.

The **Sources** tab lists every source with its terms of use. No vendor data
is part of the software.

### Updates and policies

The tables that hold the addresses keep their names when a vendor changes
its addresses. Policies that use an internet service therefore pick up new
addresses without being applied again. If an update changes the entries of a
service that a policy uses (for example a new port), the firewall reloads its
rules automatically.

When a download fails, the last good data stays in use and the source shows
*Download failed, last good data in use*.

### Services without data

An internet service whose data has not been downloaded yet, whose source is
disabled or whose source lists no addresses has no addresses. A policy that
uses it matches nothing. The list marks such services with a warning icon,
and the policy editor shows a badge (*no data*, *partial*, *disabled* or
*empty*) next to the service.

## The internet service list

The page has four tabs: **Internet Service**, **Internet Service Group**,
**Custom Internet Service** and **Sources**.

![Internet Service tab grouped by vendor](../../assets/screenshots/internet-service-database/service-list.png)

| Column | Description |
|---|---|
| Name | Name of the internet service. A warning icon marks services without data or with partial data. |
| Direction | Destination, Source or Both. |
| Protocols / Ports | Protocols and ports of the entries. Source services show *Policy service*: the policy's Service field applies. |
| Total IP Ranges | Number of IPv4 and IPv6 ranges currently loaded. |
| Source | Origin of the data: Vendor, Curated, Mixed or Custom. |
| Last Update | Time of the last change of the data, or *Catalogue* for curated data. |
| Ref. | Number of policies and groups that use the service. Click it to list them. |

**By Vendor** groups the list by vendor; **By Name** shows one flat list.
**Export** saves the list. Click a service to open its details: every entry
with IP version, protocol, ports, number of addresses and origin, and the
data sources with their terms and the time of the last check and change.

## Look up an address

**IP Address Lookup** above the lists answers the question "which internet
service is this address?", for example for an unknown destination in the
traffic log.

1. Click **IP Address Lookup**.
2. Enter an IPv4 or IPv6 address and click **Lookup**.

The result lists every internet service whose address set contains the
address, with the matching prefix and entry, and the AS number that
announces the address together with its owner, when known.

![IP Address Lookup of an address of the custom service Partner-SFTP](../../assets/screenshots/internet-service-database/ip-lookup.png)

## Create a custom internet service

Custom internet services describe services that are not in the catalogue,
such as the servers of a partner or a regional SaaS provider.

1. Open the **Custom Internet Service** tab and click **Create New**.
2. Enter a **Name**, for example *Partner-SFTP*.
3. Choose the **Direction**.
4. Under **Entries**, click **Add entry** and fill in protocol, ports and
   addresses. Add an entry for each combination of ports and addresses.
5. Optionally enter **Comments** and click **Save**.

![Custom internet service Partner-SFTP](../../assets/screenshots/internet-service-database/custom-edit.png)

| Field | Description |
|---|---|
| Name | Unique name in the form *Vendor-Product*, up to 63 letters, digits, dots, dashes and underscores. It may not be used by a predefined service or a group. |
| Direction | **Destination**: used as destination of policies, its ports are the only ports allowed. **Source**: identifies the peer of incoming connections; the Service of the policy applies. **Both**: usable in either position. |
| Entries | Up to 64 entries. Each has a protocol (TCP, UDP, TCP/UDP or ICMP), the destination ports (single ports or ranges such as `8000-8080`; required for TCP and UDP) and up to 1,024 addresses or networks. A source service may leave protocol and ports to the policy. |
| Comments | Free text shown in the list. |

An internet service never allows any port: TCP and UDP entries always need
their ports.

## Create an internet service group

A group combines internet services of one direction, for example all video
conferencing services, so one policy can cover them.

1. Open the **Internet Service Group** tab and click **Create New**.
2. Enter a **Name** and choose the **Direction**.
3. Select the **Members**: predefined and custom internet services.
4. Optionally enter **Comments** and click **Save**.

| Field | Description |
|---|---|
| Name | Unique name. It may not be used by an internet service as well. |
| Direction | Members must have this direction or *Both*. Destination groups are used as destination of policies, source groups as source. |
| Members | Predefined and custom internet services of the group. |
| Comments | Free text shown in the list. |

## Manage the data sources

The **Sources** tab shows the state of every download source.

![Sources tab with the download state of each source](../../assets/screenshots/internet-service-database/sources.png)

The line above the list summarises the data: how many tables are loaded,
the number of prefixes, when the database was last built, and the switch
**Automatic updates**. With it on, the sources are checked every hour, each
at its own cadence.

| Column | Description |
|---|---|
| Name | Name of the source. Hover over it for the download addresses. |
| Vendor | Vendor publishing the data. |
| Status | *Up to date*, *Partly available*, *Not downloaded yet*, *Source disabled*, *Empty* or *Download failed, last good data in use* (hover for the error). |
| Checked | Cadence of the checks, for example *every 24 h*. |
| Last change | Time the data last changed. |
| Last check | Time of the last check (hidden by default, see the column selector). |
| Prefixes | Number of address ranges from this source. |
| Used by | Internet services built from this source. |
| Terms | Link to the vendor's terms of use, or *Catalogue* for curated data. |

- **Update Now** downloads all sources at once. Sources with a rate limit
  keep their minimum interval.
- **Disable** a source to stop downloading it, for example when its terms do
  not fit your use. Services built from it then have no data, and policies
  using them match nothing. **Enable** it again to resume.

The database also appears under **System > Firmware & Updates** with the
other databases of the firewall; see [Security updates](security-updates.md).

## Use internet services in a firewall policy

1. Open a policy under **Policy & Objects > Firewall Policy**.
2. Click the **Destination** field (or **Source**) and open the
   **Internet Service** tab of the picker.
3. Select one or more internet services or groups.
4. For a destination service, the **Service** field shows *Defined by
   internet service*: protocols and ports come from the service.
5. Save the policy.

Rules for using internet services in a policy:

- An internet service as destination replaces the destination addresses and
  the services of the policy. It can not be combined with destination
  addresses, and the Service field must be empty.
- An internet service as source replaces the source addresses; the Service
  field still applies. It can not be combined with source addresses.
- A service can only be used in the position its direction allows.
- The policy uses only the addresses of its own **IP version**. For an
  IPv4-only policy, the IPv6 ranges of the service are ignored.
- Internet services are available in firewall policies and traffic shaping
  policies. Local-In policies and Central SNAT rules use address objects
  only.

## Examples

### Partner file exchange

The demo configuration contains the custom service *Partner-SFTP*:

| Entry | Protocol | Ports | Addresses |
|---|---|---|---|
| 1 | TCP | 22 | 203.0.113.96/28 |
| 2 | TCP | 443 | 203.0.113.96/28 |

A policy from the *Internal* zone to the *SD-WAN* zone with *Partner-SFTP* as
destination allows SFTP and HTTPS to the partner's servers and nothing else
to these addresses. When the partner adds a server, you change the service
once and every policy that uses it follows.

### Video conferencing

The demo group *Collaboration* (direction Destination) contains
*Microsoft-Office365.Teams*, *Zoom-Meeting* and *Webex-Media*. One policy
with this group as destination allows the media traffic of all three
services on their published ports. Traffic shaping policies can use the
same group, for example to give these calls priority.

### Webhooks from a payment provider

To accept webhooks from a payment provider on a published server, use the
provider's source service (for example *Stripe-Webhooks*) as **Source** of
the policy that allows HTTPS to the server's virtual IP. Only the provider's
published sender addresses reach the server.

## Verification

- **Internet Service list:** the services you use show a number under
  **Total IP Ranges** and no warning icon.
- **Sources tab:** the sources of your services show *Up to date*.
- **Policy editor:** the selected services show no *no data*, *partial*,
  *disabled* or *empty* badge.
- **IP Address Lookup:** look up an address from the traffic log to see
  which service it belongs to.
- **Security Profiles > Diagnostics:** a lookup of an address shows the
  internet services that contain it and the policies that match by them. See
  [Diagnostics](diagnostics.md).
- **Log & Report > Forward Traffic:** the session details name the internet
  service of the destination.

## Limitations

- The firewall needs internet access to download the vendor data; until the
  first download, vendor-based services have no addresses.
- Address-based matching can not tell apart services that share addresses,
  for example different customers of one content delivery network. Use
  [Application Control](application-control.md) or the
  [Web Filter](web-filter.md) to identify such traffic by name.
- Services documented only by host names or wildcard domains are represented
  by the addresses the firewall resolves; addresses a client resolves
  differently may not be covered.
- Internet services can not be used in Local-In policies or Central SNAT
  rules.
- The terms of use of each vendor apply to its data; review them on the
  **Sources** tab.

## Related topics

- [Firewall Policy](../firewall-policy.md)
- [Threat Feeds](threat-feeds.md)
- [Application Control](application-control.md)
- [Security updates](security-updates.md)
- [Diagnostics](diagnostics.md)
