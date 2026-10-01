#!/usr/bin/env python3
"""
build.py — generates every HTML page of networkingaustin.com.

  pages/*.html       page bodies (edit copy here)
  data/posts.json    blog posts (imported from the old WordPress site)
  FAQ / PAGES below  per-page titles, descriptions, FAQs (schema is generated from the same list)

Run:  python3 scripts/build.py      (standard library only)
"""
import html, json, os, re
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://networkingaustin.com"
NAME = "Networking Austin"
PHONE = "512-589-1229"
EMAIL = "jim@networkingaustin.com"
GA_ID = ""            # e.g. "G-XXXXXXXXXX" — leave blank until GA4 exists
V = "6"               # cache-bust: bump on every CSS/JS change
TODAY = date.today().isoformat()
VENUE = {"name": "Chez Zee American Bistro", "street": "5406 Balcones Dr", "city": "Austin", "region": "TX", "zip": "78731"}
DIRECTORY = "https://networkingaustin.peopleshowcase.com/showcase/"
EVENTBRITE = "https://www.eventbrite.com/o/networking-austin-77614695183"

NAV = [("/be-a-guest/", "Be a Guest"), ("/join/", "Join"), ("/start-a-group/", "Start a Group"),
       (DIRECTORY, "Members"), ("/blog/", "Blog")]

ICONS = {
 "clock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
 "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
 "coffee": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9h13v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5V9z"/><path d="M17 10h1.5a2.5 2.5 0 0 1 0 5H17"/><path d="M8 3v3M12 3v3"/></svg>',
 "growth": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/></svg>',
 "handshake": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 17l2 2a1.4 1.4 0 0 0 2-2"/><path d="M14 14l2.5 2.5a1.4 1.4 0 0 0 2-2L15 11"/><path d="M21 12l-4-4-3 1-3-2-4 4-4-1"/><path d="M3 11l5 5a1.4 1.4 0 0 0 2-2"/></svg>',
 "people": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><circle cx="17" cy="9" r="2.5"/><path d="M16 14.5a5 5 0 0 1 5.5 5"/></svg>',
 "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>',
 "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>',
 "lock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>',
 "ticket": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8a2 2 0 0 0 2-2h14a2 2 0 0 0 2 2v2a2 2 0 0 0 0 4v2a2 2 0 0 0-2 2H5a2 2 0 0 0-2-2v-2a2 2 0 0 0 0-4z"/><path d="M14 6v12" stroke-dasharray="2 2"/></svg>',
 "check": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
 "flag": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V4"/><path d="M5 4h11l-2 4 2 4H5"/></svg>',
}

# ---------- FAQs (visible + FAQPage schema come from the same list) ----------
FAQ_HOME = [
 ("When and where does Networking Austin meet?",
  "Every Thursday from 7:00 to 8:30 am at Chez Zee American Bistro, 5406 Balcones Drive, Austin, TX 78731."),
 ("Can I visit before I join?",
  "Yes, guests are welcome every week. Tell us you're coming on the <a href=\"/be-a-guest/\">Be a Guest</a> page, then reserve your breakfast ticket on Eventbrite. You'll introduce yourself to the room and enjoy the buffet breakfast."),
 ("What happens at a Thursday meeting?",
  "Breakfast and open networking, then each member gives a brief 30–60 second introduction. Periodically a member gives a 10–15 minute featured presentation so the group can learn their business in depth."),
 ("What is expected of members?",
  "Attend regularly (at least 70% of meetings over any three-month period; you can send a substitute when you can't make it), invite guests, meet one-on-one with other members, welcome visitors, and look for ways to send business to the people in the room."),
 ("How do I become a member?",
  "Visit as a guest first, then complete the <a href=\"/join/\">online membership application</a>. You'll review and sign the membership agreement and pay securely through Stripe. Membership is annual."),
 ("What makes Networking Austin different?",
  "We put people before business. Members get to know each other personally first, because trust is what makes a referral worth giving. It's relationship-based networking, nothing added, and we've done it this way since 1988."),
 ("Can I start my own group?",
  "Yes. If you'd like to bring the Networking Austin format to your part of town or your industry, tell us about it on the <a href=\"/start-a-group/\">Start Your Own Group</a> page."),
 ("Is there a member directory?",
  "Yes. Browse current members by name, business or industry in the <a href=\"" + DIRECTORY + "\" rel=\"noopener\">Networking Austin member directory</a>."),
]
FAQ_GUEST = [
 ("Do I need a ticket to visit?",
  "Yes. Breakfast is reserved through Eventbrite. Fill out the guest form so we know who's coming, then grab your ticket for that Thursday."),
 ("What should I bring?",
  "Business cards and a short introduction: who you are, what you do, and who a good referral is for you. You'll have the chance to introduce yourself to the whole room."),
 ("Can I visit more than once?",
  "Of course. When you're ready, the <a href=\"/join/\">membership application</a> takes about five minutes."),
]
FAQ_JOIN = [
 ("Is my payment information safe?",
  "Yes. Payment is handled by Stripe's secure checkout. Card numbers never touch this website or our inbox, so we no longer collect card details on paper."),
 ("How long is membership?",
  "Membership is annual (12 months) and renews automatically unless you give written notice at least 30 days before your renewal date."),
 ("Can I still apply on paper?",
  "Yes. Use the \"Print this application\" button to print a clean copy, then bring it to a Thursday breakfast or email it to " + EMAIL + ". Payment is still completed online."),
]

def faq_html(items):
    return '<div class="faq">' + "".join(
        '<details><summary>%s</summary><p>%s</p></details>' % (html.escape(q), a) for q, a in items) + "</div>"

def faq_schema(items):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in items]}

ORG = {
 "@type": ["Organization", "ProfessionalService"], "@id": SITE + "/#org", "name": NAME,
 "url": SITE + "/", "logo": SITE + "/assets/icon-512.png", "image": SITE + "/assets/og-image.jpg",
 "description": "Relationship-based business networking group in Austin, Texas. Members meet every Thursday morning for breakfast at Chez Zee to build trust and exchange referrals. Since 1988.",
 "foundingDate": "1988", "telephone": "+1-" + PHONE, "email": EMAIL,
 "founder": {"@type": "Person", "name": "Jim McCullick", "jobTitle": "Founder / Owner"},
 "address": {"@type": "PostalAddress", "streetAddress": VENUE["street"], "addressLocality": "Austin", "addressRegion": "TX", "postalCode": VENUE["zip"], "addressCountry": "US"},
 "geo": {"@type": "GeoCoordinates", "latitude": 30.3367, "longitude": -97.7580},
 "areaServed": {"@type": "City", "name": "Austin, Texas"},
 "openingHoursSpecification": {"@type": "OpeningHoursSpecification", "dayOfWeek": "Thursday", "opens": "07:00", "closes": "08:30"},
 "sameAs": [EVENTBRITE, DIRECTORY],
 "makesOffer": [
   {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Business networking membership", "url": SITE + "/join/"}},
   {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Guest visit to the Thursday networking breakfast", "url": SITE + "/be-a-guest/"}},
   {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Start your own Networking Austin group", "url": SITE + "/start-a-group/"}}],
}
WEBSITE = {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": NAME, "publisher": {"@id": SITE + "/#org"}}
EVENT = {"@type": "Event", "name": "Networking Austin Thursday Networking Breakfast",
 "description": "Weekly relationship-based business networking breakfast. Guests welcome.",
 "eventSchedule": {"@type": "Schedule", "repeatFrequency": "P1W", "byDay": "https://schema.org/Thursday", "startTime": "07:00", "endTime": "08:30", "scheduleTimezone": "America/Chicago"},
 "startDate": "2026-01-01T07:00:00-06:00", "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "eventStatus": "https://schema.org/EventScheduled",
 "location": {"@type": "Place", "name": VENUE["name"], "address": ORG["address"]},
 "organizer": {"@id": SITE + "/#org"}, "url": SITE + "/be-a-guest/"}

def crumbs(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + p} for i, (n, p) in enumerate(items)]}

# ---------- Layout ----------
def ga():
    if not GA_ID: return ""
    return ('<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>\n'
            '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag("js",new Date());gtag("config","%s");</script>\n') % (GA_ID, GA_ID)

def head(title, desc, path, schema=None, og_type="website", noindex=False, preload_hero=False, image="/assets/og-image.jpg"):
    url = SITE + path
    ld = ""
    if schema:
        ld = '<script type="application/ld+json">%s</script>\n' % json.dumps({"@context": "https://schema.org", "@graph": schema}, separators=(",", ":"))
    hero = ('<link rel="preload" as="image" type="image/webp" imagesrcset="/assets/img/breakfast-room-800.webp 800w, /assets/img/breakfast-room-1400.webp 1400w, /assets/img/breakfast-room-2000.webp 2000w" imagesizes="100vw" fetchpriority="high">\n' if preload_hero else "")
    return f"""<!doctype html>
<html lang="en">
<head>
{ga()}<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
{'<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'}
<meta name="theme-color" content="#8F1717">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Networking Austin members at the Thursday morning breakfast at Chez Zee in Austin">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{SITE}{image}">
<link rel="icon" type="image/png" sizes="64x64" href="/assets/favicon.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/fraunces-500-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter-400-600.woff2" as="font" type="font/woff2" crossorigin>
{hero}<link rel="stylesheet" href="/css/styles.css?v={V}">
{ld}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""

def header(active):
    items = []
    for href, label in NAV:
        ext = href.startswith("http")
        cur = ' aria-current="page"' if href == active else ""
        rel = ' rel="noopener"' if ext else ""
        items.append(f'<li><a href="{href}"{cur}{rel}>{label}</a></li>')
    return f"""<header class="site-header">
  <div class="wrap nav">
    <a class="brand" href="/" aria-label="Networking Austin home"><img src="/assets/img/logo-120.png" width="377" height="120" alt="Networking Austin"></a>
    <ul class="nav-links" id="nav-links">{''.join(items)}</ul>
    <div class="nav-cta">
      <a class="btn btn-primary btn-sm" href="/be-a-guest/"><span class="lbl-lg">Visit a Breakfast</span><span class="lbl-sm">Visit</span></a>
      <button class="nav-toggle" aria-controls="nav-links" aria-expanded="false" aria-label="Menu"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
    </div>
  </div>
</header>
"""

FOOTER = f"""<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <img src="/assets/img/logo-light-120.png" width="377" height="120" alt="Networking Austin" loading="lazy">
        <p>Relationship-based business networking in Austin since 1988. People before business.</p>
      </div>
      <div>
        <h4>Meet us</h4>
        <ul>
          <li>Thursdays, 7:00–8:30 am</li>
          <li><a href="https://maps.google.com/?q=Chez+Zee+American+Bistro+5406+Balcones+Dr+Austin+TX+78731" rel="noopener">Chez Zee American Bistro<br>5406 Balcones Dr, Austin, TX 78731</a></li>
        </ul>
      </div>
      <div>
        <h4>Get involved</h4>
        <ul>
          <li><a href="/be-a-guest/">Be a guest</a></li>
          <li><a href="/join/">Apply for membership</a></li>
          <li><a href="/start-a-group/">Start your own group</a></li>
          <li><a href="{DIRECTORY}" rel="noopener">Member directory</a></li>
          <li><a href="/blog/">Networking blog</a></li>
        </ul>
      </div>
      <div>
        <h4>Contact</h4>
        <ul>
          <li><a href="tel:+1{PHONE.replace('-', '')}">{PHONE}</a></li>
          <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
          <li><a href="{EVENTBRITE}" rel="noopener">Eventbrite</a></li>
          <li><a href="/#contact">Send a message</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-bottom">
      <span>© <span data-year>{date.today().year}</span> Networking Austin. All rights reserved.</span>
      <span>Austin, Texas</span>
    </div>
  </div>
</footer>
<script src="/js/config.js?v={V}"></script>
<script src="/js/events.js?v={V}"></script>
<script src="/js/main.js?v={V}"></script>
</body>
</html>
"""

def render(body):
    body = re.sub(r"\{\{icon:(\w+)\}\}", lambda m: ICONS[m.group(1)], body)
    return (body.replace("{{PHONE}}", PHONE).replace("{{TEL}}", "+1" + PHONE.replace("-", ""))
                .replace("{{EMAIL}}", EMAIL).replace("{{DIRECTORY}}", DIRECTORY).replace("{{EVENTBRITE}}", EVENTBRITE))

def write(path, content):
    out = os.path.join(ROOT, path.strip("/"), "index.html") if path.endswith("/") and path != "/" else os.path.join(ROOT, "index.html" if path == "/" else path.strip("/"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f: f.write(content)

def page(src, path, title, desc, active, schema, **kw):
    body = render(open(os.path.join(ROOT, "pages", src)).read())
    for key, val in kw.get("slots", {}).items(): body = body.replace("{{%s}}" % key, val)
    write(path, head(title, desc, path, schema, preload_hero=kw.get("hero", False)) + header(active) + '<main id="main">\n' + body + "\n</main>\n" + FOOTER)

# ---------- Blog ----------
posts = json.load(open(os.path.join(ROOT, "data", "posts.json")))
BLOG_IMGS = set(os.listdir(os.path.join(ROOT, "assets", "blog")))
IMG_SIZES = json.load(open(os.path.join(ROOT, "data", "blog-image-sizes.json")))

def webp(name):
    if not name: return None
    w = os.path.splitext(name)[0] + ".webp"
    return w if w in BLOG_IMGS else None

def clean_post(p):
    body = p["html"]
    def img(m):
        tag = m.group(0); src = re.search(r'src="([^"]+)"', tag)
        w = webp(p["images"].get(src.group(1))) if src else None
        if not w: return ""
        alt = re.search(r'alt="([^"]*)"', tag); alt = alt.group(1) if alt and alt.group(1) else p["title"]
        iw, ih = IMG_SIZES.get(w, (1200, 800))
        return f'<img src="/assets/blog/{w}" alt="{alt}" width="{iw}" height="{ih}" loading="lazy" decoding="async">'
    body = re.sub(r"<noscript>.*?</noscript>", "", body, flags=re.S)
    body = re.sub(r'\s(style|srcset|sizes|width|height|id)="[^"]*"', "", body)
    body = re.sub(r"<img\b[^>]*>", img, body)
    body = re.sub(r"<(/?)h1\b", r"<\1h2", body)
    body = re.sub(r"<p>\s*(&nbsp;)?\s*</p>", "", body)
    body = re.sub(r"<a\b[^>]*>\s*</a>", "", body)
    body = body.replace("http://networkingaustin.com", SITE).replace("https://networkingaustin.com/apply-now/", "/join/").replace("https://networkingaustin.com/guest/", "/be-a-guest/")
    return body

def fmt_date(iso):
    return date.fromisoformat(iso).strftime("%B %-d, %Y")

def post_card(p, lazy=True):
    w = webp(p.get("featured"))
    thumb = f'<img src="/assets/blog/{w}" alt="" width="640" height="360" loading="lazy" decoding="async">' if w else ""
    ex = html.escape((p["excerpt"].replace(" […]", "…").replace("Read more…", "").strip())[:150])
    return f'<a class="post-card" href="/{p["slug"]}/"><div class="thumb">{thumb}</div><div class="body"><span class="post-meta">{fmt_date(p["date"])}</span><h3>{html.escape(p["title"])}</h3><p>{ex}</p></div></a>'

def build_blog():
    per = 12
    pages_n = (len(posts) + per - 1) // per
    for i in range(pages_n):
        chunk = posts[i * per:(i + 1) * per]
        path = "/blog/" if i == 0 else f"/blog/page/{i + 1}/"
        pager = "".join(f'<span aria-current="page">{n + 1}</span>' if n == i else f'<a href="{"/blog/" if n == 0 else f"/blog/page/{n + 1}/"}">{n + 1}</a>' for n in range(pages_n))
        body = f"""<section class="page-hero"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / Blog</nav>
<span class="eyebrow">Networking &amp; business</span><h1>The Networking Austin Blog</h1>
<p class="lede">Tips for entrepreneurs and business owners on building real relationships and better referrals in Austin.</p></div></section>
<section><div class="wrap"><div class="posts">{''.join(post_card(p) for p in chunk)}</div>
<nav class="pager" aria-label="Blog pages">{pager}</nav></div></section>"""
        title = "Networking Blog | Networking Austin" + ("" if i == 0 else f" (Page {i + 1})")
        schema = [WEBSITE, ORG, crumbs([("Home", "/"), ("Blog", "/blog/")])]
        write(path, head(title, "Networking tips for Austin entrepreneurs and business owners: building relationships, earning referrals and growing your business.", path, schema) + header("/blog/") + '<main id="main">\n' + body + "\n</main>\n" + FOOTER)
    for p in posts:
        path = f"/{p['slug']}/"
        desc = re.sub(r"\s+", " ", p["excerpt"].replace(" […]", "").replace("Read more…", "")).strip()
        desc = (desc[:152] + "…") if len(desc) > 155 else desc or p["title"]
        title = p["title"] if len(p["title"]) <= 44 else p["title"][:58].rsplit(" ", 1)[0] + "…"
        title = title + " | Networking Austin" if len(title) <= 40 else title
        w = webp(p.get("featured"))
        art = {"@type": "BlogPosting", "headline": p["title"][:110], "datePublished": p["date"], "dateModified": p["modified"],
               "author": {"@type": "Organization", "name": NAME}, "publisher": {"@id": SITE + "/#org"},
               "mainEntityOfPage": SITE + path, "image": SITE + ("/assets/blog/" + w if w else "/assets/og-image.jpg")}
        schema = [ORG, art, crumbs([("Home", "/"), ("Blog", "/blog/"), (p["title"], path)])]
        body = f"""<section class="page-hero"><div class="wrap narrow" style="margin:0 auto"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/blog/">Blog</a></nav>
<span class="post-meta">{fmt_date(p['date'])}</span><h1 style="font-size:clamp(2rem,4.2vw,3.2rem)">{html.escape(p['title'])}</h1></div></section>
<section style="padding-top:48px"><div class="wrap"><article class="article">{clean_post(p)}
<aside class="article-cta"><h3>See it in person</h3><p>Networking Austin meets every Thursday, 7:00–8:30 am at Chez Zee. Guests are always welcome.</p><div class="btn-row"><a class="btn btn-primary" href="/be-a-guest/">Be our guest</a><a class="btn btn-ghost" href="/blog/">More articles</a></div></aside>
</article></div></section>"""
        write(path, head(title, desc, path, schema, og_type="article", image=("/assets/blog/" + w if w else "/assets/og-image.jpg")) + header("/blog/") + '<main id="main">\n' + body + "\n</main>\n" + FOOTER)

# ---------- Redirect stubs for old WordPress URLs ----------
REDIRECTS = {
 "/apply-now/": "/join/", "/guest/": "/be-a-guest/", "/our-members/": DIRECTORY,
 "/shop/": "/", "/cart/": "/", "/checkout/": "/join/", "/my-account/": "/", "/sample-page/": "/", "/a-blog/": "/blog/",
 "/category/austin-news-events/": "/blog/", "/category/beginning-tips/": "/blog/", "/category/being-open-minded-in-networking/": "/blog/",
 "/category/entertainement/": "/blog/", "/category/helpful-tips/": "/blog/", "/category/networking-austin/": "/blog/",
 "/category/networking-technology/": "/blog/", "/category/small-business-tips/": "/blog/", "/category/small-business-tips-2/": "/blog/",
 "/category/start-networking/": "/blog/", "/category/uncategorized/": "/blog/", "/author/admin/": "/blog/", "/feed/": "/blog/",
}
def build_redirects():
    for old, new in REDIRECTS.items():
        tgt = new if new.startswith("http") else SITE + new
        write(old, f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Moved | {NAME}</title><meta name="robots" content="noindex"><link rel="canonical" href="{tgt}"><meta http-equiv="refresh" content="0; url={new}"></head><body><p>This page has moved to <a href="{new}">{tgt}</a>.</p></body></html>\n')

# ---------- Sitemap ----------
def build_sitemap(paths):
    rows = "".join(f"<url><loc>{SITE}{p}</loc><lastmod>{m}</lastmod></url>\n" for p, m in paths)
    open(os.path.join(ROOT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + rows + "</urlset>\n")

# ---------- Pages ----------
def main():
    latest = '<div class="posts scroll">' + "".join(post_card(p) for p in posts[:3]) + "</div>"
    page("home.html", "/", "Networking Austin | Business Networking Group in Austin, TX",
         "Austin's relationship-first business networking group since 1988. Meet every Thursday at 7am at Chez Zee, build trust, and trade real referrals. Guests welcome.",
         "/", [WEBSITE, ORG, EVENT, faq_schema(FAQ_HOME)], hero=True, slots={"FAQ": faq_html(FAQ_HOME), "LATEST_POSTS": latest})
    page("guest.html", "/be-a-guest/", "Be Our Guest | Networking Austin Thursday Breakfast",
         "Visit Networking Austin as a guest: Thursdays 7:00–8:30am at Chez Zee, 5406 Balcones Dr. Meet Austin professionals over breakfast. Reserve your seat.",
         "/be-a-guest/", [ORG, EVENT, crumbs([("Home", "/"), ("Be a Guest", "/be-a-guest/")]), faq_schema(FAQ_GUEST)], slots={"FAQ": faq_html(FAQ_GUEST)})
    page("join.html", "/join/", "Join Networking Austin | Membership Application",
         "Apply for membership in Networking Austin, Austin's relationship-based referral group. Complete the application, sign the agreement and pay securely online.",
         "/join/", [ORG, crumbs([("Home", "/"), ("Join", "/join/")]), faq_schema(FAQ_JOIN)], slots={"FAQ": faq_html(FAQ_JOIN)})
    page("welcome.html", "/join/welcome/", "Welcome to Networking Austin",
         "Thanks for joining Networking Austin. Here's what happens next.", "/join/", [ORG])
    page("start-a-group.html", "/start-a-group/", "Start Your Own Networking Group | Networking Austin",
         "Bring Networking Austin's relationship-first breakfast format to your part of town or your industry. Tell us about the group you want to open.",
         "/start-a-group/", [ORG, crumbs([("Home", "/"), ("Start Your Own Group", "/start-a-group/")]),
          {"@type": "Service", "name": "Start your own Networking Austin group", "provider": {"@id": SITE + "/#org"}, "areaServed": "Austin, Texas", "url": SITE + "/start-a-group/"}])
    # 404
    body = render(open(os.path.join(ROOT, "pages", "404.html")).read())
    open(os.path.join(ROOT, "404.html"), "w").write(head("Page not found | Networking Austin", "That page isn't here. Find the Thursday breakfast, apply to join, or read the blog.", "/404.html", noindex=True) + header("") + '<main id="main">\n' + body + "\n</main>\n" + FOOTER)
    build_blog()
    build_redirects()
    sm = [("/", TODAY), ("/be-a-guest/", TODAY), ("/join/", TODAY), ("/start-a-group/", TODAY), ("/blog/", TODAY)]
    sm += [(f"/blog/page/{n}/", TODAY) for n in range(2, (len(posts) + 11) // 12 + 1)]
    sm += [(f"/{p['slug']}/", p["modified"]) for p in posts]
    build_sitemap(sm)
    print("Built %d pages + %d posts + %d redirects" % (6, len(posts), len(REDIRECTS)))

if __name__ == "__main__":
    main()
