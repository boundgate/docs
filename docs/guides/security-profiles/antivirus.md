# AntiVirus

**Menu:** Security Profiles > AntiVirus

An AntiVirus profile checks the files that pass through the firewall and
stops known malware before it reaches the client. The profile is attached to
an ACCEPT [firewall policy](../firewall-policy.md) and works in both
inspection modes of the policy:

- **Flow-based** policies check files by their SHA-256 hash against the
  malware hash list while the transfer passes. Optionally, files are also
  handed to the antivirus engine after the transfer.
- **Proxy-based** policies send web downloads and uploads through the proxy,
  where the antivirus engine scans them with its full signature set before
  they are delivered.

Both modes share one AntiVirus database: the virus signatures of the
antivirus engine and the malware hash list.

## Concepts

### What is scanned

| Inspection mode | HTTP | HTTPS | FTP, SMTP, CIFS (SMB) |
|---|---|---|---|
| Flow-based | Hash list, optional scan after the transfer | Not decrypted, passes unscanned | Hash list |
| Proxy-based | Antivirus engine and hash list | Antivirus engine and hash list, with a full SSL inspection profile | Hash list, in the inspection instance of the policy |

POP3, IMAP and MAPI are not inspected, and neither are the encrypted
variants of the inspected protocols (FTPS, SMTPS, SMB encryption). HTTPS
content can only be scanned by a proxy-based policy whose
[SSL/SSH Inspection](ssl-inspection.md) profile uses **Full SSL
Inspection**; without it, the policy editor shows a note that HTTPS content
is not inspected.

### The malware hash list

The hash list holds SHA-256 hashes of known malware files. It has three
parts:

| Part | Content |
|---|---|
| Built-in | The standard antivirus test files (the 68-byte test file and its ZIP and nested ZIP variants). Always present, so the profile can be checked without real malware. |
| Feed | Hashes of new malware samples from the MalwareBazaar feed, downloaded with your own Auth-Key. Off by default; see [Security Updates](security-updates.md#configure-the-sources-and-keys). |
| Learned | Hashes of files the antivirus engine detected after a flow-based transfer. From then on the same file is blocked in-line, in every policy. |

Feed and learned hashes older than the retention period (default 30 days)
are removed; at most 250,000 feed hashes and 10,000 learned hashes are kept.

### How a flow-based policy blocks a file

The inspection instance of the policy follows each file of the selected
protocols and calculates its hash. The hash is complete when the last
packet of the file arrives. If the hash is on the list, that packet is
dropped, so the client never receives the whole file, and the connection is
ended:

- a plain HTTP download receives a block page when the complete response
  fits in the dropped packet, otherwise the connection is reset;
- other protocols and uploads are reset;
- an FTP file is only identified when its data connection closes, so the
  file has already arrived; the event is logged and the connection reset.

With **Scan extracted files with the antivirus engine**, files of the
selected protocols are also stored and scanned after the transfer. A
detection is logged as *detected*, not blocked, because the file has
already reached the client, and its hash is added to the learned part of
the hash list. **Hold files until scanned** closes that gap for plain HTTP:
the last packet of a file is held back until the engine has a verdict. The
sender repeats the packet; a clean file then completes, an infected one is
blocked on its first transfer. Holding adds a short delay to every held
file (well under a second for small files, a few seconds for files of
several megabytes). Web page parts such as HTML, text, scripts, images and
fonts are not held, only scanned afterwards. Without a verdict within 60
seconds the file passes.

### How a proxy-based policy scans a file

The proxy passes each web download and upload to the antivirus engine.
While a large file is scanned, a small part of it is forwarded to the
client so that the connection does not time out; the rest follows once the
file is found clean. An infected file is replaced by a block page that
names the detection. Files larger than **Largest scanned file (MB)** are
passed without a scan.

The antivirus engine needs about 1.5 GB of memory. It is off by default and
switched on at the top of the AntiVirus page. While it is off, proxy-based
policies cannot select an AntiVirus profile, and a profile still attached
to such a policy raises a warning when the configuration is applied.
Flow-based hash checks do not need the engine.

## The AntiVirus page

![AntiVirus page with the engine settings, the database status and the profile list](../../assets/screenshots/antivirus/antivirus-list.png)

The page shows three panels above the profile list.

**Antivirus engine** holds the global engine settings, applied with
**Save**:

| Field | Description |
|---|---|
| Antivirus engine | Switches the antivirus engine on or off. It scans proxy-based downloads and the extracted files of flow-based policies. Its signatures are updated every 4 hours by default. The switch is unavailable when the engine is not installed. |
| When the engine is unavailable | **Pass traffic** or **Block traffic**. Applies to proxy-based policies while the engine is not running. When the global **Inspection services** setting on the [File Filter](file-filter.md#inspection-services) page blocks, this setting is overridden and shown as such. |
| Largest scanned file (MB) | 1 to 200, default 10. Larger files pass without a scan. In flow-based policies, larger files are not hashed either. |

**AntiVirus database** summarises the shared database in one line: the date
of the virus signatures and the number of built-in, feed and learned
hashes. Its link opens the hash feed settings under **System > Firmware &
Updates > Update Settings**.

**Inspection engine** shows whether the proxy and the antivirus engine are
running, the date of the signatures and the free memory. A warning appears
when the firewall has less memory than the engine needs.

The list has the columns **Name**, **Comments**, **Inspected Protocols**,
**AntiVirus scan** and **Ref.** (the number of policy profile combinations
that use the profile; click it to see where the profile is used). A
profile that is in use cannot be deleted. The factory profile *default*
scans all protocols and blocks known malware.

## Create an AntiVirus profile

1. Go to **Security Profiles > AntiVirus** and click **Create New**, or
   select a profile and choose **Clone** to start from a copy.
2. Enter a **Name** and, optionally, **Comments**.
3. Leave **AntiVirus scan** on **Block**.
4. Under **Inspected Protocols**, switch off the protocols that should not
   be checked.
5. Under **Options** and **In flow-based policies**, choose the extra
   checks.
6. Click **OK**. The change is applied immediately; policies that use the
   profile pick it up without a further step.

![Editing the AntiVirus profile default](../../assets/screenshots/antivirus/antivirus-edit.png)

### General

| Field | Description |
|---|---|
| Name | Up to 35 letters, digits, dots, dashes and underscores; unique among AntiVirus profiles. Shown in the policy editor and in the logs. |
| Comments | Free text shown in the list. |
| AntiVirus scan | **Block** checks and blocks files. **Off** keeps the profile attached but checks nothing. |

### Inspected Protocols

| Field | Description |
|---|---|
| HTTP | Downloads and uploads of web traffic. Proxy-based policies also scan HTTPS with full SSL inspection. |
| SMTP | Files in sent and received email, checked by hash in the inspection instance of the policy. |
| FTP | FTP transfers, checked by hash when the data connection closes. |
| CIFS (SMB) | Files copied over Windows file sharing, checked by hash. |

The page notes that POP3, IMAP and MAPI are not inspected and that HTTPS
downloads are scanned when the policy also uses full SSL inspection.

### Options

| Field | Description |
|---|---|
| Count Windows programs attached to email as viruses | Flow-based policies: SMTP messages that carry a Windows executable (recognised by its content, not by its name) are blocked. |
| Also detect malware for mobile platforms | Flow-based policies: the hash list includes Android malware (APK and DEX files) from the hash feed. |

### In flow-based policies

| Field | Description |
|---|---|
| Scan extracted files with the antivirus engine | Stores the files of the selected protocols and scans them after the transfer. A detection is logged and its hash is learned, so the next transfer of the same file is blocked. Needs the antivirus engine. |
| Hold files until scanned (plain HTTP) | Shown when the scan is on. Holds the last packet of each plain HTTP file until the scan is finished, so infected files are blocked on their first transfer. |
| Hold files up to (MB) | Shown when holding is on. 1 to 200, default 5. Larger files are only scanned after the transfer. |

The section ends with a summary of what flow-based inspection can and
cannot do with this profile.

## Attach the profile to a policy

1. Go to **Policy & Objects > Firewall Policy** and edit an ACCEPT policy.
2. Under **Firewall/Network Options**, choose the **Inspection mode**.
3. Under **Security Profiles**, switch on **AntiVirus** and select the
   profile. The help text under the toggle describes what is scanned in the
   selected mode.
4. For HTTPS scanning in a proxy-based policy, also select an
   [SSL/SSH Inspection](ssl-inspection.md) profile with **Full SSL
   Inspection**.
5. Set **Log traffic** to at least **Security events** and click **Save**.

## Examples

### Flow-based scanning for the office

In the demo configuration the policy *LAN to Internet* is flow-based and
uses the profile *default*. A client in the office LAN downloads the
antivirus test file over plain HTTP from `downloads.example.net`. The
inspection instance recognises the hash of the built-in list and drops the
last packet; the client receives a block page or a reset, and **Log &
Report > Security** records:

> Blocked by AntiVirus 'default': known malware (SHA-256 list) (eicar.com)

HTTPS downloads of the same policy are not decrypted and pass without a
check. Add the hash feed to block more than the test files, and consider
**Scan extracted files with the antivirus engine** on firewalls with enough
memory.

### Full scanning for a proxy-based policy

To scan web downloads with the complete signature set:

1. Switch on **Antivirus engine** on the AntiVirus page and click **Save**.
   Wait until **Inspection engine** shows the engine as running and a
   signature date.
2. Create an [SSL/SSH Inspection](ssl-inspection.md) profile with **Full
   SSL Inspection** and install the inspection CA on the clients.
3. Set the policy's **Inspection mode** to **Proxy-based** and select the
   AntiVirus and SSL/SSH Inspection profiles.

Infected downloads over HTTP and HTTPS are now replaced by the AntiVirus
block page, which names the file and the detection.

### Keeping downloads available when the engine stops

By default, proxy-based transfers are blocked with an "inspection
unavailable" page while the antivirus engine or the file filter service is
not running. To let traffic pass uninspected instead, set **Inspection
services** on the File Filter page to **Pass the transfer uninspected**;
**When the engine is unavailable** on the AntiVirus page then decides for
the antivirus engine.

## Verification

- **Profile status:** the **Inspection engine** panel shows whether the
  engine runs and when its signatures were last updated. **System >
  Firmware & Updates > Security Updates** lists the *AntiVirus database*
  with its state, version and next update.
- **Test file:** download the standard antivirus test file through the
  policy from a client. Over plain HTTP it is blocked in both modes, because
  its hash is on the built-in list.
- **Logs:** **Log & Report > Security** lists every AntiVirus event with
  the profile, policy, client, file name and action (blocked or detected).
  Filter the view to AntiVirus to see only these events. See
  [Monitoring & Logs](../../monitoring-logs.md).

    ![AntiVirus events in Log & Report > Security](../../assets/screenshots/antivirus/antivirus-events.png)

- **Dashboard:** **Dashboard > Security** counts the AntiVirus events by
  action next to the other engines, for the selected time range.
- **Policy:** the Security Profiles column of the policy list shows which
  policies carry an AntiVirus profile; [Diagnostics](diagnostics.md) helps
  to work out which profiles act on a given connection.

## Limitations

- Flow-based policies cannot decrypt HTTPS; their HTTPS downloads pass
  unscanned. Scanning HTTPS needs proxy-based inspection with full SSL
  inspection.
- Flow-based hash checks only recognise files whose exact hash is on the
  list. The optional engine scan in flow mode detects after the transfer,
  except for plain HTTP files held with **Hold files until scanned**.
- POP3, IMAP, MAPI and the encrypted variants of FTP, SMTP and SMB are not
  inspected.
- Files larger than the largest scanned file size pass without a scan.
- The antivirus engine needs about 1.5 GB of memory; on small systems it may
  not start.

## Related guides

- [Security Profiles](index.md)
- [File Filter](file-filter.md)
- [SSL/SSH Inspection](ssl-inspection.md)
- [Security Updates](security-updates.md)
- [Firewall Policy](../firewall-policy.md)
