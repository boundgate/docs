# Security Profiles

**Menu:** Security Profiles

Security profiles inspect traffic allowed by a
[firewall policy](../firewall-policy.md). They are attached to ACCEPT
policies; the policy's inspection mode selects how traffic is inspected:

- **Flow-based:** packets are inspected in-line by the intrusion prevention
  engine. HTTPS is classified by server name; blocked HTTPS connections are
  reset without a block page.
- **Proxy-based:** traffic is handled by a proxy, which enables block pages and
  [SSL/SSH inspection](#profiles).

## Profiles

| Profile | Purpose |
|---|---|
| AntiVirus | Scans transferred files for malware |
| Web Filter | Allows or blocks web sites by category or URL |
| DNS Filter | Filters DNS queries by category or domain |
| Application Control | Identifies applications and allows or blocks them |
| File Filter | Allows or blocks file types |
| SSL/SSH Inspection | Decrypts TLS for inspection in proxy-based mode |
| [Geo Blocking](geo-blocking.md) | Allows or blocks traffic by country |
| Intrusion Prevention | Detects and blocks attacks using signatures |

**Security Profiles > Diagnostics** helps to verify the effect of profiles.

## Engines and data

Boundgate uses established open-source engines: Suricata (intrusion
prevention, flow-based inspection, application control), Squid (proxy, SSL
inspection), ClamAV with c-icap (proxy-based antivirus) and Unbound (DNS
filter). Signatures and categories come from public sources, for example ET
Open rules, ClamAV signatures and the UT1 web category lists. Some optional
feeds require registration or restrict commercial use; check the terms of a
feed before enabling it.

## Planned

Scanning of POP3 and IMAP, warning and authentication pages and safe search in
flow-based web filtering, and additional application control actions are
planned.
