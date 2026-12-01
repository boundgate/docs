# Switch from OPNsense

!!! note "Coming soon"
    Step-by-step instructions, the repository package and its published
    SHA-256 checksum will be provided with the first Boundgate release. Do not
    use packages from any other source.

## Overview

A firewall running OPNsense 26.7 (fully updated) can be switched to Boundgate
without reinstalling. The switch replaces the core package with the Boundgate
package from the Boundgate package repository; the configuration is kept.

The switch is expected to work as follows:

1. Install the Boundgate repository package, which adds the package
   repository and its signing keys. Verify its checksum against the published
   value first.
2. Run the switch tool. It takes a configuration backup, downloads all
   packages before changing anything and then replaces the core package.
3. On first start, existing firewall rules are converted into
   [Firewall Policy](../guides/firewall-policy.md) and
   [Local-In Policy](../guides/local-in-policy.md) entries. The original rules
   are disabled, not deleted, and the change is protected by a rollback timer
   so that management access is not lost.

## Switching back

Switching back to OPNsense uses the same mechanism in reverse: the upstream
core package replaces the Boundgate package and the original filter rules are
restored. The switch tool prints the exact commands.
