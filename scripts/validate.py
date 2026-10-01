#!/usr/bin/env python3
"""Pre-ship checks: one H1, JSON-LD parses, FAQ schema = visible FAQ, no dup ids,
no missing local refs, title/description length, img alt + width. Run from repo root."""
import glob, html, json, os, re, sys
from collections import Counter
issues, n = [], 0
for f in glob.glob("**/*.html", recursive=True):
    if f.startswith(("pages/", "assets/")): continue
    s = open(f).read()
    if 'http-equiv="refresh"' in s: continue
    n += 1
    h1 = len(re.findall(r"<h1\b", s))
    if h1 != 1: issues.append((f, "h1 count", h1))
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try:
            for g in json.loads(m).get("@graph", []):
                if g.get("@type") == "FAQPage" and len(re.findall(r"<details>", s)) != len(g["mainEntity"]):
                    issues.append((f, "faq mismatch"))
        except Exception as e: issues.append((f, "jsonld", str(e)))
    ids = re.findall(r'\sid="([^"]+)"', s)
    if len(ids) != len(set(ids)): issues.append((f, "dup ids"))
    for ref in re.findall(r'(?:src|href)="(/[^"#?]*)', s):
        p = ref.lstrip("/")
        if ref.endswith("/"): p = os.path.join(p, "index.html")
        if p and not os.path.exists(p): issues.append((f, "missing", ref))
    if len(html.unescape(re.search(r"<title>(.*?)</title>", s).group(1))) > 60: issues.append((f, "title > 60"))
    if len(html.unescape(re.search(r'name="description" content="([^"]*)"', s).group(1))) > 160: issues.append((f, "desc > 160"))
    for img in re.findall(r"<img\b[^>]*>", s):
        if "alt=" not in img: issues.append((f, "img no alt"))
        if "width=" not in img: issues.append((f, "img no width"))
print(n, "pages checked;", "OK" if not issues else Counter(i[1] for i in issues))
for i in issues[:30]: print("  ", i)
sys.exit(1 if issues else 0)
