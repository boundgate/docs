# File Filter

**Menu:** Security Profiles > File Filter

A File Filter profile allows, logs or blocks file transfers by file type.
Use it to keep programs, installers or archives away from a network, to
stop uploads of office documents, or simply to record which kinds of files
are transferred. The type is recognised from the content of the file, not
from its name: an executable renamed to `.txt` is still an executable.

The profile is attached to an ACCEPT [firewall policy](../firewall-policy.md)
and works with flow-based and proxy-based inspection. It does not look for
malware; for that, add an [AntiVirus](antivirus.md) profile to the same
policy.

## Concepts

### Rules

A profile is an ordered list of rules. Each file is compared with the rules
from the top down, and the first rule that matches its protocol, traffic
direction and file type decides:

- **Block** stops the transfer and logs it;
- **Monitor** lets the transfer pass and logs it.

A file that no rule matches passes. A profile without rules lets every file
pass.

### Traffic direction

| Direction | Meaning |
|---|---|
| Incoming | Downloads: files sent to the clients of the policy. |
| Outgoing | Uploads and sent email: files sent by the clients of the policy. |
| Both | Either direction. |

### File types

The types are grouped as in the rule dialog:

| Group | File types |
|---|---|
| Executables | Windows executable (EXE), Windows library (DLL), Linux / Unix executable (ELF), macOS executable (Mach-O) |
| Installers and disk images | Windows installer (MSI), Disk image (ISO / UDF) |
| Scripts | Script (shell, batch, PowerShell, VBScript, Python, ...) |
| Documents | PDF document, Office document (legacy: doc, xls, ppt), Office document (docx, xlsx, pptx) |
| Archives | ZIP archive, RAR archive, 7-Zip archive, gzip / bzip2 / xz compressed file, tar archive, Windows cabinet (CAB) |
| Mobile applications | Android application (APK / DEX), Java archive / class (JAR) |

Scripts are plain text, so they are recognised by their first line (`#!`)
and by the file name. Password protection can be detected for ZIP archives,
Office documents and PDF files.

### Flow-based and proxy-based policies

| | Flow-based | Proxy-based |
|---|---|---|
| Where files are checked | Inspection instance of the policy | File filter service of the proxy (web), inspection instance of the policy (FTP, SMTP, CIFS) |
| HTTP | Downloads and uploads | Downloads and uploads |
| HTTPS | Not decrypted, passes | With an SSL/SSH Inspection profile using **Full SSL Inspection** |
| FTP, SMTP, CIFS (SMB) | Yes | Yes, in the inspection instance |
| Blocked web download | Block page when the response headers are in the blocked packet, otherwise a reset | Block page |
| Blocked upload or other protocol | Reset | Block page (web), reset (other protocols) |

The proxy checks every file of a form upload, wherever it starts in the
request. A download requested in parts that do not start at the beginning
of the file cannot be identified from its content; the proxy then fetches
the file from the start, unless it has already identified that file. It
decodes gzip, deflate and brotli content and asks servers for no other
encodings.

Encrypted variants (FTPS, SMTPS, SMB encryption), POP3 and IMAP are not
inspected.

### Inspection services

When a proxy-based policy uses a File Filter or AntiVirus profile, its web
transfers pass through the proxy's content inspection services. The
**Inspection services** setting decides what happens while one of them is
not available: by default the transfer is blocked with an "inspection
unavailable" page.

## The File Filter page

![File Filter page with the engine status, the inspection services setting and the profile list](../../assets/screenshots/file-filter/filefilter-list.png)

**Inspection engine** shows where files are filtered: **Flow-based** in the
inspection instance of the policy, **Proxy-based** in the file filter
service of the proxy, with its state (**Running**, **Idle (not used by any
policy)** or **Not installed**).

### Configure the inspection services

1. Go to **Security Profiles > File Filter**.
2. In the **Inspection services** panel, choose the behaviour.
3. Click **Save**. The setting is applied immediately.

| Field | Description |
|---|---|
| When the File Filter or AntiVirus service is not available | **Block the transfer (show a page)** (default) or **Pass the transfer uninspected**. Applies to proxy-based policies. Block also overrides the AntiVirus setting **When the engine is unavailable**; with Pass, the AntiVirus engine follows its own setting. |

The profile list has the columns **Name**, **Comments**, **Rules** (number
of rules), **Blocked file types** and **Ref.** (number of policy profile
combinations that use the profile). A profile in use cannot be deleted.

## Create a File Filter profile

1. Go to **Security Profiles > File Filter** and click **Create New**.
2. Enter a **Name** and, optionally, **Comments**.
3. Under **Rules**, click **Create New** to add a rule (see below). Add the
   rules in the order they should be checked; use the arrow buttons to move
   a rule up or down, the pencil to edit it and the bin to remove it.
4. Under **Logging**, choose whether files that no rule matches are logged.
5. Click **OK**. The profile is applied immediately.

![File Filter profile Guest with three rules](../../assets/screenshots/file-filter/filefilter-edit.png)

| Field | Description |
|---|---|
| Name | Up to 35 letters, digits, dots, dashes and underscores; unique among File Filter profiles. |
| Comments | Free text shown in the list. |
| Rules | Ordered rule list; the first matching rule decides. |
| Log all files | Proxy-based policies: files of a known type that no rule matched are logged as allowed as well. Blocked and monitored files are always logged. |

The section **Flow-based and proxy-based policies** at the end of the editor
summarises what each inspection mode covers.

### Add a rule

![Rule dialog of the File Filter](../../assets/screenshots/file-filter/filefilter-rule.png)

| Field | Description |
|---|---|
| Name | Up to 35 letters, digits, spaces, dots, dashes and underscores; unique within the profile. Appears in the log. |
| Traffic | **Incoming** (downloads), **Outgoing** (uploads and sent email) or **Both**. |
| Protocols | **HTTP**, **FTP**, **SMTP**, **CIFS**; at least one. HTTP also covers HTTPS that is decrypted by full SSL inspection. |
| File types | One or more types from the groups above. |
| Password protected | **Only password protected files**: the rule only matches encrypted ZIP archives, Office documents and PDF files. Other types never match a rule with this option. |
| Action | **Monitor** or **Block**. |

Click **OK** to add the rule to the list; the profile itself is saved with
**OK** at the bottom of the editor.

## Attach the profile to a policy

1. Go to **Policy & Objects > Firewall Policy** and edit an ACCEPT policy.
2. Under **Security Profiles**, switch on **File Filter** and select the
   profile.
3. For HTTPS downloads in a proxy-based policy, also select an
   [SSL/SSH Inspection](ssl-inspection.md) profile with **Full SSL
   Inspection**.
4. Set **Log traffic** to at least **Security events** and click **Save**.

## Examples

### No programs or archives for guests

In the demo configuration the proxy-based policy *Guest internet* uses the
File Filter profile *Guest*:

| # | Rule | Traffic | Protocols | File types | Action |
|---|---|---|---|---|---|
| 1 | Block programs | Incoming | HTTP, FTP, SMTP, CIFS | EXE, DLL, MSI, ELF, Mach-O, Script | Block |
| 2 | Block archives | Incoming | HTTP, FTP, SMTP, CIFS | RAR, 7-Zip, CAB | Block |
| 3 | Monitor documents | Both | HTTP | PDF, Office documents | Monitor |

A guest who downloads `setup.exe` or `tools.7z` from
`downloads.example.net` receives the File Filter block page with the rule
that matched. A download of `pricelist.pdf` passes and is logged as
monitored. ZIP archives are not listed, so they pass unlogged.

### Stopping password-protected archives in email

Encrypted archives cannot be scanned for malware. To block them in mail
sent through a flow-based policy towards a mail server, add a rule with
**Traffic** *Incoming*, **Protocols** *SMTP*, **File types** *ZIP archive*,
**Password protected** on and **Action** *Block*. Unencrypted ZIP archives
still pass and can be checked by an AntiVirus profile.

### Recording uploads of office documents

To see which office documents leave the network without blocking them, add
a rule with **Traffic** *Outgoing*, **Protocols** *HTTP*, the two Office
document types and PDF, and **Action** *Monitor*. With proxy-based
inspection and full SSL inspection this covers uploads to HTTPS sites as
well.

## Verification

- **Logs:** **Log & Report > Security** lists File Filter events with the
  profile, rule, file type, file name, client and action. Filter the view
  to File Filter. See [Monitoring & Logs](../../monitoring-logs.md).

    ![File Filter events of the policy Guest internet](../../assets/screenshots/file-filter/filefilter-events.png)

- **Dashboard:** **Dashboard > Security** counts the File Filter events by
  action next to the other engines.
- **Engine status:** the **Inspection engine** panel shows whether the file
  filter service of the proxy is running.
- **Test:** download a file of a blocked type through the policy from a
  client. Over plain HTTP a block page appears in both inspection modes;
  over HTTPS it appears only with proxy-based inspection and full SSL
  inspection. [Diagnostics](diagnostics.md) shows which profiles apply to
  a connection.

## Limitations

- Flow-based policies cannot decrypt HTTPS; HTTPS transfers pass
  unfiltered. Proxy-based policies need full SSL inspection for HTTPS.
- POP3, IMAP and the encrypted variants of FTP, SMTP and SMB are not
  inspected.
- File types are identified from the start of the file. Files inside
  archives are not unpacked and checked one by one.
- Scripts are recognised by their first line and their name only.
- Password protection is detected for ZIP, Office and PDF files only.

## Related guides

- [Security Profiles](index.md)
- [AntiVirus](antivirus.md)
- [SSL/SSH Inspection](ssl-inspection.md)
- [Firewall Policy](../firewall-policy.md)
