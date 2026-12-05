"""MkDocs hook: Umami event attributes on links of every generated page.

The edit button gets docs-edit, links to GitHub github-click and links to the
download page of boundgate.org download-click. Links that already carry
data-umami-event are left alone."""
import re

EVENTS = (
    (re.compile(r'\brel="edit"'), "docs-edit"),
    (re.compile(r'\bhref="https://boundgate\.org/download/?[^"]*"'), "download-click"),
    (re.compile(r'\bhref="https://github\.com/boundgate(?:/[^"]*)?"'), "github-click"),
)


def _tag(match):
    a = match.group(0)
    if "data-umami-event" in a:
        return a
    for pattern, name in EVENTS:
        if pattern.search(a):
            return a[:-1] + f' data-umami-event="{name}">'
    return a


def on_post_page(output, page, config):
    return re.sub(r"<a\b[^>]*>", _tag, output)
