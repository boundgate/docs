# Boundgate documentation

Source of the Boundgate user documentation, published at
<https://docs.boundgate.org/>.

Boundgate is a firewall operating system based on OPNsense. OPNsense® is a
registered trademark of Deciso B.V.; Boundgate is not affiliated with or
endorsed by Deciso B.V.

## Toolchain

- [MkDocs](https://www.mkdocs.org/) with the
  [Material](https://squidfunk.github.io/mkdocs-material/) theme.
- [mike](https://github.com/jimporter/mike) for versioned documentation on the
  `gh-pages` branch, which GitHub Pages serves.

Material for MkDocs is in maintenance mode: critical and security fixes
continue until May 2027, no new features. All versions are pinned with hashes
in `requirements.txt` (generated from `requirements.in`). Migration to its
successor, [Zensical](https://zensical.org/), which reads `mkdocs.yml`, is to
be evaluated before the 27.7 platform series, including how versioning is
handled there.

## Versions

Documentation is versioned per platform series. The label is the calendar
version of the first Boundgate release on that series:

| Docs version | Platform series |
|---|---|
| `2026.12` (alias `latest`) | 26.7 |

The version that `main` deploys is set by `DOCS_VERSION` in
`.github/workflows/docs.yml`.

## Local preview

```sh
python3 -m venv .venv
.venv/bin/pip install --require-hashes -r requirements.txt
.venv/bin/mkdocs serve
```

## Checks

Every pull request runs:

- `python3 scripts/check_content.py`: rejects other vendors' product names,
  IP addresses outside the documentation ranges (RFC 5737, RFC 3849), host
  names in private-use domains, names listed (as SHA-256) in
  `scripts/denylist.sha256`, and the upstream project name outside the
  attribution and switching pages;
- `mkdocs build --strict`.

Pushes to `main` deploy the current version with `mike`.

## Writing guidelines

- User documentation only: concepts, settings, menu paths. No internal design
  notes, test environments or credentials.
- Example addresses only from `192.0.2.0/24`, `198.51.100.0/24`,
  `203.0.113.0/24` and `2001:db8::/32`.
- Describe what is released, as product documentation only: no roadmap,
  test status, known-issue or comparison text. Unreleased features are left
  out until they ship.

## Licence

The documentation text is licensed under the
[Creative Commons Attribution 4.0 International licence](LICENSE) (CC BY 4.0).
