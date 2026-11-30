#!/usr/bin/env python3
"""Add the Mochi favicon to every built HTML page (run by build.sh)."""
import pathlib, sys

out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
TAG = '<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">'
n = 0
for page in out.rglob("*.html"):
    s = page.read_text()
    if 'rel="icon"' in s or "</head>" not in s:
        continue
    page.write_text(s.replace("</head>", TAG + "\n</head>", 1))
    n += 1
print(f"favicon: added to {n} pages")
