# Network Diagnostics

**Menu:** Network > Diagnostics (Packet Capture, Debug Flow, Ping & Traceroute,
Route Lookup, Sessions)

The diagnostics page collects the tools for finding out what happens to
traffic: which packets arrive on an interface, which policy, route and NAT
rule a connection meets, whether a destination answers through each WAN link,
and which sessions the firewall currently tracks. Every tool runs on the
firewall itself and is operated from the web interface; no shell access is
needed.

The tools only read the configuration and the running system. Nothing on the
page changes a policy or a route. The only actions with an effect on traffic
are **End sessions** on the **Sessions** tab and the load of a running packet
capture.

## Concepts

### Choosing a tool

| Question | Tool |
|---|---|
| Do the packets of a connection arrive at the firewall at all, and on which interface? | [Packet Capture](#packet-capture) |
| Which policy, route, SD-WAN member and NAT rule would handle a connection, and why? | [Debug Flow](#debug-flow), **Trace** mode |
| Which logged packets is the firewall passing or blocking right now, and by which rule? | [Debug Flow](#debug-flow), **Live** mode |
| Does a destination answer, and how does each WAN link perform for it? | [Ping & Traceroute](#ping-traceroute-and-dns-lookup) |
| What does a name resolve to, from the firewall's DNS servers or another server? | [DNS lookup](#ping-traceroute-and-dns-lookup) |
| Which way would traffic to a destination leave the firewall? | [Route Lookup](#route-lookup) |
| Is a connection established, what was it translated to, and which policy admitted it? | [Sessions](#sessions) |

A typical troubleshooting order is: **Route Lookup** or **Debug Flow** to see
what the configuration intends, **Sessions** to see whether a session was
created, **Packet Capture** to see what actually arrives and leaves.

### Interface names

The interface lists of the page show the port and its description, for
example *port1 (LAN)* or *port4 (DMZ)*, as on **Network > Interfaces**. VLANs,
IPsec tunnels (for example *Branch-Office*) and WireGuard interfaces (for
example *Remote-Users*) are listed as well. Pointing at an interface or an IP
address in a result opens a card with details and links, the same card as in
the logs.

### Remembered input

Each tool keeps the values last entered in the browser tab, so a test can be
repeated after a configuration change without typing it again. The values are
cleared when the browser tab is closed.

## Packet Capture

A packet capture records the packets on one interface and shows them decoded
in the browser while the capture runs. The capture can be downloaded as a
pcap file for analysis in a packet analyser.

![Packet Capture with a completed capture of the DMZ web server](../assets/screenshots/network-diagnostics/capture-view.png)

The list shows the stored captures:

| Column | Description |
|---|---|
| Name | The name given when the capture was started (default: the interface) |
| Interface | The interface the capture runs on |
| Filter | The packet filter built from the filter settings; *none* when every packet is captured |
| Status | **Running**, or **Completed** with the reason: packet limit reached, time limit reached, size limit reached, stopped (by an administrator), stopped: low disk space, failed |
| Packets | Number of packets captured |
| Size | Size of the capture file |
| Started | Start time |

The tool bar above the list has **New packet capture**, **View** (open the
selected capture in the viewer), **Stop** and **Download pcap**. Double-clicking
a capture also opens it; captures are deleted with the delete action of the
list.

### Start a packet capture

1. Go to **Network > Diagnostics**, tab **Packet Capture**.
2. Click **New packet capture**.
3. Select the **Interface** and enter the limits.
4. To capture only part of the traffic, turn on **Filters** and enter hosts,
   ports or a protocol.
5. Click **Start capture**. The capture appears in the list and the viewer
   opens below it.

![New packet capture with a host filter](../assets/screenshots/network-diagnostics/capture-new.png)

| Field | Description |
|---|---|
| Interface | The interface to capture on. One capture can run per interface at a time. |
| Name | Optional name shown in the list and used for the downloaded file. Defaults to the interface name. |
| Maximum captured packets | The capture stops after this number of packets (1 to 50,000, default 1,000). |
| Maximum duration (seconds) | The capture stops after this time (1 to 600 seconds, default 60). |
| Filters | Shows the filter settings below. Off: every packet on the interface is captured. |
| Host | One IP address or network per row, up to 8 (for example *192.0.2.130* or *192.0.2.0/25*). A packet is captured when its source or destination is one of them. |
| Port | One port or port range per row, up to 8 (for example *443* or *8000-8080*). A packet is captured when its source or destination port is one of them. |
| Protocol | Any, TCP, UDP, ICMP, ICMPv6, ESP, GRE, OSPF, VRRP / CARP or SCTP. |
| IP version | Any, IPv4 or IPv6. |
| VLAN ID | Capture only packets of this VLAN tag (1 to 4094), on the parent interface of VLANs. |
| Include non-IP packets | With filters set, also capture packets that are not IP, such as ARP. |
| Bytes per packet | How much of each packet is stored (64 to 65,535 bytes, default 1,600). The default covers full Ethernet frames; lower it to keep long captures small. |
| Exclude my own GUI session | On by default: the connection of the browser to the web interface is left out, so the capture does not record its own display traffic. |

When the selected interface is the one the browser reaches the firewall
through, the form shows a note; keep **Exclude my own GUI session** on in that
case.

### Read a capture

The viewer lists the packets with **Time**, **Source**, **Destination**,
**Protocol**, **Length**, **Info** (the decoded summary, for example TCP flags
and sequence numbers, ICMP type or DNS query) and the packet number **#**.
Clicking a packet shows the MAC addresses, the VLAN tag and the complete
decoded line.

While the capture runs the viewer adds new packets every second. The viewer
shows the latest 1,000 packets; **Download pcap** returns all of them. A
completed capture loads 500 packets at a time; **Show more** loads the next.

### Capture limits

- Up to 3 captures run at the same time, one per interface.
- Up to 5 captures are kept. Delete a capture before starting a sixth.
- A capture file holds up to 32 MB; the capture stops when it is full.
- A capture is not started, and a running capture is stopped, when the free
  space on the firewall's file system is low.
- Captures are deleted 24 hours after they completed and when the firewall
  restarts. Download a capture to keep it.

## Debug Flow

Debug Flow shows the decision chain for a packet: how the firewall receives
it, which destination NAT, route, policy, SD-WAN rule, inspection, shaping and
source NAT apply, and whether a session already exists. It has two modes,
selected with the buttons at the top of the tab.

### Trace a packet

**Trace** evaluates a packet you describe against the configuration and the
running system (routing table, gateway and SD-WAN member state, sessions). No
packet is sent.

1. Go to **Network > Diagnostics**, tab **Debug Flow**, mode **Trace**.
2. Enter the packet.
3. Click **Start debug flow**.

| Field | Description |
|---|---|
| Incoming interface | The interface the packet arrives on. **Automatic (route to the source)** takes the interface the firewall would use to reach the source address, which is correct for most internal clients. Select the interface for traffic from the internet or from a VPN. |
| Protocol | TCP, UDP, ICMP or **Other**. |
| Protocol name or number | With **Other**: the protocol, for example *gre* or *47*. |
| Source | The source IPv4 or IPv6 address. |
| Source port | Optional, TCP and UDP only. |
| Destination | An IP address or a host name. A host name is resolved by the firewall; the result shows the address used. Source and destination must be of the same IP version. |
| Destination port | TCP and UDP. |
| ICMP type | ICMP only: echoreq (ping), echorep, unreach, timex, paramprob, redir, toobig, and the IPv6 neighbour and router discovery types. Use ICMP with IPv4 and IPv6 addresses alike; the right ICMP version is chosen from the addresses. |

![Debug Flow trace of a LAN client connecting to a web server on the internet](../assets/screenshots/network-diagnostics/debug-flow.png)

The result starts with the verdict, for example *Allowed by policy LAN to
Internet* or *Denied by forward policy check (implicit deny)*, followed by
numbered steps:

| Step | What it shows |
|---|---|
| Received | The packet, the incoming interface and, for an automatic interface, that it was taken from the route back to the source. A host name destination is shown with its address. |
| Destination NAT | The virtual IP or port forward that translates the destination, with the original and translated address, or that none matched. |
| Policy routes | Each [policy route](routing.md) in order with the reason it did not match, and the one that did. |
| Routing table | The routing entry used, its gateway or *directly connected*, and for a route to an [SD-WAN](sd-wan.md) zone the zone and its members. For an IPsec route, whether the tunnel is up. |
| Firewall policy | The policy that admits or denies the session, the interface pair and service. The checked policies above it are listed with the reason each did not match (interface differs, source, destination or service does not match, disabled, outside its schedule). |
| SD-WAN | For a policy to an SD-WAN zone: the SD-WAN rule that matched or the implicit rule, the strategy, the member chosen for this session and why the other members are not used (dead, SLA not met, higher cost, lower measured quality). |
| Inspection | Flow-based or proxy-based inspection and the [security profiles](security-profiles/index.md) of the policy. |
| Traffic shaping | The [shaping policy](traffic-shaping.md) and shapers for each direction. |
| Source NAT | The translation of the source: by the policy (outgoing interface address or IP pool) in policy-based NAT mode, or the [Central SNAT](central-snat.md) rule that matched. |
| Session | Existing sessions of the same connection, or that a new session would be created. |

A packet addressed to the firewall itself takes the Local-In path instead:
the result names the [Local-In policy](local-in-policy.md), the administrative
access of the interface or the system rule that allows or denies it.

Each step can be expanded (**N checked**) to show every entry that was
compared. The icon next to a step title opens the related configuration page.
**Copy as text** copies the whole result, for example to attach it to a
support request.

A firewall policy that was saved but not yet applied is marked: the trace
evaluates the saved configuration and notes that the running rule set still
waits for the change.

### Follow live packets

**Live (pf log)** shows the packets the firewall logs while the tool runs,
with the rule that decided each of them. Only logged traffic appears: policies
with logging turned on, the implicit deny, Local-In policies with logging and
the protections. Traffic of a policy without logging is not shown; use the
trace for it.

| Field | Description |
|---|---|
| Host | Up to 4 IP addresses or networks, one per row. Empty: all hosts. |
| Port | Up to 4 ports or ranges, one per row. Empty: all ports. |
| Protocol | Any, TCP, UDP, ICMP or ICMPv6. |
| Number of packets | The tool stops after this number of packets (1 to 1,000, default 100). |
| Maximum duration (seconds) | The tool stops after this time (5 to 300 seconds, default 120). |

Click **Start debug flow** to begin and **Stop** to end early. The table shows
**Time**, **Action** (pass or block, with the direction), **Interface**,
**Source**, **Destination**, **Info** (the logged packet) and **Decided by**,
a link to the policy or rule. Clicking a row shows the rule number and rule
text. The magnifier at the end of a row fills the trace form with that packet
and runs the trace.

![Debug Flow in live mode with logged packets and the deciding rules](../assets/screenshots/network-diagnostics/debug-flow-live.png)

## Ping, Traceroute and DNS lookup

The **Ping & Traceroute** tab runs ping, traceroute and DNS queries from the
firewall. The **Source** setting makes these tools useful for SD-WAN: a test
can be sent through one SD-WAN member, or through every member side by side.

1. Go to **Network > Diagnostics**, tab **Ping & Traceroute**.
2. Select the **Tool** and enter the **Target**.
3. Select the **Source** and the tool's settings.
4. Click **Run**. Ping and traceroute show their output while they run;
   **Stop** ends them.

| Field | Description |
|---|---|
| Tool | **Ping**, **Traceroute** or **DNS lookup**. |
| Target | An IP address or a host name. For a DNS lookup, an IP address makes a reverse (PTR) lookup. |
| IP version | Ping and traceroute: **Automatic**, **IPv4** or **IPv6**. With a host name, selects the address to use; with an address, the version must match it. |
| Source | **Automatic (routing table)**: the firewall chooses the interface and address from the routing table. An interface: the packets are sent from that interface's address. **SD-WAN member port2 (WAN)**: the packets leave through that member and its gateway, whatever the routing table says. **Each SD-WAN member (side by side)**: the test runs through every SD-WAN member at the same time, with one output per member. |
| Count | Ping: number of echo requests (1 to 50, default 5). |
| Packet size | Ping: payload size in bytes (0 to 8,972, default 56). |
| Maximum hops | Traceroute: highest TTL (1 to 64, default 30). |
| Use ICMP probes | Traceroute: send ICMP echo requests instead of UDP packets; use it when a path drops UDP probes. |
| Record type | DNS lookup: A, AAAA, CNAME, MX, NS, PTR, SOA, SRV, TXT, CAA, HTTPS, DS, DNSKEY or ANY. |
| DNS server | DNS lookup: the IP address of the server to ask. Empty: the DNS servers the firewall itself uses (see [DNS](dns.md)). A DNS lookup from a selected source needs a server. |

Each output pane shows the tool, target and source as title and the command
that ran. Ping ends with the packet loss and the minimum, average and maximum
round-trip times; traceroute lists one line per hop.

![Ping through each SD-WAN member side by side](../assets/screenshots/network-diagnostics/ping-sdwan.png)

The DNS lookup shows the answer records as a table (**Name**, **TTL**,
**Type**, **Data**), the query time and server, the response code when it is
not a normal answer, and the full response below.

![DNS lookup of a host name with the firewall's own DNS servers](../assets/screenshots/network-diagnostics/dns-lookup.png)

Up to six ping or traceroute runs are active at a time. A ping ends after
60 seconds and a traceroute after 150 seconds at the latest; a DNS query waits
up to 12 seconds for an answer.

## Route Lookup

Route Lookup answers which way a session would leave the firewall. The
lookup checks the policy routes first, then the routing table. When the route
leads to an SD-WAN zone and a source address or incoming interface is given,
it also evaluates the firewall policy, the SD-WAN rule and the member a new
session would use.

1. Go to **Network > Diagnostics**, tab **Route Lookup**.
2. Enter the destination and, for policy routes and SD-WAN, the source,
   protocol and port.
3. Click **Look up**.

The fields are those of the Debug Flow trace; only the **Destination** is
required. Without a source, the lookup shows the routing table result only.

![Route lookup of a LAN client to an internet destination through the SD-WAN zone](../assets/screenshots/network-diagnostics/route-lookup.png)

The verdict names the route, for example *via port2 (WAN), gateway
203.0.113.1*, *Policy route 1: via port3 (WAN2)* or, towards the SD-WAN zone,
the member, its gateway and the SD-WAN rule that selected it. The steps list the policy
routes that were checked and the reason each did not match, the routing table
entry with its flags and, towards an SD-WAN zone, the firewall policy, the
SD-WAN rule, the selected member and the members not used, each with the
reason. The SD-WAN step links to the Debug Flow trace of the same packet, which
adds destination NAT, inspection, shaping and source NAT.

For a route through an IPsec tunnel the lookup shows whether the tunnel is
up. Traffic to a tunnel that is down is dropped until it comes up.

## Sessions

The **Sessions** tab lists the connections the firewall currently tracks. A
connection through the firewall is shown as one session with its incoming and
outgoing interface, even though the firewall keeps an entry on each side.

Above the list, the page shows the number of matching sessions and the use of
the session table (current entries of the maximum, with a meter).

| Column | Description |
|---|---|
| Source | Source address; the source port is an optional column |
| Destination | Destination address and port |
| Protocol | TCP, UDP, ICMP and others |
| Incoming | Interface the session arrived on |
| Outgoing | Interface the session leaves through; *firewall (proxy)* for web traffic redirected to the proxy |
| NAT source | The translated source address and port, when source NAT applies |
| Policy | The firewall policy, Local-In policy or system rule that admitted the session, as a link |
| Bytes | Bytes in both directions |
| Duration | Age of the session |
| State, Packets, Expires | Optional columns: the TCP state, the packet count and the time until an idle session is removed |

Optional columns are added with the column chooser of the list.

### Filter sessions

| Filter | Description |
|---|---|
| Source | An address, the beginning of an address or a network (for example *192.0.2.0/25*). Also matches the translated source. |
| Destination | As for the source; also matches the original destination of a session to a virtual IP. |
| Port | A source or destination port. |
| Protocol | Any, TCP, UDP, ICMP, ICMPv6, ESP or GRE. |
| Interface | Sessions whose incoming or outgoing interface is this one. |

Click **Apply** to filter and **Clear** to reset. The search box and filter
builder of the list refine the result further, and the list can be exported as
CSV or JSON. Pointing at an address in the list offers **Filter by source** and
**Filter by destination**. Other pages link to this tab with a filter already
set, for example **Detected Devices** for one device.

At most 5,000 matching sessions are listed; a note asks to narrow the filter
when more match.

### End sessions

Ending a session removes it from the session table; the next packet of the
connection has to start a new session and is checked against the policies
again. Use it after changing a policy, so that existing connections follow the
new policy at once.

1. Filter the list and select the sessions with their check boxes.
2. Click **End sessions** and confirm.

Up to 200 sessions are ended at a time. The sessions of your own connection
to the web interface are marked with a lock and are not ended. Applications
whose sessions were ended reconnect if they need to.

## Examples

The examples use the demo configuration of these guides: LAN 192.0.2.0/25 on
port1, the DMZ with the web server 192.0.2.130 on port4, and the SD-WAN zone
*SD-WAN* with the members port2 (WAN, ISP-A) and port3 (WAN2, ISP-B).

### Why can a LAN client not reach a website?

1. On **Debug Flow**, trace TCP from *192.0.2.20* to *203.0.113.80* port
   *443* with the incoming interface on automatic.
2. The verdict *Allowed by policy LAN to Internet* and the SD-WAN step show
   that the configuration admits the session and which member it uses. A
   denial names the policy or the implicit deny; expand the policy step to see
   why each policy above did not match.
3. If the configuration allows the session, filter **Sessions** by source
   *192.0.2.20* and destination *203.0.113.80*. A session with bytes in both
   directions shows that the server answers.
4. If no session appears, capture on *port1 (LAN)* with the host
   *192.0.2.20*: when no packets arrive, the problem lies between the client
   and the firewall.

### Compare the two internet links

1. On **Ping & Traceroute**, select **Ping**, target *203.0.113.80* and
   source **Each SD-WAN member (side by side)**.
2. Click **Run**. The two panes show the round-trip times and loss through
   ISP-A and ISP-B at the same time; in the demo, ISP-B shows a much higher
   round-trip time. The title of each pane names the member and its routing
   table.
3. Run **Traceroute** the same way to see where along each path the delay
   starts.

The SD-WAN health checks measure the same values continuously; see
[Performance SLAs](sd-wan.md).

### Check a published server

1. On **Packet Capture**, start a capture on *port4 (DMZ)* with the host
   *192.0.2.130*.
2. Connect to the virtual IP of the web server from outside. The viewer shows
   the translated packets arriving at the server and its answers.
3. On **Debug Flow**, trace TCP from an internet address to the virtual IP
   with the incoming interface *port2 (WAN)*: the destination NAT step shows
   the translation to *192.0.2.130*, the policy step the policy that admits
   it.

## Verification

- A trace and the session list agree: the **Policy** column of a session
  names the policy the trace reported.
- After a policy change, end the affected sessions and check that the new
  sessions show the new policy.
- The [Routing Monitor](routing.md) shows the routing table the Route Lookup
  uses; the Performance SLAs of **Network > SD-WAN** show the member health
  the SD-WAN step uses.

## Limitations

- The trace evaluates the configuration; it does not send a packet. Internet
  service destinations, NAT46 / NAT64 and the ToS match of policy routes are
  not evaluated, and the trace says so in the step concerned.
- For SD-WAN load balancing by sessions (round robin), the member of one
  particular session is not predictable; the trace names the candidates.
- **Live** mode shows logged traffic only.
- A packet capture runs on one interface; to follow a connection through the
  firewall, run a capture on the incoming and one on the outgoing interface.

## Related guides

- [Firewall Policy](firewall-policy.md): the **Policy Test** tool of the
  policy list
- [Routing](routing.md) and [SD-WAN](sd-wan.md)
- [Local-In Policy](local-in-policy.md)
- [Central SNAT](central-snat.md) and [Objects](objects.md)
- [Monitoring & Logs](../monitoring-logs.md)
