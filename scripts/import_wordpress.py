#!/usr/bin/env python3
"""One-time import of the old WordPress blog into data/posts.json + assets/blog/.
Keeps each post's original slug so networkingaustin.com/<slug>/ keeps working."""
import json, os, re, html, urllib.request, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://networkingaustin.com/wp-json/wp/v2"
UA = {"User-Agent": "Mozilla/5.0"}
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as r: return r.read()
cats = {c["id"]: c["name"] for c in json.loads(get(API + "/categories?per_page=100"))}
posts = []
for page in range(1, 4):
    batch = json.loads(get(f"{API}/posts?per_page=100&page={page}&_embed=wp:featuredmedia"))
    posts += batch
    if len(batch) < 100: break
os.makedirs(os.path.join(ROOT, "assets", "blog", "raw"), exist_ok=True)
def fetch_img(url):
    url = html.unescape(url).split("?")[0]
    ext = os.path.splitext(url)[1].lower() or ".jpg"
    name = re.sub(r"[^a-z0-9-]", "", os.path.splitext(os.path.basename(url))[0].lower())[:50] + "-" + hashlib.md5(url.encode()).hexdigest()[:6] + ext
    dest = os.path.join(ROOT, "assets", "blog", "raw", name)
    if not os.path.exists(dest):
        try: open(dest, "wb").write(get(url))
        except Exception as e: print("  img fail", url, e); return None
    return name
out = []
for p in posts:
    body = p["content"]["rendered"]
    imgs = {}
    for src in set(re.findall(r'<img[^>]+src="([^"]+)"', body)):
        if "networkingaustin.com" in src:
            n = fetch_img(src)
            if n: imgs[src] = n
    feat = None
    fm = p.get("_embedded", {}).get("wp:featuredmedia") or []
    if fm and fm[0].get("source_url"): feat = fetch_img(fm[0]["source_url"])
    out.append({
        "slug": p["slug"], "title": html.unescape(re.sub("<[^>]+>", "", p["title"]["rendered"])),
        "date": p["date"][:10], "modified": p["modified"][:10],
        "categories": [cats.get(c, "") for c in p["categories"]],
        "excerpt": html.unescape(re.sub("<[^>]+>", "", p["excerpt"]["rendered"])).strip(),
        "html": body, "images": imgs, "featured": feat,
    })
    print(p["date"][:10], p["slug"], len(imgs), feat)
out.sort(key=lambda x: x["date"], reverse=True)
json.dump(out, open(os.path.join(ROOT, "data", "posts.json"), "w"), indent=1)
print(len(out), "posts")
