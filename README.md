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
- [draw.io](https://www.drawio.com/) desktop for network diagrams, exported to
  SVG by `scripts/export_diagrams.sh`.
- [Mermaid](https://mermaid.js.org/) for flow charts, rendered in the browser.
  The script is served from this site
  (`docs/assets/javascripts/mermaid-<version>.min.js`, MIT licence next to it)
  and loaded only on pages with a diagram, so the site makes no requests to a
  CDN. `overrides/main.html` loads it; to update it, replace the file and the
  version in both places.
- [mkdocs-glightbox](https://github.com/blueswen/mkdocs-glightbox): every
  image and diagram opens in a lightbox when clicked (zoom, drag, pinch zoom
  on touch screens, Esc or the close button to close; the alt text is the
  caption). The plugin copies GLightbox into the site; nothing is loaded from
  a CDN. Mermaid charts get an expand control in their top right corner that
  opens them in the same lightbox (`docs/assets/javascripts/diagram-zoom.js`).
  Do not wrap an image in a link to itself; the lightbox does this. An image
  that must not open in the lightbox gets the class `off-glb`.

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

- `scripts/export_diagrams.sh`: exports the draw.io diagrams to SVG (see
  [Diagrams](#diagrams));
- `python3 scripts/check_content.py`: rejects other vendors' product names,
  IP addresses outside the documentation ranges (RFC 5737, RFC 3849), host
  names in private-use domains, names listed (as SHA-256) in
  `scripts/denylist.sha256`, and the upstream project name outside the
  attribution and switching pages. Diagram sources and SVGs are checked as
  well;
- `mkdocs build --strict`.

Pushes to `main` deploy the current version with `mike`.

## Writing guidelines

- User documentation only: concepts, settings, menu paths. No internal design
  notes, test environments or credentials.
- Example addresses only from `192.0.2.0/24`, `198.51.100.0/24`,
  `203.0.113.0/24` and `2001:db8::/32`; neutral names (*Head office*,
  *Branch-Office*, *Office LAN*). No vendor model numbers or serial numbers,
  in text, screenshots or diagrams.
- Describe what is released, as product documentation only: no roadmap,
  test status, known-issue or comparison text. Unreleased features are left
  out until they ship.

### Structure of a guide

Each guide, or each feature section of a longer guide, covers where it
applies:

1. **What it is**: the feature and the problem it solves.
2. **How it works**: the concepts and the order in which things happen.
3. **Configuration example**: step by step, with the demo configuration.
4. **Result**: what the administrator sees afterwards (monitors, logs,
   counters), with screenshots.
5. **Why it works**: the technical background in depth (packet path,
   evaluation order, protocol details), so that a reader can reason about a
   case the guide does not show.

Add screenshots of the web interface and diagrams wherever they make a step
or a concept easier to follow.

### Page layout

A feature with several scenarios becomes a section:

- an **Overview** page: concepts, how it works, the variants compared and when
  to use which, interactions with policies, routing, Local-In policy and
  SD-WAN, and why it works;
- one page per **scenario** (for example site-to-site, remote access);
- a **Monitoring & troubleshooting** page.

Variants that are only a setting within a scenario (for example IKEv1 and
IKEv2) are not separate pages; where their steps differ, use content tabs.
A page that moves gets a redirect from its old URL. The IPsec section is the
reference example.

## Diagrams

| Kind | Tool | Where |
|---|---|---|
| Network and topology diagrams | draw.io | `.drawio` source and exported `.svg` in `docs/assets/diagrams/<guide>/` |
| Flow charts, decision flows, sequence diagrams | Mermaid | inline in the Markdown page |

### Network diagrams (draw.io)

Start from `docs/assets/diagrams/_template/boundgate-network.drawio`, which
shows every building block, or open the shape library
`docs/assets/diagrams/_template/boundgate-shapes.xml` (draw.io desktop:
**File > Open Library**; app.diagrams.net: **File > Open Library from >
Device**) and drag the shapes from it. Edit with
[draw.io desktop](https://github.com/jgraph/drawio-desktop/releases) or
<https://app.diagrams.net/>; both store the same file format.

![Building blocks](docs/assets/diagrams/_template/boundgate-network.svg)

Style:

- Device: white rounded box, line icon centred at the top, the name in bold
  and an identifier line (role or address) below it. Icons are the simple
  line drawings of the library; no vendor icons or logos.
- Port: small square box on the device edge, labelled with the port or
  interface name (`port1`, `WAN`, `Branch-Office`). Port boxes are children
  of the device and move with it.
- Link: straight line, port to port, label in the middle on a white
  background. Crossing lines hop with an arc (`jumpStyle=arc`, size 8; set on
  all link styles of the library).
- Group: large rounded box with a bold title at the top (sites, HA pairs).
- White background, Helvetica / sans-serif, no shadows or gradients,
  straight or orthogonal layout.
- A diagram that uses more than one link type has a legend (library entry
  *Legend*; delete the rows that are not used). A one-row legend under the
  drawing saves height.

Size: diagrams are shown at the full width of the content column, about
880 px on a wide screen (wider than the running text), and open full size in
the lightbox. Draw them for that:

- Canvas width (the exported SVG) about 1100 px, at most 1300 px. A wider
  topology is split into two diagrams or drawn top to bottom.
- Font sizes as in the template: device names 14 px bold, identifier lines
  13 px, ports, link labels and notes 12 px, group titles 15 px bold. Do not go
  below 12 px; at 1100 px a 14 px label is still 11 px on the page.
- Keep empty space small: devices close to the group edge, groups close
  together, a gap between two devices just long enough for the link label.
- Ports on the top edge of a device sit left or right of the icon.

Any other wide element (a large screenshot, a table) can also use the full
width of the content column: add `{ .wide }` after an image, or the class
`wide` to an HTML block.

Line colour and pattern show the connection type:

| Connection | Line |
|---|---|
| Ethernet (copper) | black `#1A1A1A`, 1.5 px |
| Fibre | orange `#E08A00`, 2 px |
| WAN1 (also a single WAN) | red `#C62828`, 2.5 px |
| WAN2 | blue `#1565C0`, 2.5 px |
| WAN3 | green `#1E8449`, 2.5 px |
| WAN4 | purple `#6A1B9A`, 2.5 px |
| VPN tunnel | teal `#00897B`, dashed, 2 px |
| Wireless | grey `#8A949B`, dotted, 2 px |
| HA / heartbeat / stacking | dark grey `#4A555D`, 4 px |
| Aggregation (LAG) | the member links in their own colour, with a small unfilled ellipse (`#4A555D`) around them near each end, optionally labelled (`LAG1`, `LACP`) |
| Standby member of an active / passive pair | the colour of its type, dashed; label `standby` (the active member stays solid, label `active` optional) |

The WAN colours follow the order of the WAN interfaces; in the demo
configuration ISP-A is WAN1 (red) and ISP-B is WAN2 (blue).

Export: run `scripts/export_diagrams.sh` (needs draw.io desktop; on macOS
`brew install --cask drawio`). It writes `<name>.svg` next to every
`<name>.drawio` (`<name>-<page>.svg` for a diagram with several pages).
Commit both files. Reference the SVG from the page:

```markdown
![Site-to-site topology](../../assets/diagrams/ipsec/site-to-site.svg)
```

The docs workflow installs a pinned draw.io release and runs the same script
before every build and deployment, so the site always shows SVGs generated
from the committed `.drawio` sources, even if an SVG in the repository was
not exported again after a change. The `.drawio` files and the template are
excluded from the site (`exclude_docs` in `mkdocs.yml`).

### Flow charts (Mermaid)

Write the chart in a `mermaid` code block. The theme draws neutral boxes and
thin lines in the colours of the light and dark scheme; mark decisions (and,
if needed, a highlighted path) with the orange accent:

````markdown
```mermaid
flowchart TD
    A([Start]) --> B{Decision?}
    B -- yes --> C[Step]
    classDef decision stroke:#C03E14,stroke-width:2px
    class B decision
    linkStyle 1 stroke:#C03E14,stroke-width:2px
```
````

Keep fixed colours to this accent: other colours would not adapt to the dark
scheme.

## Licence

The documentation text is licensed under the
[Creative Commons Attribution 4.0 International licence](LICENSE) (CC BY 4.0).
