#!/usr/bin/env python3
"""One-time freeze of the live devbookclub.org site (wget mirror) into a
static archive with no forms.

The mirror was taken from the live Netlify site on 2026-12-24. This script:

  * drops wget's duplicate `foo.html` copies of `foo/index.html`
  * renames asset files saved as `main.css?id=<hash>.css` back to their real
    names (Pages ignores query strings, so the HTML references still work)
  * removes every form: the newsletter signup on every page and the contact
    form; deletes the pages that were only forms (RSVP US/CA, RSVP UK/EU)
    and every link to them
  * rewrites the sitemap to the pages that remain

Kept for the record; already applied. Safe to re-run (idempotent).
Usage: python3 scripts/freeze.py public
"""
import pathlib
import re
import shutil
import sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "public")

# wget duplicates
for f in list(root.rglob("*.html")):
    twin = f.with_suffix("") / "index.html"
    if twin.exists() and f.read_bytes() == twin.read_bytes():
        f.unlink()

# Query-string asset names
for f in list(root.rglob("*?id=*")):
    clean = f.name.split("?id=")[0]
    f.rename(f.with_name(clean))

# Form-only pages
for d in ["rsvp", "rsvp-uk"]:
    shutil.rmtree(root / d, ignore_errors=True)

for page in root.rglob("*.html"):
    t = page.read_text()

    # Newsletter signup (an <aside> holding only the form)
    t = re.sub(r'\s*<aside class="mt-10 lg:mt-24[^"]*">.*?</aside>', "", t, flags=re.S)

    # Contact form and the sentence pointing at it
    t = re.sub(r'\s*<div class="my-20">\s*<form.*?</form>\s*</div>', "", t, flags=re.S)
    t = t.replace(", or use the form below to send us a message.", ".")
    t = t.replace(', via Twitter <a href="https://twitter.com/_devbookclub">@_devbookclub</a>.',
                  ', or via Twitter <a href="https://twitter.com/_devbookclub">@_devbookclub</a>.')

    # Nav links to the RSVP pages (desktop and mobile menus)
    t = re.sub(r'\s*<a class="text-sm uppercase[^"]*" href="/rsvp(?:-uk)?/">[^<]*</a>', "", t)

    # Homepage hero: RSVP call to action
    t = t.replace(" Join the conversation by submitting your RSVP now.", "")
    t = t.replace("The Dev Book Club is currently reading Refactoring", "The Dev Book Club read Refactoring")
    t = re.sub(r'\s*<div class="mt-10 flex flex-row space-x-10">\s*<a href="/rsvp/".*?</div>', "", t, flags=re.S)

    # Book page: "Reserve your spot" button
    t = re.sub(r'\s*<div class="[^"]*">\s*<a class="block" href="/rsvp/">.*?</a>\s*</div>', "", t, flags=re.S)

    page.write_text(t)

# Sitemap: only pages that still exist
sm = root / "sitemap.xml"
if sm.exists():
    t = sm.read_text()

    def keep(m):
        path = re.sub(r"^https://devbookclub\.org", "", m.group(1)) or "/"
        p = root / path.lstrip("/")
        return m.group(0) if (p.is_file() or (p / "index.html").is_file()) else ""

    t = re.sub(r"\s*<url>\s*<loc>([^<]+)</loc>.*?</url>", keep, t, flags=re.S)
    sm.write_text(t)

leftover = [
    (p.relative_to(root).as_posix(), why)
    for p in root.rglob("*.html")
    for why, pat in [("form", "<form"), ("rsvp link", 'href="/rsvp'), ("netlify", "netlify")]
    if pat in p.read_text()
]
print("leftovers:", leftover or "none")
