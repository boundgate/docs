# Web console

**Opened with:** the **>_** button in the top bar of the web interface

The web console opens a console session of the firewall in the browser. It
shows the same console menu as SSH and the serial or video console, running
as `root`: interface assignment, setting interface addresses, reboot, ping,
the shell and the other console functions. No SSH client is needed and SSH
can stay closed on every interface.

## How it works

Each **>_** click opens a console window on top of the current page. The
window can be moved, resized, minimised to a tab at the bottom of the page,
maximised and renamed. Its toolbar offers **Copy selection**, **Clear
console**, **Save output** (the output, including the scrollback, as a text file) and
**Close**. Several windows can be open at the same time; the firewall runs
up to three console sessions in total.

Behind each window the firewall starts a terminal server (ttyd) for this one
session. It listens only on a local socket, and the web server passes the
session to it through a random address that is valid once. The session
ends when:

- the window is closed or the browser leaves the page,
- the browser does not connect within 30 seconds of opening,
- there is no keyboard input for the idle timeout (15 minutes by default).

Opening and closing a session is recorded in the audit log with the
administrator's name and source address.

## Access rights

The web console gives a full `root` console. It is therefore available only
to administrators with the **super_admin** profile, whatever the areas of
other admin profiles allow; for other administrators the **>_** button is
not shown. The connection uses the same HTTPS session as the web interface,
so it is reachable wherever the web interface is: through the HTTPS
Administrative Access of an interface and the
[Local-In policies](../local-in-policy.md).

## Related guides

- [Administrators & Admin Profiles](administrators.md)
- [Settings](settings.md)
