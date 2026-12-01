# Traffic Shaping

**Menu:** Policy & Objects > Traffic Shaping (tabs **Traffic Shaping Policy**,
**Traffic Shaper**, **Traffic Shaping Profile**) and Dashboard > Traffic
Shaping Monitor

Traffic shaping limits and prioritises the bandwidth that sessions through
the firewall may use. A shaper describes a bandwidth; a traffic shaping
policy decides which sessions use it. Typical uses are a cap for guest
devices, a limit for large software downloads so that they do not fill the
internet link, and the marking of business traffic with a DSCP value so that
the provider's network can prioritise it.

Shaping works alongside the [firewall policies](firewall-policy.md): a firewall
policy decides whether a session is allowed, the traffic shaping policies
decide how much bandwidth the allowed session gets. Shaping applies to traffic
through the firewall, including traffic sent through [SD-WAN](sd-wan.md)
members, traffic inspected by the IPS and the connections the web proxy makes
for proxy-based policies.

## Concepts

### Forward and reverse direction

Every session has two directions:

- **Forward** is the direction of the session's originator: for a client
  that opens a connection to a web server on the internet, forward is the
  upload of the client.
- **Reverse** is the direction of the replies: for the same client, the
  download.

A traffic shaping policy selects a shaper for each direction separately. A
download limit therefore goes into the **Reverse Shaper** field, an upload
limit into the **Shared Shaper** field. A limit for both directions selects
the shaper in both fields; the shaper then applies its bandwidth to each
direction on its own (a 50 Mbps shaper allows 50 Mbps down and 50 Mbps up).

### Shaper types

| Type | Tab | What it limits |
|---|---|---|
| Shared shaper | Traffic Shaper > Shared | One bandwidth for all sessions that use it together, in each direction a policy uses it, summed over every outgoing interface (both SD-WAN members included). With **Per policy**, each traffic shaping policy that uses it gets a bandwidth of its own. |
| Per-IP shaper | Traffic Shaper > Per-IP | The bandwidth of each address on its own: the destination address of the download, the source address of the upload. Ten guest devices behind a 5 Mbps per-IP shaper can use 5 Mbps each. |
| Traffic shaping profile | Traffic Shaping Profile | Shares the bandwidth of one interface between shaping classes, with a guaranteed share for each class. Applied to an interface in the interface editor. |

Sessions that share one shaper share its bandwidth fairly: each session gets
an equal part of what is free, so one large download can not starve the
interactive sessions using the same shaper.

### Which shaping a session gets

Traffic shaping policies are checked from the top of the list to the bottom
when a session starts; the first policy that matches decides. For each
direction the session then uses one of the following, in this order:

1. the shared shaper selected for that direction,
2. otherwise the per-IP shaper of the policy,
3. otherwise the class of the traffic shaping profile on the outgoing
   interface (the class the policy assigns, or the default class of the
   profile).

A session that matches no traffic shaping policy is not limited by a shaper;
it uses the default class of the profile of its outgoing interface if the
interface has one.

### Shaping classes and profiles

A shaping class is a number from 2 to 31 with a name. A traffic shaping
policy assigns a class to its sessions; a traffic shaping profile lists
classes with a priority and a guaranteed share of the interface bandwidth.
When the interface is busy, each class receives at least its guaranteed
share; bandwidth one class does not use is available to the others. A higher
priority raises the weight of a class when classes compete for the free
bandwidth.

The profile uses the **Estimated bandwidth** of the interface (Network >
Interfaces) as the total: the upstream value for the outbound profile, the
downstream value for the inbound profile.

The factory configuration contains five classes and a profile named
*default* that uses them. The profile is not applied to any interface.

| Class ID | Name | Priority in *default* | Guaranteed in *default* |
|---|---|---|---|
| 2 | Voice / real-time (EF) | Top | 20 % |
| 3 | Video / interactive (AF41) | Critical | 30 % |
| 4 | Business critical (AF31) | High | 30 % |
| 5 | Default / best effort | Medium | 15 % (default class) |
| 6 | Bulk / background (CS1) | Low | 5 % |

### DSCP marking

A traffic shaping policy, a shared shaper or a per-IP shaper can set the
DSCP value of the packets, so that devices beyond the firewall can prioritise
them. The value is entered as six binary digits, for example `101110` for
Expedited Forwarding (EF) or `011010` for AF31. The forward value is set on
the packets of the originator, the reverse value on the replies. A DSCP value
set in the traffic shaping policy takes precedence over the value of the
shaper it uses.

### Inspected and proxied traffic

- Sessions inspected by the IPS are shaped after the inspection.
- For proxy-based firewall policies, the connections the web proxy opens to
  the servers are shaped; the connection between the client and the proxy is
  not. The proxy's connections are matched by destination, outgoing
  interface and service only, and one policy applies to both directions. A
  traffic shaping policy with a source address or a source interface does
  not apply to them: to shape proxied web traffic, use a policy with
  **Source** *any* and no source interface.

## Traffic Shaping Policy tab

The tab lists the traffic shaping policies in the order they are checked,
with their interfaces, source, destination, service, the shapers and class
they use, the schedule and the status. Drag a row to change the order.

![Traffic shaping policies of the demo configuration](../assets/screenshots/traffic-shaping/policy-list.png)

The tools above the list:

- **Test traffic shaping policies** (flask icon) shows which policy, shaper
  and class a session would get; see [Verification](#verification).
- **Traffic Shaping Monitor** (gauge icon) opens the monitor.

## Create a shared shaper

1. Go to **Policy & Objects > Traffic Shaping**, open the **Traffic Shaper**
   tab and set **Type** to **Shared**.
2. Click **Create New**.
3. Enter a **Name** and set the **Maximum Bandwidth** with its unit.
4. Optionally set a DSCP value and, under **Advanced Options**, **Per
   policy**.
5. Click **Save**.

![Shared shaper Updates](../assets/screenshots/traffic-shaping/shaper-edit.png)

| Field | Description |
|---|---|
| Name | Up to 35 characters, unique among the shared shapers. |
| Comments | Optional description, shown in the list. |
| Traffic priority | **High**, **Medium** or **Low**. Kept with the shaper; the bandwidth of a shared shaper is set by its maximum. |
| Maximum Bandwidth | The bandwidth all sessions using the shaper share, per direction, in kbps, Mbps or Gbps (required, at least 1). |
| Guaranteed Bandwidth | Off by default. Kept with the shaper; it can not be higher than the maximum. Guarantees for groups of traffic are configured with a traffic shaping profile. |
| DSCP | When on, the packets of the sessions using the shaper are marked with this value (six binary digits). |
| Per policy | Advanced option. **All policies** (default): one bandwidth for every policy that uses the shaper. **Per policy**: each traffic shaping policy using it gets its own bandwidth. |

![Shared shapers with their utilisation](../assets/screenshots/traffic-shaping/shapers-list.png)

The list of shared shapers shows the current **Bandwidth Utilization**
against the maximum and the **Dropped Packets** of each shaper, and in
**Ref.** the number of policies that use it.

## Create a per-IP shaper

1. On the **Traffic Shaper** tab set **Type** to **Per-IP** and click **Create New**.
2. Enter a **Name** and the **Maximum Bandwidth** each address may use.
3. Optionally set forward and reverse DSCP values.
4. Click **Save**.

| Field | Description |
|---|---|
| Name | Up to 35 characters, unique among the per-IP shapers. |
| Comments | Optional description. |
| Maximum Bandwidth | Bandwidth of each address, per direction. The download is counted per destination address (the client), the upload per source address. |
| Max Concurrent Sessions | 0 means unlimited. The number is kept with the shaper; it does not limit the number of sessions. |
| Forward DSCP | When on, the packets of the originator are marked with this value. |
| Reverse DSCP | When on, the replies are marked with this value. |

Behind source NAT the upload of all clients leaves with the translated
address; the per-IP upload limit then applies to that address as a whole.

## Create a traffic shaping policy

1. On the **Traffic Shaping Policy** tab click **Create New**.
2. Enter a **Name**.
3. Under **If Traffic Matches**, select the **Outgoing interface** and,
   optionally, the **Source interface**, then the source, destination and
   service.
4. Under **Then**, turn on **Apply shaper** and select the shapers, or turn
   on **Assign shaping class ID** and select a class. Under **Advanced
   Options** set the DSCP values if needed.
5. Click **Save**. The policy is applied immediately.

![Traffic shaping policy for software downloads](../assets/screenshots/traffic-shaping/policy-edit.png)

### General settings

| Field | Description |
|---|---|
| Name | Up to 35 characters, unique among the traffic shaping policies. |
| Status | **Enabled** (default) or **Disabled**. A disabled policy is skipped. |
| Comments | Optional description. |

### If Traffic Matches

| Field | Description |
|---|---|
| Source interface | Optional. Interfaces, zones or SD-WAN zones the sessions arrive on. Empty matches every incoming interface. |
| Outgoing interface | Interfaces, zones or SD-WAN zones the sessions leave by (required). Select the SD-WAN zone, for example *SD-WAN*, to shape internet traffic over every member. |
| Source | Address objects and groups. *any* matches every source. |
| Negate source | Advanced option: the policy matches every source except the selected ones. |
| Destination | Address objects and groups. Hidden when an internet service is selected. |
| Internet Service | Entries of the [Internet Service Database](objects.md): their addresses and ports replace the destination and service. Use this, for example, to shape the downloads of an update service by name. |
| Negate destination | Advanced option: the policy matches every destination except the selected ones. |
| Service | Services and service groups. Empty matches all services. Hidden when an internet service is selected. |
| Schedule | Off: the policy always applies. On: select a schedule; outside it the policy does not match. |

### Then

| Field | Description |
|---|---|
| Apply shaper | Shows the shaper fields. |
| Shared Shaper | Shared shaper for the forward direction (the upload of the client). |
| Reverse Shaper | Shared shaper for the reverse direction (the replies, the download of the client). |
| Per-IP Shaper | Per-IP shaper for each direction that has no shared shaper. |
| Assign shaping class ID | Shows the class field. |
| Class ID | Class of the traffic shaping profile on the outgoing interface. *Default class of the profile* leaves the class to the profile. |
| Forward DSCP | Advanced option: marks the packets of the originator with this value. |
| Reverse DSCP | Advanced option: marks the replies with this value. |

A policy needs at least a shaper, a per-IP shaper, a class or a DSCP
marking. Destination addresses and internet services can not be combined in
one policy.

## Create a traffic shaping profile

1. Open the **Traffic Shaping Profile** tab. The lower list shows the
   **Shaping Class IDs**; create the classes you need first with **Create
   New** in that list (**Class ID** from 2 to 31 and a **Class Name**).
2. Click **Create New** in the profile list and enter a **Name**.
3. Under **Traffic Shaping Classes**, click **Add class** for each class and
   set its priority, guaranteed and maximum percentage. Select the default
   class in the **Default** column.
4. Click **Save**.
5. Apply the profile to an interface: go to **Network > Interfaces**, edit
   the interface, set the **Estimated bandwidth** (upstream and downstream)
   and select the profile in the **Traffic Shaping** section as **Outbound
   shaping profile** and / or **Inbound shaping profile**.

| Field | Description |
|---|---|
| Name | Up to 35 characters, unique among the profiles. |
| Comments | Optional description. |
| Class ID | A shaping class; each class can be listed once per profile. |
| Default | The class of the sessions that no traffic shaping policy assigns a class to. It has to be one of the classes of the profile. |
| Priority | **Top**, **Critical**, **High**, **Medium** or **Low**. A higher priority raises the weight of the class when classes compete for free bandwidth. |
| Guaranteed % | Share of the interface bandwidth the class receives at least when the link is full. The guarantees of a profile add up to 100 % at most; the bar below the list shows the sum. |
| Maximum % | Kept with the class (1 to 100, not below the guarantee); the classes share the whole interface bandwidth beyond their guarantee. |

The interface settings for profiles:

| Field (Network > Interfaces) | Description |
|---|---|
| Estimated bandwidth | Upstream and downstream capacity of the link. The outbound profile shares the upstream value, the inbound profile the downstream value. The same values set the automatic weights of SD-WAN members and the utilisation shown on the dashboard. |
| Outbound shaping profile | Profile for the traffic leaving by this interface (upload on a WAN). |
| Inbound shaping profile | Profile for the replies arriving on this interface (download on a WAN). |

The profile list shows the default class, the other classes with their
guarantees and the interfaces each profile is applied to.

## Traffic Shaping Monitor

**Dashboard > Traffic Shaping Monitor** shows one entry per shaper in use: each
shared shaper, each per-IP shaper and each profile on an interface. For each
it shows the download (reverse) and upload (forward) rate against the
maximum, the number of sessions, the bytes and the dropped packets. Use
**Cards** for gauges or **Table** for a list.

![Traffic Shaping Monitor with the demo shapers](../assets/screenshots/traffic-shaping/monitor.png)

- A per-IP shaper shows the busiest address, the total and the number of
  addresses with traffic.
- A shaper with **Per policy** shows the total over its policies.
- Double-click an entry, or click it in the card view, to see its live
  sessions: source, destination with the host name where known, service,
  interfaces and the rate of each direction.

When a shaper is changed while sessions use it, those sessions keep the
previous settings until they end; the monitor counts them with the shaper
and notes the objects of previous settings that are still in use.

## Examples

The demo configuration contains a shared shaper, a per-IP shaper and three
traffic shaping policies. All three policies send traffic to the *SD-WAN*
zone, so the limits apply to both internet links together.

### Limit software downloads

Large update downloads should not fill the internet link during office
hours.

1. Create the shared shaper *Updates* with a **Maximum Bandwidth** of
   50 Mbps.
2. Create the traffic shaping policy *Software updates*:

   | Field | Value |
   |---|---|
   | Source interface | Internal |
   | Outgoing interface | SD-WAN |
   | Source | Office LAN |
   | Destination | Update Server |
   | Service | HTTP, HTTPS |
   | Reverse Shaper | Updates |

All office clients together download from the update service at no more
than 50 Mbps. Uploads to the service are not limited, because the policy has
no forward shaper. To shape an online service whose addresses change, select
it under **Internet Service** instead of a destination address.

### Bandwidth per office device

No single office device should take more than 20 Mbps of the internet link.

1. Create the per-IP shaper *Per-Device* with a **Maximum Bandwidth** of
   20 Mbps.
2. Create the traffic shaping policy *Office devices* with **Source
   interface** *Internal*, **Outgoing interface** *SD-WAN*, **Source** *Office
   LAN*, **Service** *ALL* and **Per-IP Shaper** *Per-Device*, below the
   other policies.

Every office address is limited to 20 Mbps download and 20 Mbps upload on
its own. Downloads from the update service still match *Software updates*
first, because the first matching policy decides.

### Mark and prioritise remote administration

SSH and remote desktop sessions should be marked as business critical and
keep their share of the upload when the link is busy.

1. Create the traffic shaping policy *Remote administration* with **Source
   interface** *Internal*, **Outgoing interface** *SD-WAN*, **Source** *Office
   LAN*, **Service** *SSH* and *RDP*, **Class ID** *4 Business critical
   (AF31)* and **Forward DSCP** `011010`.
2. Apply a profile that contains class 4, for example *default*, as
   **Outbound shaping profile** on each WAN interface, with the upstream
   bandwidth of the link as **Estimated bandwidth**.

The provider sees the sessions marked AF31; on the firewall, class 4 keeps
at least 30 % of the upstream bandwidth when the link is full. Without a
profile on the outgoing interface only the DSCP marking takes effect.

## Verification

- **Test tool:** on the **Traffic Shaping Policy** tab click **Test traffic
  shaping policies**. Enter the client address, the destination address or
  host name, the protocol and destination port and, if needed, the incoming
  and outgoing interface and the inspection path (as the firewall policy
  decides, flow-based or web traffic via the proxy). The result shows the
  firewall policy and the SD-WAN member, and for the download and the upload
  the matching traffic shaping policy, why each earlier policy did not
  match, the shaper or class with its current rate, and the DSCP value.
- **Debug flow:** **Network > Diagnostics > Debug Flow** includes a traffic
  shaping step with the same result for a traced session.
- **Monitor:** **Dashboard > Traffic Shaping Monitor** shows the rates and
  drops of each shaper and its live sessions. A rate close to the maximum
  together with dropped packets shows that the limit is reached.
- **Lists:** the **Traffic Shaper** tab shows the utilisation and drops of
  each shaper, and **Ref.** shows which shapers and classes are in use.

![Test tool: the download of an office client from the update service](../assets/screenshots/traffic-shaping/policy-test.png)

## Limitations

- A limit applies to each direction on its own; a shaper does not enforce a
  combined limit for download and upload.
- A session uses one shaping object per direction: a shared shaper, a per-IP
  shaper or a profile class. A class does not combine with a shaper in the
  same direction.
- The priority and guaranteed bandwidth of a shared shaper and the maximum
  percentage of a profile class are stored but not applied; guarantees are
  provided by the classes of a traffic shaping profile.
- The maximum number of concurrent sessions of a per-IP shaper is stored
  but not applied.
- Behind source NAT, a per-IP upload limit applies to the translated
  address.
- For the connections of the web proxy, source and incoming interface
  conditions are not checked and no DSCP value is set.
- Users, user groups, applications and URL categories can not be used as
  conditions of a traffic shaping policy.

## Related guides

- [Firewall Policy](firewall-policy.md): which sessions are allowed.
- [Interfaces & Zones](interfaces-zones.md): estimated bandwidth and the
  shaping profiles of an interface.
- [SD-WAN](sd-wan.md): the zone used as outgoing interface for internet
  traffic.
- [Objects](objects.md): addresses, services, schedules and internet
  services used in the policies.
