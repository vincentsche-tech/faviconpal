#!/usr/bin/env python3
"""Insert a `HEIC to ICO` nav item after the AVIF one, on every page.

Idempotent: a page that already links to /heic-to-ico/ is skipped, so this can
be re-run any time. The heic page itself is generated with `class="active"`
already applied and is therefore left alone.
"""
import glob
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
NAV_RE = re.compile(r'(\n(\s*)<a href="/avif-to-ico/"[^>]*>AVIF to ICO</a>)')
NEW = '\n{ind}<a href="/heic-to-ico/">HEIC to ICO</a>'

changed, skipped, absent = [], [], []

files = sorted(glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True))
for path in files:
    rel = os.path.relpath(path, ROOT).replace("\\", "/")
    html = open(path, encoding="utf-8").read()

    if 'href="/heic-to-ico/"' in html:
        skipped.append(rel)
        continue

    m = NAV_RE.search(html)
    if not m:
        absent.append(rel)
        continue

    indent = m.group(2)
    html = html[:m.end()] + NEW.format(ind=indent) + html[m.end():]
    open(path, "w", encoding="utf-8").write(html)
    changed.append(rel)

print("pages scanned:", len(files))
print("nav updated  :", len(changed))
for f in changed:
    print("   +", f)
print("skipped (already had it):", len(skipped))
for f in skipped:
    print("   =", f)
if absent:
    print("no AVIF nav (untouched):", len(absent))
    for f in absent:
        print("   ?", f)

# ---- sitemap ----
sm = os.path.join(ROOT, "sitemap.xml")
s = open(sm, encoding="utf-8").read()
if "heic-to-ico" in s:
    print("sitemap: already contains heic-to-ico")
else:
    m = re.search(r"  <url>\s*<loc>[^<]*avif-to-ico/[^<]*</loc>.*?</url>", s, re.S)
    if not m:
        print("sitemap: AVIF entry not found, NOT modified")
    else:
        entry = ("""
  <url>
    <loc>https://www.faviconpal.com/heic-to-ico/</loc>
    <lastmod>2026-12-04</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.9</priority>
  </url>""")
        s = s[:m.end()] + entry + s[m.end():]
        open(sm, "w", encoding="utf-8").write(s)
        print("sitemap: added heic-to-ico")

import xml.etree.ElementTree as ET
print("sitemap urls:", len(ET.parse(sm).getroot()))
