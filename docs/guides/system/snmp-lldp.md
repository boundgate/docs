# SNMP and LLDP

**Menus:** System > SNMP; System > Settings (LLDP); Network > Interfaces
(administrative access SNMP, LLDP per interface)

**SNMP** lets network management systems read the firewall's status (system
information, interfaces and traffic, routing, resources) and receive
notifications (traps) when something changes. Access is read only: no setting
of the firewall can be changed through SNMP.

**LLDP** (Link Layer Discovery Protocol) announces the firewall to directly
connected devices such as switches and phones, and learns their announcements,
so that each side knows which port it is connected to.

## SNMP concepts

### Versions

| Version | Authentication | Configured as |
|---|---|---|
| SNMP v1 and v2c | A community name, sent in clear text, and the allowed manager addresses. | Communities (**SNMP v1/v2c**) |
| SNMP v3 | A user name with authentication and optional encryption. | Users (**SNMP v3**) |

Each community and each SNMPv3 user sets what managers may read
(**Readable information**) and where traps are sent.

### Which addresses are answered

The agent answers on its query port (UDP) on the interfaces that have **SNMP**
in their administrative access (**Network > Interfaces**, IPv4 and IPv6
separately), and only to the hosts listed in a community. SNMPv3 users are
accepted from every host those interfaces admit. Local-In policies can
restrict the access further with the service ADMIN-SNMP, which follows the
query port.

## Configure the SNMP agent

Go to **System > SNMP**.

![System > SNMP](../../assets/screenshots/system/snmp.png)


### System Information and SNMP Agent

| Field | Description |
|---|---|
| SNMP Agent | Turns the agent on or off. The panel on the right shows whether it is running. |
| Description | Description of the firewall (system description). |
| Location | Where the firewall is installed. |
| Contact Info | Who is responsible for it. |
| Query Port (UDP) | Port for v1, v2c and v3 queries (default 161), one port for all communities and users. The administrative access SNMP of the interfaces and the service ADMIN-SNMP follow it. |

### SNMP Events

Traps are sent to the trap hosts of every enabled community and SNMPv3 user.
The agent checks the values every minute (log space every five minutes).
Start and shutdown notifications are always sent.

| Field | Description |
|---|---|
| CPU usage too high | Trap when the CPU usage exceeds **CPU usage threshold (%)** (default 80). |
| Available memory is low | Trap when the memory usage exceeds **Memory usage threshold (%)** (default 80). |
| Available log space is low | Trap when the log disk usage exceeds **Log disk usage threshold (%)** (default 90). |
| Interface link up / down | Trap when an interface's link changes. |
| Authentication failure (wrong community) | Trap when a request with a wrong community arrives. |

Click **Save** to apply the agent settings.

## Create a community (v1/v2c)

The example lets the monitoring server 192.0.2.10 query the firewall with
SNMP v2c and receive its traps.

1. Under **SNMP v1/v2c**, click **Create New**.
2. Fill in the fields and click **Save**.

![SNMP community monitoring](../../assets/screenshots/system/snmp-community.png)


| Field | Description |
|---|---|
| Community Name | The community. Example: *monitoring*. Use an unguessable name: v1 and v2c send it in clear text. The switch next to it enables or disables the community. |
| Hosts | IPv4 hosts or networks of the managers, one per row, each with **Queries and traps**, **Queries only** or **Traps only**. Example: 192.0.2.10. 0.0.0.0/0 allows every address. |
| IPv6 Hosts | IPv6 hosts or networks, one per row, with the same choice. |
| Queries: v1 Enabled / v2c Enabled | Versions accepted for queries. The port is the query port of the agent settings. |
| Access | Read only, always. |
| Readable information | **Everything**, or **Selected** areas (see below). |
| Traps: v1 Enabled / v2c Enabled | Versions used for traps to the hosts. |
| Remote Port | Port the traps are sent to (default 162). |

## Create an SNMPv3 user

1. Under **SNMP v3**, click **Create New**.
2. Fill in the fields and click **Save**.

| Field | Description |
|---|---|
| User Name | Name of the user. Example: *nms*. The switch next to it enables or disables the user. |
| Security Level | **No Authentication**, **Authentication**, or **Authentication and Private** (authentication and encryption, default). |
| Authentication Algorithm | MD5, SHA1, SHA224, SHA256 (default), SHA384 or SHA512. |
| Authentication Password | 8 to 64 characters without spaces, quotes or backslashes. Stored; leave empty to keep it. |
| Encryption Algorithm | DES, AES (default), AES192 or AES256. |
| Encryption Password | 8 to 64 characters. Stored; leave empty to keep it. |
| Notification hosts | Managers that receive the SNMPv3 traps: **IP Address** and **IPv6 Address**, one per row. |
| Queries | Accept queries with this user. |
| Readable information | **Everything**, or **Selected** areas. |
| Traps | Send traps to the notification hosts, to the **Remote Port** (default 162). |

### Readable information

| Area | Content |
|---|---|
| System information | Name, description, uptime, contact and location of the firewall. |
| Interfaces and traffic | Interface names, link status, speed, traffic and error counters. |
| IP addresses and routing | IPv4 and IPv6 addresses, routing table, ARP and neighbour entries, IP statistics. |
| TCP, UDP and ICMP statistics | Protocol counters, open TCP connections and UDP listeners of the firewall itself. |
| Resources: CPU, memory, disks | CPU load and usage, memory and swap, disk space and disk I/O, load averages. |
| Processes and installed software | Running processes with their CPU and memory use, installed packages. |

LLDP neighbours (LLDP-MIB) are readable with **Everything**.

### Allow SNMP on the interface

In **Network > Interfaces**, edit the interface the monitoring server reaches,
for example *port1 (LAN)*, and add **SNMP** to the **Administrative access**.

## LLDP

The global LLDP setting is in **System > Settings > LLDP**:

| Field | Description |
|---|---|
| Receive LLDP | Learn neighbouring devices from their announcements. |
| Transmit LLDP | Announce the firewall. |

Every interface has the settings **Receive LLDP** and **Transmit LLDP** in
**Network > Interfaces** with the values *Use global setting*, on or off. By
default LAN interfaces transmit and WAN interfaces receive.

Learned neighbours appear in the column **LLDP neighbour** of the interface
list and under **LLDP neighbours** in the interface editor: the neighbour's
name, port and description. See
[Interfaces & Zones](../interfaces-zones.md).

## Verification

1. **System > SNMP**: the panel on the right shows *Agent running*.
2. From the monitoring server, query the system group, for example
   `snmpwalk -v2c -c monitoring 203.0.113.2 system` against the interface
   with SNMP access; the answer contains the description, location and
   contact.
3. Disconnect an interface cable: the monitoring server receives a link down
   trap.
4. **Network > Interfaces**: the LLDP neighbour column names the switch port
   of each interface connected to an LLDP-capable switch.

## Limitations

- SNMP access is read only.
- One query port applies to all communities and users; the trap source port
  cannot be set.
- Notifications are the events listed above; there are no traps for HA, VPN
  tunnels, intrusion prevention, antivirus, routing protocols or
  configuration changes, and the events cannot be selected per community.

## Related guides

- [Interfaces & Zones](../interfaces-zones.md)
- [Local-In Policy](../local-in-policy.md)
- [Settings](settings.md)
