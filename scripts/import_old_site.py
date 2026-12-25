#!/usr/bin/env python3
"""One-off import of the hand-written site (kept in legacy_files/) into data/legacy.json.

The old home page lists every seminar, newest first, as "28th March 2026 - Tahiti."; each seminar's own
page gives its sessions, videos and notes. The output has the same shape as The Midnight Cry's
data/legacy.json, so the same generator builds both sites.

Run it with the generator's scripts next to this repository, as they are on GitHub Actions:
    GENERATOR=../themidnightcry.co.uk python3 scripts/import_old_site.py
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GENERATOR = Path(os.environ.get("GENERATOR", ROOT.parent / "themidnightcry.co.uk")).resolve()
sys.path.insert(0, str(GENERATOR / "scripts"))
import import_legacy  # noqa: E402  (the two old sites were hand-written the same way)
from common import clean, iso, parse_date  # noqa: E402

OLD = ROOT / "legacy_files"
import_legacy.LEGACY = OLD

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def text(fragment):
    return clean(re.sub(r"<[^>]+>", " ", fragment)).strip(" .-")


def name_by_preceding_text(href):
    """Sessions for a page that names its videos in plain text rather than bold, e.g.

        <p>(11-21-17) - Sin Bearer.</p> <p><iframe ...></p>

    Each video is named by the last bold text before it, or else the last line of text before it. A video
    with no text since the one before is another part of the same session. American dates at the start
    of a name move to the end, where the generator reads them: 'Sin Bearer (21 November 2017)'.
    """
    content = import_legacy.body(href)
    content = re.sub(r"<h2>.*?</h2>", " ", content, flags=re.S)  # the site name and the page's topic
    talks, start = [], 0
    for m in re.finditer(r"<iframe[^>]*youtube(?:-nocookie)?\.com/embed/([A-Za-z0-9_-]{11}).*?(?:</iframe>|>)", content, re.S):
        segment = content[start:m.start()]
        start = m.end()
        bold = [text(b) for b in re.findall(r"<b>(.*?)</b>", segment, re.S) if text(b)]
        lines = [text(x) for x in re.split(r"</?p[^>]*>|<br\s*/?>", segment) if text(x)]
        title = bold[-1] if bold else (lines[-1] if lines else "")
        if not title and talks:
            talks[-1]["videos"].append(m.group(1))
            continue
        us = re.match(r"\((\d{1,2})-(\d{1,2})-(\d{2})\)\s*-?\s*(.*)", title)
        if us:
            month, day, year, rest = us.groups()
            title = f"{rest} ({int(day)} {MONTHS[int(month) - 1]} 20{year})"
        talks.append({"title": title, "videos": [m.group(1)], "docs": []})
    return talks


# Seminar pages the old home page never linked to.
UNLISTED = {"parminderbirmingham.html": "6th May 2017 - Birmingham, UK"}


def main():
    listed = re.findall(r'<a href="([A-Za-z0-9_]+\.html)"[^>]*>(.*?)</a>', import_legacy.body("index.html"), re.S)
    listed += list(UNLISTED.items())
    events, seen = [], set()
    for order, (href, label) in enumerate(listed, 1):
        if href in seen or href in ("index.html", "contact.html") or not (OLD / href).exists():
            continue
        seen.add(href)
        page = import_legacy.read_event(href)
        if not page["talks"]:
            continue
        if any(not t["title"] for t in page["talks"]):
            named = name_by_preceding_text(href)
            videos = lambda talks: [v for t in talks for v in t["videos"]]
            assert videos(named) == videos(page["talks"]), href  # the same videos, only named and split
            page["docs"] += [d for t in page["talks"] for d in t["docs"]]  # notes stay on the seminar's page
            page["talks"] = named
        # every page's main heading is the site's name; a second one, where there is one, is the topic
        topic = re.findall(r"<h2>(.*?)</h2>", import_legacy.body(href), re.S)[1:2]
        page["title"] = clean(re.sub(r"<[^>]+>", " ", topic[0])).rstrip(".") if topic else ""
        label = clean(label).rstrip(".")
        year = re.search(r"(?:19|20)\d\d", label)
        year = int(year.group(0)) if year else 0
        date = parse_date(label, year) or (year, 0, 0)
        location = label.rsplit(" - ", 1)[1].strip() if " - " in label else ""
        events.append({"slug": href[:-5], "date": iso(date), "year": year, "order": order, "label": label,
                       "section": "", "annotated": False, "location": location, **page})
    out = ROOT / "data" / "legacy.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(events, ensure_ascii=False, indent=1) + "\n")
    talks = sum(len(e["talks"]) for e in events)
    print(f"{len(events)} seminars, {talks} sessions -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
