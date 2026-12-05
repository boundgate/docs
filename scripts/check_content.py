#!/usr/bin/env python3
"""Content check for the Boundgate documentation repository.

Fails (exit 1) when a tracked text file contains:

* product names of other firewall vendors (see VENDOR_PATTERNS);
* IPv4 addresses outside the documentation ranges of RFC 5737 and a few
  well-known values (loopback, unspecified, netmasks);
* IPv6 addresses outside the documentation prefix of RFC 3849
  (2001:db8::/32), link-local, loopback and unspecified;
* host names in private-use top-level domains (.internal, .lan, .corp,
  .localdomain);
* any token whose SHA-256 is listed in scripts/denylist.sha256 (names that
  must never be published; stored as hashes so the list itself discloses
  nothing);
* a phrase whose normalised form is listed in scripts/copied-text.deny
  (wording of the reference firewall's GUI and documentation, rewritten
  once in our own words; stored as "<word count> <sha256>" so the list does
  not republish it; normalised: lower case, runs of other characters than
  a-z and 0-9 replaced by one space);
* the upstream project name outside the files in UPSTREAM_NAME_ALLOWED.

Usage: python3 scripts/check_content.py [paths...]   (default: whole repository)
"""

from __future__ import annotations

import hashlib
import ipaddress
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

TEXT_SUFFIXES = {".md", ".yml", ".yaml", ".txt", ".py", ".html", ".css", ".js", ".json", ".toml", ".cfg", ".sh",
                 ".drawio", ".svg", ".xml", ""}
SKIP_FILES = {"LICENSE"}  # verbatim licence text
# third-party files kept verbatim (vendored so the site makes no requests to other servers)
SKIP_PREFIXES = ("docs/assets/javascripts/mermaid-",)

# Vendor product names, assembled from parts so this file passes its own check.
_V = "f" + "orti"
VENDOR_PATTERNS = [
    re.compile(r"\b" + _V + r"[a-z0-9-]*", re.IGNORECASE),
]

# The upstream name may only appear in attribution and switching instructions.
UPSTREAM_NAME = re.compile(r"opnsense", re.IGNORECASE)
# product documentation only: no roadmap, test status, known-issue or comparison wording
STATUS_WORDING = re.compile(r"\b(planned|roadmap|coming soon|not yet (?:validated|tested|supported|available)|untested|tested|known issues?|workaround|work in progress|todo|fixme|beta|experimental|broken|reference firewall)\b", re.IGNORECASE)
UPSTREAM_NAME_ALLOWED = {
    "README.md",
    "mkdocs.yml",
    "docs/index.md",
    "docs/about.md",
    "docs/getting-started/install/index.md",
    "docs/release-notes/index.md",
    "scripts/check_content.py",
    ".github/workflows/docs.yml",
}

IPV4 = re.compile(r"(?<![\w.])(\d{1,3}(?:\.\d{1,3}){3})(?:/\d{1,2})?(?![\w.])")
IPV4_ALLOWED_NETS = [
    ipaddress.ip_network(n)
    for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24", "127.0.0.0/8", "0.0.0.0/32")
]
IPV6 = re.compile(r"(?<![\w:])((?:[0-9a-f]{1,4}:){2,7}[0-9a-f]{0,4}|(?:[0-9a-f]{1,4}:)+:(?:[0-9a-f]{1,4}:?)*|::[0-9a-f]{1,4}(?::[0-9a-f]{1,4})*)(?:/\d{1,3})?(?![\w:])", re.IGNORECASE)
IPV6_ALLOWED_NETS = [ipaddress.ip_network(n) for n in ("2001:db8::/32", "fe80::/10", "::1/128", "::/128")]

PRIVATE_TLD = re.compile(r"\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:internal|lan|corp|localdomain)\b", re.IGNORECASE)

TOKEN = re.compile(r"[a-z0-9][a-z0-9._-]*[a-z0-9]", re.IGNORECASE)
WORD = re.compile(r"[a-z0-9]+")


def load_denylist() -> set[str]:
    path = ROOT / "scripts" / "denylist.sha256"
    hashes = set()
    if path.exists():
        for line in path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                hashes.add(line.split()[0].lower())
    return hashes


def load_copied_phrases() -> dict[int, set[str]]:
    path = ROOT / "scripts" / "copied-text.deny"
    phrases: dict[int, set[str]] = {}
    if path.exists():
        for line in path.read_text().splitlines():
            line = line.split("#", 1)[0].strip()
            if line:
                count, digest = line.split()
                phrases.setdefault(int(count), set()).add(digest.lower())
    return phrases


def copied_phrase_lines(text: str, phrases: dict[int, set[str]]) -> list[int]:
    """Line numbers where a denylisted phrase starts (the text is one word stream, so a phrase
    split over two lines or interrupted by markup is found as well)."""
    lower = text.lower()
    matches = list(WORD.finditer(lower))
    words = [m.group(0) for m in matches]
    lines = []
    for count, digests in phrases.items():
        for i in range(len(words) - count + 1):
            if hashlib.sha256(" ".join(words[i:i + count]).encode()).hexdigest() in digests:
                lines.append(lower.count("\n", 0, matches[i].start()) + 1)
    return sorted(lines)


def tracked_files() -> list[pathlib.Path]:
    try:
        out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, check=True,
                             capture_output=True, text=True).stdout
        return [ROOT / p for p in out.splitlines() if p]
    except (OSError, subprocess.CalledProcessError):
        return [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts]


def ipv4_ok(text: str) -> bool:
    try:
        addr = ipaddress.ip_address(text)
    except ValueError:
        return True  # not an address (version number etc.)
    if text.startswith("255."):
        return True  # netmask
    return any(addr in net for net in IPV4_ALLOWED_NETS)


def ipv6_ok(text: str) -> bool:
    try:
        addr = ipaddress.ip_address(text)
    except ValueError:
        return True  # not an address (time stamps etc.)
    return any(addr in net for net in IPV6_ALLOWED_NETS)


def token_hashes(token: str) -> list[str]:
    token = token.lower()
    parts = token.split(".")
    variants = {token} | {".".join(parts[i:]) for i in range(len(parts))} | set(parts)
    return [hashlib.sha256(v.encode()).hexdigest() for v in variants if v]


def check_file(path: pathlib.Path, denylist: set[str], phrases: dict[int, set[str]]) -> list[str]:
    rel = path.relative_to(ROOT).as_posix()
    if rel in SKIP_FILES or rel.startswith(SKIP_PREFIXES) or path.suffix.lower() not in TEXT_SUFFIXES or rel in ("scripts/denylist.sha256", "scripts/copied-text.deny"):
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return []
    problems = [f"{rel}:{n}: wording copied from another product, write it in our own words"
                for n in copied_phrase_lines(text, phrases)]
    for lineno, line in enumerate(text.splitlines(), 1):
        where = f"{rel}:{lineno}"
        for pat in VENDOR_PATTERNS:
            if pat.search(line):
                problems.append(f"{where}: other vendor's product name")
        if UPSTREAM_NAME.search(line) and rel not in UPSTREAM_NAME_ALLOWED:
            problems.append(f"{where}: upstream project name outside the attribution allow-list")
        for m in IPV4.finditer(line):
            if not ipv4_ok(m.group(1)):
                problems.append(f"{where}: IPv4 address outside documentation ranges (RFC 5737): {m.group(1)}")
        for m in IPV6.finditer(line):
            if not ipv6_ok(m.group(1)):
                problems.append(f"{where}: IPv6 address outside documentation prefix (RFC 3849): {m.group(1)}")
        if path.suffix.lower() == ".md" and rel.startswith("docs/") and STATUS_WORDING.search(line):
            problems.append(f"{where}: status/roadmap/comparison wording in product documentation")
        if PRIVATE_TLD.search(line):
            problems.append(f"{where}: host name in a private-use domain")
        if denylist:
            for tok in TOKEN.findall(line):
                if any(h in denylist for h in token_hashes(tok)):
                    problems.append(f"{where}: denylisted name")
                    break
    return problems


def main(argv: list[str]) -> int:
    denylist = load_denylist()
    phrases = load_copied_phrases()
    files = [pathlib.Path(a).resolve() for a in argv] if argv else tracked_files()
    problems = []
    for f in files:
        if f.is_file():
            problems.extend(check_file(f, denylist, phrases))
    for p in problems:
        print(p)
    if problems:
        print(f"content check failed: {len(problems)} problem(s)", file=sys.stderr)
        return 1
    print(f"content check passed ({len(files)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
