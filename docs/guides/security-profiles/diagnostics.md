# Security Profiles Diagnostics

**Menu:** Security Profiles > Diagnostics

The diagnostics page answers the question "what would the firewall do if
this client opened that site?". Enter a domain, URL or IP address and the
client it is for, and the page shows, engine by engine, the verdict and the
reasons that lead to it: which firewall policy matches, which profiles that
policy uses, how the site is rated and which list entry or rule decides.

The lookup is read only. Nothing is sent to the destination, no
configuration is changed, and no log entry is written. It works from the
configuration and the data the engines use (category database, rating
overrides, block lists, application catalogue, signatures that list
addresses or names, malware hash list, threat feeds and the Internet
Service Database).

## When to use it

- A user reports that a site is blocked, or that a site that should be
  blocked opens.
- Before attaching a new profile, to see what it would do to known sites.
- After a security event, to understand why it was raised: the security
  log and **Dashboard > Security** link domains and addresses to this page
  with the client and policy already filled in.

## Run a lookup

1. Go to **Security Profiles > Diagnostics**.
2. Enter the **Domain, URL or IP address**.
3. Enter the **Source**: the address or device name of the client.
4. Leave **Firewall policy** on *Detect from the source* to let the firewall
   find the policy the client's connection would match, or select a policy
   to check it directly.
5. Click **Look up**. A lookup can take a few seconds, because the name is
   resolved and every engine is asked.

![Lookup of a web site from a LAN client](../../assets/screenshots/diagnostics/lookup-web.png)

| Field | Description |
|---|---|
| Domain, URL or IP address | What to look up (required): a domain such as `www.example.com`, a URL such as `https://www.example.com/path` (only `http` and `https`; text with a path and no scheme is read as `https`), or an IPv4 or IPv6 address. A domain is resolved with the firewall's own resolver and every address is checked. |
| Source | IP address or device name of the client. A device name is resolved to its address. Without a source the policy cannot be detected; select one under **Firewall policy** or use **All profiles**. |
| Incoming interface | *Automatic (route to the source)* takes the interface through which the firewall reaches the source. Select an interface when the client is behind a router or VPN that the routing table does not show. |
| Firewall policy | *Detect from the source* traces the connection through the policy list like the Policy Test. Selecting a policy checks that policy's profiles regardless of the match; disabled policies are marked. |
| Profiles | **Of the policy**: the verdicts of the profiles attached to that policy. **All profiles**: the verdict of every profile of each type, for example to compare Web Filter profiles before choosing one. |
| Destination port | Port of the connection. Default: the port from the URL, else 443. A port other than 80 or 443 is not web traffic, so the Web Filter does not apply to it. |
| File hash (SHA-256) | Optional: checks a file hash against the malware hash list used by AntiVirus (factory test signatures, the malware hash feed and hashes learned from detections). |

The values of the last lookup are kept for the browser session, and the
page address is updated with them, so a lookup can be bookmarked or sent to
a colleague.

## Read the result

The result starts with how the name resolved and the connection that was
traced (source, destination address and port), followed by a summary line
with the final result, for example *Final result: blocked by Web Filter
(profile Office, category Gambling)*. Below it, one card per function:

| Card | What it shows |
|---|---|
| Firewall policy | The policy that matches the traced connection, its inspection mode and the policies above it that did not match. |
| DNS Filter | Whether the name would be answered, blocked or monitored by the DNS Filter profiles that apply to the source, and which list or category decides. |
| Web Filter | The category of the site (from the category database or a Web Category Override), the URL filter entries checked, and the action of the profile. In flow-based mode it also states that only the server name is checked for HTTPS. |
| Application Control | The application of the catalogue that matches the name or address, if any, and the action of the profile. |
| IPS | Signatures that act on the address or name alone (reputation and botnet lists). Content signatures need the traffic itself and are not evaluated. |
| SSL/SSH Inspection | Whether the connection would be decrypted, inspected by certificate only or exempted, and why. |
| AntiVirus / File Filter | Which protocols the profiles scan for this policy, and the hash check when a SHA-256 value was entered. |
| Internet Service Database | Internet services whose addresses contain the destination. |
| Threat feeds and reputation | Threat feeds that list the destination, with its country and network owner when known, and the firewall policies that use those feeds. A listing alone blocks nothing: only a policy that uses the feed does. |
| SD-WAN / routing | The route the connection would take, including the SD-WAN rule that selects the member. |

Each card has a verdict: **Allow**, **Monitor**, **Block**, **Warning**,
**Authenticate**, **Block (override)**, **Not applicable** or
**Information**. **Why** expands the reason chain: every step with a mark
for passed, informational, warning, denied or skipped, and links to the
profile, rule or list entry that decides. The profile name on a card opens
that profile.

On the Web Filter card, **Override rating** creates a
[Web Category Override](web-filter.md#web-category-overrides) for the site with
the address already filled in; **Edit rating override** opens an existing
one. **Copy as text** copies the whole result, for example for a support
ticket.

![Lookup of a domain on the DNS Filter's own block list](../../assets/screenshots/diagnostics/lookup-dns.png)

## Examples

### Why is a gambling site blocked for an office client?

In the demo configuration, look up `casino.example.net` with source
`192.0.2.20`:

- **Firewall policy:** *LAN to Internet*, flow-based.
- **Web Filter:** *Block: category Gambling (rated by local override)*. The
  chain shows that the site is rated by a Web Category Override, no URL filter
  entry matches, and the profile *Office* blocks the category Gambling. It
  also notes that, in flow-based mode, only the TLS server name is checked
  for HTTPS.
- The final result names the Web Filter as the deciding engine.

To allow the site for everyone, change the rating override; to allow it
for one group of clients, give them a policy with a different Web Filter
profile.

### Is a domain on the DNS block list?

Look up `malware.example.com` with source `192.0.2.21`. The summary reads
*Final result: blocked by DNS Filter (profile Office, list custom)*. The
DNS Filter card shows which policies make the profile *Office* apply to the
client, that the name is an own block entry of the profile, and that the
resolver answers NXDOMAIN. Because the name never resolves, the client
learns no address and no connection follows: the other cards report that
there is nothing to trace. To check what the other engines would do with
the site itself, select the policy under **Firewall policy**.

### Which profile should a new guest policy use?

Look up a site with **Profiles** set to **All profiles**. The Web Filter
card lists the verdict of every Web Filter profile for proxy-based (with
deep inspection) and flow-based inspection, side by side.

## Troubleshooting with the lookup

- **The expected policy is not found:** check the **Firewall policy** card.
  A policy higher in the list may match first; the card lists every policy
  above the match with the reason it did not match. Use the Policy
  Test of the [policy list](../firewall-policy.md#verification) for
  connections that are not web traffic.
- **The lookup says Block, but the site opens:** the client may use another
  resolver (DNS Filter), QUIC or an encrypted server name (flow-based
  checks), or a different source address than entered (for example IPv6
  instead of IPv4). Check **Log & Report > Forward Traffic** for the
  client's real connection.
- **The lookup says Allow, but the site is blocked:** the block may come
  from content seen only in real traffic, such as an IPS content signature,
  a file type or a virus. **Log & Report > Security** shows the event with
  the engine and the reason.
- **A site has the wrong category:** use **Override rating** on the Web
  Filter card.

## Limitations

- The lookup evaluates names, addresses and URLs. Verdicts that depend on
  the content of the traffic (IPS content signatures, virus scan, file
  types, application detection by protocol behaviour) appear only in the
  logs of real traffic.
- A domain is checked with the addresses the firewall's resolver returns at
  the time of the lookup.

## Related

- [Security Profiles](index.md)
- [Web Filter](web-filter.md)
- [DNS Filter](dns-filter.md)
- [Firewall Policy](../firewall-policy.md)
- [Monitoring & Logs](../../monitoring-logs.md)
