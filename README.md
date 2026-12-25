# Daniel and Revelation Seminars

The website at danielandrevelationseminars.com: Parminder Biant's seminars, catalogued by year and seminar.

The site is built by the generator in [mvmnt-websites/themidnightcry.co.uk](https://github.com/mvmnt-websites/themidnightcry.co.uk),
from this repository's data and that one's YouTube catalogue. Only Parminder Biant's presentations are shown.

- `data/config.json` – site name, wording, menu and contact details. Plain wording: no motto, no donation prompts.
- `data/speakers.json` – keeps only Parminder Biant.
- `data/legacy.json` – the 271 seminars from the old hand-written site, imported once by `scripts/import_old_site.py`.
  Edit this file directly from now on.
- `data/resources.json` – the Resources page.
- `legacy_files/` – the old site's pages, notes and pictures, published at their original addresses. Old seminar
  pages are replaced by redirects to their new pages; the others (such as `beginners.html`) are served as they were.
- `static/` – files that replace the generator's own, such as the site icon.

New presentations appear every Wednesday, after The Midnight Cry's weekly update has fetched them
(`.github/workflows/publish.yml`). Any push to `main` rebuilds the site too.

To build and preview on your own computer, with both repositories side by side:

    SITE_ROOT=$PWD python3 ../themidnightcry.co.uk/scripts/build.py
    python3 -m http.server 8139 --directory dist   # http://127.0.0.1:8139
