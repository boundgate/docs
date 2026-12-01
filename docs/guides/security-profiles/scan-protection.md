# Scan Protection

**Menu:** Policy & Objects > Local-In Policy > Settings (section Scan protection)

Scan protection detects sources that probe many different ports of the
firewall, or of the networks behind it, and blocks them for a while. Port
scans are usually the first step of an attack: a scanner tries port after
port to find services it can reach. Once a source has tried enough closed
ports within the detection window, it is blocked on the selected interfaces
for the block duration, for all traffic, to the firewall and through it.

Scan protection is off by default. It complements the other measures for
traffic from the internet: [Threat Feeds](threat-feeds.md) block sources that
are already known to be hostile, [Geo Blocking](geo-blocking.md) restricts by
country, and scan protection reacts to what a source actually does.

## Concepts

### What counts as a scan

The firewall counts, per source address and protocol, the **different
destination ports** of its **blocked** connection attempts on the watched
interfaces:

- **TCP port scan:** blocked connection requests (SYN packets) to many
  different TCP ports.
- **UDP scan:** blocked UDP datagrams to many different UDP ports.
  Traceroute probes (ports 33434-33534) and late answers from DNS, NTP, QUIC
  and STUN servers are not counted.

Only blocked attempts count: connections to ports that a policy allows are
never part of a scan. Any blocking rule counts, whether it is the implicit
deny, a Local-In DENY policy, a firewall DENY policy or Geo Blocking.

The threshold is a number of ports within a time window, not a rate per
second. Scanners that try one port every few seconds are therefore detected
as well as fast ones. The defaults, 10 ports within 300 seconds, catch slow
and fast scanners while leaving normal traffic alone.

### What happens to a detected source

- The source is added to a block list. Its existing connections through the
  firewall are ended.
- While it is listed, every packet from it arriving on the watched
  interfaces is dropped: to the firewall itself (management, VPN listeners,
  all other services) and through it (published servers, routed networks).
- The block is evaluated before Geo Blocking and before the Local-In and
  firewall policies. It works also while the Local-In policies are switched
  off.
- After the block duration the source is released automatically. You can
  release it earlier by hand.
- The block survives a filter reload and a restart of the firewall.

### Never blocked

The following sources are never blocked, even if they reach the threshold:

- private and special-use ranges (the RFC 1918 private networks, shared
  address space, loopback, link-local and multicast addresses, and their IPv6
  equivalents);
- the networks and addresses of the firewall's own interfaces;
- the addresses on the **Never lock out** list under **System > Settings**
  (login lockout);
- the **Exceptions** of scan protection.

An exempt source that reaches the threshold is only written to the system
log.

### Logging requirement

Detection reads the firewall's log of blocked connections. Keep logging of
the default deny on, and with **Implicit deny** set to *Strict*, keep **Log
implicit deny** on. Without logged blocks no scan can be detected.

## Configure scan protection

1. Go to **Policy & Objects > Local-In Policy** and open the **Settings** tab.
2. In the section **Scan protection**, switch on **Block port scanners**.
3. Select the **Interfaces** to watch, usually the internet-facing
   interfaces.
4. Check the thresholds, the detection window and the block duration.
5. Add **Exceptions** for partners or monitoring services that scan you on
   purpose.
6. Click **Save**. The change is applied with the Local-In rollback timer:
   confirm it within the time shown, otherwise it is rolled back.

![Scan protection settings with the list of blocked sources](../../assets/screenshots/scan-protection/settings.png)

### Settings

| Field | Description |
|---|---|
| Block port scanners | Switches scan protection on. Off by default. |
| Interfaces | Interfaces watched and protected, usually the internet-facing (WAN) interfaces. A source is blocked on all selected interfaces. |
| TCP port scan: ports | Number of different TCP ports with blocked connection attempts within the detection window that blocks a source. `0` turns TCP detection off. Default 10. |
| UDP scan: ports | Number of different UDP ports with blocked datagrams within the detection window that blocks a source. `0` turns UDP detection off. Default 10. |
| Detection window (seconds) | Period over which the ports are counted, 1 to 86400 seconds. Default 300. |
| Block duration (minutes) | How long a detected source stays blocked, 1 to 43200 minutes (30 days). Default 60. |
| Log blocked traffic of blocked sources | Also logs every packet dropped because its source is blocked (Log & Report > Local Traffic). The block itself is always recorded as a security event. Off by default. |
| Exceptions | Address objects, groups and addresses that are never blocked, in addition to the Never lock out list. One per row. |

### Choosing the thresholds

- Lower thresholds or a longer window detect slower scans but raise the
  chance of blocking a peer that only retries a few closed ports.
- Clients behind a carrier-grade NAT share one public address. A long block
  duration blocks all of them; keep it moderate if your services have many
  such users.
- Set a protocol to `0` if your services receive much legitimate UDP or TCP
  traffic to closed ports, for example from misconfigured devices of
  partners.

## Blocked sources

Below the settings, **Blocked sources** lists every source that is currently
blocked:

| Column | Description |
|---|---|
| Source | The blocked address. |
| Detected | Protocol and number of ports that triggered the block, the interface and some of the ports tried. |
| Blocked since | Time of the block. |
| Remaining | Time until the source is released. |

A note above the list tells you whether your own current address is exempt
and why, or recommends adding it to the Never lock out list or the
exceptions.

### Release a source

1. Select the sources in the list and click **Unblock**, or click
   **Unblock all** and confirm.
2. The sources are released at once; no apply is needed. The system log
   records who released them.

A released source is counted from zero again. If it continues to scan, it is
blocked again.

When scan protection is switched off while sources are listed, a note says
that they are not blocked any more. A warning appears if the detection is not
running; applying the Local-In settings starts it.

## Example

In the demo configuration, scan protection watches both internet interfaces
(*WAN* and *WAN2*) with the default thresholds and a block duration of 30
minutes. Now and then a host of the demo internet tries 18 well-known ports
of one of the firewall's public addresses. After the tenth closed port it is
blocked and appears under **Blocked sources**; the security log records the
block.

![The security event of a blocked port scan](../../assets/screenshots/scan-protection/portscan-event.png)

## Verification

- **Blocked sources:** a source that scanned appears with the ports it
  tried and the remaining block time.
- **Log & Report > Security:** every block is a security event of the engine
  *Port scan*, action *Blocked*, with the class `tcp_port_scan` or `udp_scan`
  and a description such as *Port scan blocked: TCP port scan, 10 ports
  within 300 s on wan, blocked for 30 min*. The policy column shows
  *Local-In: Scan protection*.
- **Log & Report > Local Traffic:** with **Log blocked traffic of blocked
  sources** on, the dropped packets of blocked sources appear as denied
  sessions of *Local-In: Scan protection*.
- **Dashboard > Security:** port scans appear in the event timeline and in
  *Events by Engine and Action*.
- **System log:** blocks, releases and exempt sources that reached the
  threshold are recorded.

## Limitations

- Scan protection detects port scans only. Floods, ping sweeps and session
  limits are not part of it.
- Only blocked attempts are counted. A scan of ports that are open, or that
  a policy allows, is not detected.
- Detection needs the logged blocks of the watched interfaces.
- Sources on the Never lock out list, private addresses and the firewall's
  own networks are never blocked, even if they scan.
- Blocks stay listed while scan protection is switched off, but are not
  enforced; they expire normally.
- The **Policy Test** of the firewall policy list does not take the block
  list into account: a blocked source is shown with the policy that would
  handle it otherwise.

## Related topics

- [Local-In Policy](../local-in-policy.md)
- [Threat Feeds](threat-feeds.md)
- [Geo Blocking](geo-blocking.md)
- [Firewall Policy](../firewall-policy.md)
- [Diagnostics](diagnostics.md)
