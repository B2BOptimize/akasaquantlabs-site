#!/usr/bin/env python3
"""Fail if site/ is missing a required file or links to a local file that doesn't exist.

Checks every root-relative or relative href/src in the HTML files and url() in the CSS.
External links (https:, mailto:, tel:) and #anchors are not fetched. Also refuses Pages
Functions / Workers files: this is a static site, and they would run code on our domain.

Usage: check_site.py [SITE_DIR]   (default: site/ next to this script)
"""
import re
import sys
from pathlib import Path

SITE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "site"
REQUIRED = ["index.html", "404.html", "styles.css", "_headers", "robots.txt"]
REF = re.compile(r'''(?:href|src)\s*=\s*["']([^"']+)["']|url\(\s*["']?([^"')]+)["']?\s*\)''')

errors = [f"missing required file: site/{name}" for name in REQUIRED if not (SITE / name).is_file()]
errors += [f"not allowed in a static site: site/{p.relative_to(SITE)}"
           for p in SITE.rglob("*") if p.name in ("_worker.js", "_routes.json") or p.name == "functions"]
errors += [f"symlink not allowed: site/{p.relative_to(SITE)}" for p in SITE.rglob("*") if p.is_symlink()]

for page in sorted(list(SITE.rglob("*.html")) + list(SITE.rglob("*.css"))):
    for match in REF.finditer(page.read_text(encoding="utf-8")):
        ref = (match.group(1) or match.group(2)).strip()
        if re.match(r"^([a-z][a-z0-9+.-]*:|//|#)", ref, re.I):
            continue
        path = ref.split("#")[0].split("?")[0]
        if not path:
            continue
        target = SITE / path.lstrip("/") if path.startswith("/") else page.parent / path
        if target.is_dir():
            target = target / "index.html"
        if not target.is_file():
            errors.append(f"{page.relative_to(SITE)}: broken local link {ref!r}")

if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)
print(f"site/ OK ({sum(1 for p in SITE.rglob('*') if p.is_file())} files)")
