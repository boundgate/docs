#!/bin/sh
# Export every draw.io diagram under docs/ to SVG next to its source.
#
#   scripts/export_diagrams.sh            export all *.drawio files
#   scripts/export_diagrams.sh FILE...    export the given files
#
# A diagram with one page becomes <name>.svg; a diagram with several pages
# becomes <name>-1.svg, <name>-2.svg, ... (one file per page, in page order).
#
# Needs the draw.io desktop application. DRAWIO overrides the command, for
# example DRAWIO="xvfb-run -a drawio" on a Linux machine without a display.
# DRAWIO_ARGS adds options (CI: --no-sandbox --disable-gpu).
set -eu

cd "$(dirname "$0")/.."

if [ -z "${DRAWIO:-}" ]; then
    if command -v drawio >/dev/null 2>&1; then
        DRAWIO=drawio
    elif [ -x /Applications/draw.io.app/Contents/MacOS/draw.io ]; then
        DRAWIO=/Applications/draw.io.app/Contents/MacOS/draw.io
    else
        echo "draw.io desktop not found; install it or set DRAWIO" >&2
        exit 1
    fi
fi

if [ "$#" -eq 0 ]; then
    set -- $(find docs -name '*.drawio' | sort)
fi

count=0
for src in "$@"; do
    base="${src%.drawio}"
    pages=$(grep -o '<diagram[ >]' "$src" | wc -l | tr -d ' ')
    if [ "$pages" -eq 0 ]; then
        echo "$src: no pages" >&2
        exit 1
    fi
    page=1
    while [ "$page" -le "$pages" ]; do
        if [ "$pages" -eq 1 ]; then
            out="$base.svg"
        else
            out="$base-$page.svg"
        fi
        # Light theme and a white background, so a diagram looks the same in the
        # light and the dark docs scheme. No embedded fonts: the labels use the
        # reader's sans-serif font and the file stays small.
        # shellcheck disable=SC2086
        $DRAWIO ${DRAWIO_ARGS:-} --export --format svg --svg-theme light --embed-svg-fonts false \
            --border 10 --page-index "$page" --output "$out" "$src" >/dev/null
        if [ ! -s "$out" ]; then
            echo "$src: export of page $page failed" >&2
            exit 1
        fi
        sed 's/background: transparent; background-color: transparent;/background: #FFFFFF; background-color: #FFFFFF;/' \
            "$out" >"$out.tmp" && mv "$out.tmp" "$out"
        echo "$src -> $out"
        count=$((count + 1))
        page=$((page + 1))
    done
done
echo "exported $count diagram page(s)"
