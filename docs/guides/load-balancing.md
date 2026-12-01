# Load Balancing

**Menu:** Policy & Objects > Virtual Servers, Policy & Objects > Health
Check and Dashboard > Load Balance Monitor

Server load balancing publishes a service under one address, the virtual
server, and spreads the client connections over several real servers behind
the firewall. Health checks take a real server out of service while it does
not answer, so clients are only sent to servers that work. Typical uses are a
web site served by two or more web servers, a mail service with a standby
server, and TLS offloading, where the firewall holds the certificate and the
servers receive plain connections.

The firewall accepts each client connection on the virtual server address,
selects a real server and opens a second connection to it. The real servers
therefore see the firewall as the client, unless the client address is passed
on (see [Preserve client IP](#create-a-virtual-server)).

## Concepts

### Virtual servers and real servers

A virtual server is an address (or several) and a port on which the firewall
accepts connections, with a type, a load balancing method and a list of real
servers. A virtual server address can be:

- an address of the firewall, for example the address of a WAN interface;
- a free address of a connected network, for example a further public
  address of the WAN subnet, or a LAN address for internal clients. The
  firewall adds such an address to the interface of the virtual server and
  answers ARP and neighbour discovery for it; it is removed again when no
  enabled virtual server uses it.

Each address and port can be used by one enabled virtual server only, and
not by another service of the firewall (for example the web interface).
Virtual servers share the name space of addresses and virtual IPs: a virtual
server can not have the name of an address object, a virtual IP or an
interface.

### Types

| Type | Use |
|---|---|
| HTTP | Web servers. Supports HTTP cookie persistence, HTTP Host balancing, connection reuse and the client address in a request header. |
| HTTPS | Web servers with TLS offloading: the firewall presents the certificate to the clients. Optionally redirects HTTP on port 80 to HTTPS. |
| IMAPS, POP3S, SMTPS | Mail servers with TLS offloading. |
| SSL | Any TLS service with TLS offloading. |
| TCP | Any TCP service; the connection is passed through without looking into it. |

UDP and IP are listed as not supported: virtual servers carry TCP-based
services only.

### Load balancing methods

| Method | How a real server is selected |
|---|---|
| Static | By the client address: a client keeps its server as long as the server set does not change. |
| Round Robin | In turn, each real server equally. |
| Weighted | In turn, in proportion to the weight of each real server. |
| Least Session | The real server with the fewest open sessions. |
| First Alive | Always the first real server in the list that is up; the next one only takes over when it fails (failover). |
| HTTP Host | By the Host header of the request: the real server whose **HTTP host** matches; other requests in turn. HTTP and HTTPS types only. |

A real server in **Standby** mode receives connections only when no active
real server is up, whatever the method.

### Persistence

Persistence keeps the connections of one client on the same real server, for
applications that keep a session state on the server.

| Persistence | Works with | How |
|---|---|---|
| None | All types | Each connection is balanced on its own. |
| HTTP Cookie | HTTP, HTTPS | The firewall sets a cookie that names the real server; the browser sends it back with every request. |
| SSL Session ID | Types with TLS offloading | Connections that resume a TLS session go to the same server. |
| Source IP | All types | Connections from the same client address go to the same server for the persistence timeout. |

### Health checks

A health check object tests the real servers at an interval. A real server
that fails the check the configured number of times in a row is marked down
and receives no new connections. When it passes again, it waits for its
**hold down** time before it receives connections again, so that a server
that is still starting is not used too early.

| Check | Test |
|---|---|
| PING | The real server answers ICMP echo requests. Run by the firewall itself. |
| TCP | A TCP connection to the port succeeds. |
| HTTP / HTTPS | A request for the URL returns the expected status, or a response that contains the matched content. |
| DNS | A query for the request domain is answered, optionally with the matched IP address. Run by the firewall itself. |

A virtual server uses one health check for all its real servers; each real
server can turn the check off. A virtual server without a health check
considers its real servers always up.

### Firewall policies for virtual servers

Clients reach a virtual server only when a [firewall
policy](firewall-policy.md) admits them. How the policy names the virtual
server depends on the NAT mode (**System > Settings**):

- **Policy-based NAT** (default): the **Destination** of the policy is the
  virtual server itself. The **Incoming interface** is where the clients
  are, the **Outgoing interface** the side of the real servers, the
  **Service** covers the virtual server port (or *ALL*).
- **Central SNAT**: the virtual server applies on its own, like a virtual IP,
  and can not be selected as a destination. The policy names the real
  servers instead: **Incoming interface** the interface of the virtual
  server, **Destination** an address object covering the real server
  addresses, **Outgoing interface** the side of the real servers, **Service**
  the virtual server port or the real server port.

[Local-In policies](local-in-policy.md) do not apply to virtual server
traffic; the firewall policy decides. The virtual server page shows a note
with the rule for the current NAT mode.

## Create a health check

1. Go to **Policy & Objects > Health Check** and click **Create New**.
2. Enter a **Name**, select the **Type** and set the interval, timeout and
   retry count.
3. Fill in the settings of the type (URL and expected status for HTTP,
   request domain for DNS).
4. Click **Save**.

![Health check Web-HTTP](../assets/screenshots/load-balancing/health-check-edit.png)

| Field | Description |
|---|---|
| Name | Up to 35 letters, digits, `_` or `-`, unique. |
| Comments | Optional description. |
| Type | **PING**, **TCP**, **HTTP**, **HTTPS** or **DNS**. |
| Interval (s) | Seconds between two checks of a real server (1 to 3600, default 10). |
| Timeout (s) | Seconds to wait for an answer (1 to 255, default 2). It has to be shorter than the interval. |
| Retry | Failed checks in a row before a real server is down (1 to 255, default 3). |
| Port | TCP, HTTP, HTTPS and DNS: the port to test. 0 (default) uses the port of the real server; for DNS, 0 means 53. |
| URL | HTTP / HTTPS: the path to request, starting with `/` (default `/`). |
| Matched content | HTTP / HTTPS: text the response has to contain. Empty: any answer with a 2xx or 3xx status passes. |
| Expected status | Advanced option, HTTP / HTTPS: a status code or range, for example `200` or `200-399`, used when no content is matched. |
| Host header | Advanced option, HTTP / HTTPS: the host name sent in the request, for servers that serve several sites. |
| Protocol | DNS: **UDP** (default) or **TCP**. |
| Request domain | DNS: the name to query (required for DNS). |
| Matched IP | DNS: the answer has to contain this address. Empty: any successful answer passes. |

The list shows each health check with its type, interval, timeout, retry
count and port, and the virtual servers that use it (**Ref.**). A health check in use can not be deleted.

![Health checks of the demo configuration](../assets/screenshots/load-balancing/health-checks.png)

## Create a virtual server

1. Go to **Policy & Objects > Virtual Servers** and click **Create New**.
2. Enter a **Name**.
3. Under **Network**, select the **Virtual server type** and the **Interface**, and enter
   the **Virtual server IP** addresses and the **Virtual server port**.
4. Select the **Load balancing method** and, if needed, the
   **Persistence**.
5. Under **Health Check**, select a health check.
6. For a type with TLS offloading, select the **Certificate** under **SSL
   Offloading**.
7. Under **Real Servers**, click **Add real server** for each server and
   fill in its row.
8. Click **Save**. The virtual server is applied immediately.
9. Create the firewall policy that admits the clients (see
   [Firewall policies for virtual servers](#firewall-policies-for-virtual-servers)).

![Virtual server Web-Cluster](../assets/screenshots/load-balancing/virtual-server-edit.png)

### General settings

| Field | Description |
|---|---|
| Name | Up to 40 letters, digits, `_` or `-`. It is also the name a firewall policy uses for the virtual server. |
| Comments | Optional description. |
| Status | **Enabled** (default) or **Disabled**. A disabled virtual server does not accept connections and frees its address. |

### Network

| Field | Description |
|---|---|
| Virtual server type | **HTTP** (default), **HTTPS**, **IMAPS**, **POP3S**, **SMTPS**, **SSL** or **TCP**. |
| Interface | Interface the virtual server addresses belong to. *any* finds the interface from the address. A new address is added to this interface. |
| Virtual server IP | One or more IPv4 and / or IPv6 addresses the clients connect to, one per row. Link-local and loopback addresses can not be used. |
| Virtual server port | TCP port the clients connect to (default 80). |
| Load balancing method | **Static** (default), **Round Robin**, **Weighted**, **Least Session**, **First Alive** or **HTTP Host**; see [Load balancing methods](#load-balancing-methods). |
| Persistence | **None** (default), **HTTP Cookie**, **SSL Session ID** or **Source IP**. |
| Cookie name | Advanced option, HTTP Cookie persistence: name of the cookie. Empty: `LBSERVER`. |
| Persistence timeout (minutes) | Advanced option, SSL Session ID and Source IP persistence: how long a client stays bound to its server after its last connection (1 to 1440, default 30). |
| HTTP multiplexing | HTTP / HTTPS: reuses connections to the real servers for the requests of several clients. Off by default. |
| Preserve client IP | HTTP / HTTPS: adds the client address in a request header, so that the real servers can log it. Off by default. |
| Header name | Advanced option, with Preserve client IP: the header for the client address. Empty: `X-Forwarded-For`. |
| Preserve client IP (PROXY protocol) | TCP-based types: sends the client address in a PROXY protocol header, **Version 1** or **Version 2**. The real servers have to expect the header; a server without PROXY protocol support rejects the connections. Default **Disable**. |
| HTTP to HTTPS redirect | HTTPS: also listens on port 80 of the same addresses and redirects the clients to HTTPS. |
| Log health checks and sessions | Advanced option, on by default: changes of the real server state are recorded in **Log & Report > Events**. |

### Health Check

| Field | Description |
|---|---|
| Health check | The health check for the real servers. **None**: the real servers are always considered up. A health check of type HTTP or HTTPS can not be used for the mail types. |

### SSL Offloading

Shown for HTTPS, IMAPS, POP3S, SMTPS and SSL.

| Field | Description |
|---|---|
| SSL offloading | **Client <-> firewall** (default): TLS ends on the firewall, the real servers receive plain connections. **Full**: the connection to the real servers uses TLS as well. |
| Certificate | Server certificate presented to the clients, from **System > Certificates** (required). |
| Minimum TLS version | Advanced option: **TLS 1.0**, **TLS 1.1**, **TLS 1.2** (default) or **TLS 1.3**. |

### Real Servers

Each row is one real server. At least one real server that is not disabled
is required.

| Column | Description |
|---|---|
| IPv4/IPv6 address | Address of the real server. |
| Port | Port of the service on the real server. Empty: the virtual server port. |
| Weight | 1 to 255 (default 1). Used by the **Weighted** and **HTTP Host** methods. |
| Max conn. | Maximum number of simultaneous connections to this server; further connections wait until one ends. 0 (default): unlimited. |
| Mode | **Active** receives connections. **Standby** only receives connections while no active server is up. **Disabled** receives none. |
| Health check | **Inherit** and **Enable** use the health check of the virtual server; **Disable** considers this server always up. |
| Hold down (s) | Seconds a recovered server keeps passing its checks before it receives connections again (0 to 65535, default 300). |
| HTTP host | **HTTP Host** method: the host name whose requests this server receives. |

The list of virtual servers shows the type, the addresses and port, the
interface, the method, the health check, the number of active, standby and
disabled real servers. In policy-based NAT mode, **Ref.** counts the
firewall policies that name the virtual server as destination.

![Virtual servers of the demo configuration](../assets/screenshots/load-balancing/virtual-servers.png)

## Load Balance Monitor

**Dashboard > Load Balance Monitor** shows the live state of every real
server, grouped by virtual server, and refreshes every 10 seconds.

![Load Balance Monitor with both real servers up](../assets/screenshots/load-balancing/monitor.png)

| Column | Description |
|---|---|
| Real Server | Address and port of the real server, under its virtual server. |
| Status | **Up**, **Down**, **Up, failing** (failed checks, not yet down), **Down, recovering** (passing checks, hold down time running), **Maintenance**, **Draining**, **Up (no check)**. |
| Mode | The configured mode: Active, Standby or Disabled. |
| Health Check | Result of the last check, for example the HTTP status. |
| Response Time | Duration of the last check. |
| Sessions | Open sessions to the real server. |
| Total Sessions | Sessions since the load balancer started. |
| Bytes | Data sent and received. |
| Last Change | Time since the last change of the status. |
| Down Count | Advanced column: how often the server went down. |

To take a real server out of service for maintenance, select it and click:

- **Drain**: the server receives no new connections; open sessions continue.
  Use it before restarting the server.
- **Maintenance**: the server receives no connections.
- **Mark as Up**: the server returns to normal operation.

These states last until the next change of the load balancing configuration;
to keep a server out of service permanently, set its **Mode** to
**Disabled** in the virtual server.

## Examples

### Web site on two servers in the DMZ

The demo configuration publishes the web site on the public address
203.0.113.6 and spreads the visitors over the two DMZ servers 192.0.2.130 and
192.0.2.131.

1. Create the health check *Web-HTTP*: **Type** HTTP, **URL** `/`, **Expected
   status** `200-399`, interval 10 s, timeout 2 s, retry 3.
2. Create the virtual server *Web-Cluster*:

   | Field | Value |
   |---|---|
   | Type | HTTP |
   | Interface | port2 (WAN) |
   | Virtual server IP | 203.0.113.6 |
   | Virtual server port | 80 |
   | Load balancing method | Round Robin |
   | Persistence | HTTP Cookie |
   | Preserve client IP | On |
   | Health Check | Web-HTTP |
   | Real servers | 192.0.2.130 and 192.0.2.131, port empty, Active, hold down 30 s |

3. Admit the visitors with a firewall policy. The demo runs in Central SNAT
   mode, so the existing policy *Web server access* (incoming interface
   *SD-WAN*, outgoing interface *port4 (DMZ)*, destination *Web Server*,
   services HTTP and HTTPS) admits them: its destination covers a real
   server. In policy-based NAT mode, the policy would name *Web-Cluster* as
   its destination instead.

Visitors connecting to `http://203.0.113.6/` are spread over both servers in
turn; the cookie keeps each browser on its server. The web servers find the
visitor's address in the `X-Forwarded-For` header.

### Failover to a standby server

A service should run on a main server and move to a second server only when
the main server fails.

1. Create a health check of type TCP (port 0: the service port).
2. Create a virtual server of type TCP with the method **First Alive**, and
   list the main server first and the second server below it. Alternatively,
   set the second server's **Mode** to **Standby** with any method.

All connections go to the main server while it passes its checks. When it
fails, new connections go to the second server; once the main server passes
its checks again for its hold down time, new connections return to it.

### HTTPS with TLS offloading

The firewall should hold the web site certificate and redirect plain HTTP.

1. Import or create the certificate under **System > Certificates**.
2. Create a virtual server of type **HTTPS** on port 443 with **SSL
   offloading** *Client <-> firewall*, the **Certificate** and **HTTP to
   HTTPS redirect** on. The real servers listen on port 80, so enter `80` as
   their **Port**.
3. Allow HTTPS and HTTP in the firewall policy for the virtual server.

## Verification

- **Load Balance Monitor:** each real server should show **Up** with a
  passing health check. A server that shows **Down** fails its health check:
  test the URL or port from the firewall with **Network > Diagnostics**.
- **Sessions:** open the site through the virtual server address; the
  **Sessions** and **Total Sessions** counters of the real servers grow, in
  turn for Round Robin.
- **Logs:** **Log & Report > Events** lists the changes of the real server
  state, including a warning when a virtual server has no real server left.
  **Log & Report > Local Traffic** shows the client connections to the
  virtual server, with the firewall policy that admitted them.
- **References:** in policy-based NAT mode, **Ref.** in the virtual server
  list shows the firewall policies that use a virtual server.

If clients can not connect although the real servers are up, check that a
firewall policy admits them (incoming interface, source and service) and, in
Central SNAT mode, that the policy destination covers the real server
addresses.

## Limitations

- Virtual servers carry TCP-based services only; UDP and IP virtual servers
  are not available.
- The real servers see the firewall as the source of the connections. The
  client address is passed only in an HTTP header or, for the TCP-based
  types, with the PROXY protocol.
- With **Full** SSL offloading the certificates of the real servers are not
  verified.
- A virtual server can not be negated in a firewall policy and can not be
  used in a policy with NAT46 or NAT64.
- Drain and maintenance states set in the monitor end with the next change
  of the load balancing configuration.

## Related guides

- [Firewall Policy](firewall-policy.md): admitting clients to a virtual
  server.
- [Objects](objects.md): virtual IPs for publishing a single server without
  load balancing.
- [Central SNAT](central-snat.md): the NAT modes.
- [Local-In Policy](local-in-policy.md): traffic to the firewall itself.
