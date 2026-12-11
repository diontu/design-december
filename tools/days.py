#!/usr/bin/env python3
"""Give the homepage a label for every day that is in the build (run by build.sh).

Reads each released day page in the built site (countdown pages are skipped, so
unreleased days stay secret) and puts its concept and headline into the homepage
in place of the <!-- DAYS --> marker, as window.DD_DAYS = {"10": {...}, ...}.
"""
import html, json, pathlib, re, sys

out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
MARK = "<!-- DAYS -->"


def text(fragment):
    return html.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


def grab(pattern, page):
    m = re.search(pattern, page, re.S)
    return text(m.group(1)) if m else ""


days = {}
for day in range(1, 26):
    path = out / str(day) / "index.html"
    if not path.exists():
        continue
    page = path.read_text(encoding="utf-8")
    concept = grab(r'class="dd-concept"><span>Concept: (.*?)</span>', page)
    if not concept:  # countdown page: nothing to reveal yet
        continue
    days[str(day)] = {
        "title": grab(r"<title>Day \d+ · (.*?) · ", page),
        "concept": concept,
        "line": grab(r"<h1[^>]*>(.*?)</h1>", page),
    }

home = out / "index.html"
s = home.read_text(encoding="utf-8")
data = json.dumps(days, ensure_ascii=False).replace("</", "<\\/")
home.write_text(s.replace(MARK, "<script>window.DD_DAYS=" + data + ";</script>", 1), encoding="utf-8")
print(f"days: labelled {len(days)} days on the homepage")
