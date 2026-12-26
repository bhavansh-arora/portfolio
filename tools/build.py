#!/usr/bin/env python3
"""Static site generator for codebunny.net.

    python3 tools/build.py      -> writes HTML, sitemap.xml, robots.txt etc. into ./public

No dependencies. Copy lives in tools/content.py and project data in tools/projects.json.
"""
import math
import re
import datetime
import html
import json
import os
import shutil
from urllib.parse import quote

from blog import CATEGORIES as BCATS, load_articles, render as render_md, inline as inline_md, plain as plain_md
from content import (CATS, HOME_FAQ, INDUSTRIES, PROCESS, SERVICES, SITE,
                     TEMPLATES, TESTIMONIALS)

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "..", "public")
PROJECTS = json.load(open(os.path.join(ROOT, "projects.json")))
P = {p["slug"]: p for p in PROJECTS}
BASE = SITE["base"]
TODAY = datetime.date.today().isoformat()
VERSION = datetime.datetime.now().strftime("%Y%m%d%H%M")
WA = f"https://wa.me/{SITE['whatsapp']}?text={quote(SITE['whatsapp_text'])}"
CLIENT_SITES = [p for p in PROJECTS if p["cat"] != "templates"]
SITEMAP = []
LASTMOD = {}
THEME_COLOR = {"heritage": "#0b1628", "bordeaux": "#1e0b12", "forest": "#0c1a15", "brand": "#ffffff", "dark": "#14100d"}.get(SITE.get("theme", "heritage"), "#0b1628")
COLOR_SCHEME = "light" if SITE.get("theme") == "brand" else "dark"
SVC_BLOG = {"website-design": ["strategy", "design"], "seo": ["seo"], "website-redesign": ["design", "strategy"], "ecommerce": ["tech"], "mobile-app-development": ["tech"], "software-development": ["tech"]}
IND_BLOG = {"coaches": "coaches", "photographers": "photographers", "solar": "solar", "local-business": "local"}
# Articles dated in the future stay out of every page, feed and sitemap until that day (UTC).
# .github/workflows/publish-scheduled.yml rebuilds and deploys each morning when one comes due.
ALL_ARTICLES = load_articles()
TODAY_UTC = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
ARTICLES = [a for a in ALL_ARTICLES if a["date"] <= TODAY_UTC]
# Industry pages with a future `date` stay out of the site until that day (UTC), like articles.
INDUSTRIES = [i for i in INDUSTRIES if i.get("date", "0000") <= TODAY_UTC]
# Links to pages that aren't published yet are turned into plain text, so no live page points at a 404.
UNPUBLISHED = {f"/blog/{a['slug']}/" for a in ALL_ARTICLES if a["date"] > TODAY_UTC}
from content import INDUSTRIES as _ALL_INDUSTRIES
UNPUBLISHED |= {f"/industries/{i['slug']}/" for i in _ALL_INDUSTRIES if i.get("date", "0000") > TODAY_UTC}

esc = html.escape


def strip(s):
    """Remove simple inline tags for plain-text contexts (meta, JSON-LD)."""
    import re
    return re.sub(r"<[^>]+>", "", s)


# --------------------------------------------------------------------------- icons
ICONS = {
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "ext": '<path d="M7 17L17 7M8 7h9v9"/>',
    "check": '<path d="M20 6L9 17l-5-5"/>',
    "layout": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18M9 20V9"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>',
    "refresh": '<path d="M21 12a9 9 0 0 1-15.4 6.4L3 16M3 12a9 9 0 0 1 15.4-6.4L21 8M21 3v5h-5M3 21v-5h5"/>',
    "cart": '<circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M2 3h3l2.7 12.4a2 2 0 0 0 2 1.6h8.6a2 2 0 0 0 2-1.5L22 8H6"/>',
    "phone": '<rect x="6" y="2" width="12" height="20" rx="3"/><path d="M11 18h2"/>',
    "cpu": '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "spark": '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    "zap": '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "chat": '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>',
}
WA_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.5 14.4c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.4-.5c.2-.2.2-.3.3-.5.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.2-.7.2-1.3.2-1.4-.1-.1-.3-.2-.6-.3zM12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.6 0-3.1-.4-4.4-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2z"/></svg>'


def icon(name, cls=""):
    return f'<svg class="{cls}" width="1em" height="1em" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'


ARROW = f'<span class="arrow">{icon("arrow")}</span>'


# --------------------------------------------------------------------------- schema
ORG_ID = BASE + "/#org"


def org_graph():
    return [
        {
            "@type": "Organization", "@id": ORG_ID, "name": SITE["name"], "alternateName": ["CodeBunny", "Code Bunny Studio"], "url": BASE + "/",
            "logo": {"@type": "ImageObject", "url": BASE + "/icon-512.png", "width": 512, "height": 512},
            "image": BASE + "/assets/img/og/og-default.jpg",
            "email": SITE["email"],
            "sameAs": [SITE["linkedin"], SITE["instagram"], SITE["youtube"], SITE["x"], "https://dev.to/bhavansharora", "https://codebunny.hashnode.dev/", "https://www.designrush.com/agency/profile/codebunny", "https://www.sortlist.com/agency/codebunny"],
            "description": "Code Bunny is a web design and development studio building fast, SEO-ready websites, mobile apps and custom software for small businesses worldwide.",
            "slogan": "Websites that win you clients.",
            "founder": {"@type": "Person", "@id": BASE + "/about/#founder", "name": SITE["founder"], "jobTitle": "Web Designer & Founder", "sameAs": [SITE["x"], "https://dev.to/bhavansharora", "https://hashnode.com/@bhavansharora"]},
            "areaServed": [{"@type": "Country", "name": c} for c in SITE["countries"]],
            "knowsAbout": ["Web design", "Web development", "Search engine optimization", "Mobile app development", "E-commerce", "AI chatbots", "React", "Next.js", "Node.js"],
            "contactPoint": [{"@type": "ContactPoint", "contactType": "sales", "email": SITE["email"], "telephone": "+" + SITE["whatsapp"], "availableLanguage": ["English", "Hindi"]}],
            "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "@id": f"{BASE}/services/{s['slug']}/#service", "name": s["name"]}} for s in SERVICES],
        },
        {"@type": "WebSite", "@id": BASE + "/#website", "url": BASE + "/", "name": SITE["name"], "alternateName": "CodeBunny", "publisher": {"@id": ORG_ID}, "inLanguage": "en"},
    ]


def crumbs_schema(trail):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(trail)]}


def faq_schema(faqs):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in faqs]}


# --------------------------------------------------------------------------- layout
NAV = [("Work", "/work/"), ("Services", "/services/"), ("Industries", "/industries/"), ("Templates", "/templates/"), ("Blog", "/blog/"), ("About", "/about/"), ("Contact", "/contact/")]


def head(*, path, title, desc, schema, og_image="og-default.jpg", noindex=False, preload_img=None, og_type="website", extra_meta="", og_title=None):
    url = BASE + path
    full_title = title if ("Code Bunny" in title or len(title) > 47) else f"{title} | Code Bunny"
    graph = {"@context": "https://schema.org", "@graph": org_graph() + [
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": strip(full_title), "description": desc, "isPartOf": {"@id": BASE + "/#website"}, "about": {"@id": ORG_ID}, "inLanguage": "en", "dateModified": TODAY}
    ] + schema}
    if not noindex:
        SITEMAP.append(path)
    pre = f'<link rel="preload" as="image" href="{preload_img}" fetchpriority="high">' if preload_img else ""
    home = "true" if path == "/" else "false"
    theme_js = ('<script>(function(h){try{var t=localStorage.getItem("cb-theme");if(t!=="light"&&t!=="dark")t=matchMedia("(prefers-color-scheme: light)").matches?"light":"dark";'
                'var L=t==="light";h.setAttribute("data-theme",L?"brand":"dark");h.style.background=L?"#ffffff":"#0b0a09";h.style.colorScheme=L?"light":"dark";'
                'var m=document.querySelector(\'meta[name="theme-color"]\');if(m)m.content=L?"#ffffff":"#14100d"}catch(e){}})(document.documentElement)</script>')
    boot = ('<script>(function(h){h.className=h.className.replace("no-js","js");try{var rm=matchMedia("(prefers-reduced-motion: reduce)").matches,ss=sessionStorage,pt=ss.getItem("cbpt");'
            'if(pt!==null){ss.removeItem("cbpt");if(!rm){h.classList.add("pt-in");h.setAttribute("data-pt",pt);h.style.setProperty("--ptl",\'"\'+pt.replace(/["\\\\]/g,"")+\'"\')}}'
            'else{var n=performance.getEntriesByType&&performance.getEntriesByType("navigation")[0];if(!rm&&!(n&&n.type==="back_forward")&&(' + home + '||!ss.getItem("cbv"))&&matchMedia("(min-width: 768px)").matches)h.classList.add("is-loading","ld")}'
            '}catch(e){}})(document.documentElement)</script>')
    return f"""<!doctype html>
<html lang="en" class="no-js" data-theme="{SITE.get('theme', 'heritage')}" style="background:#0b0a09">
<head>
<meta charset="utf-8">
<meta name="theme-color" content="{THEME_COLOR}">
{theme_js}
{boot}
<!-- Google tag (gtag.js), fetched after the page has loaded so it doesn't slow the first paint.
     Events sent before then wait in dataLayer and are delivered when it arrives. -->
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', '{GA_ID}');
  (function(w,d){{function go(){{var s=d.createElement("script");s.async=true;s.src="https://www.googletagmanager.com/gtag/js?id={GA_ID}";d.head.appendChild(s)}}
  function later(){{setTimeout(function(){{w.requestIdleCallback?requestIdleCallback(go,{{timeout:2500}}):go()}},800)}}
  if(d.readyState==="complete")later();else w.addEventListener("load",later)}})(window,document);
</script>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{url}">
<link rel="alternate" hreflang="x-default" href="{url}">
<meta name="robots" content="{'noindex, follow' if noindex else 'index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1'}">
<meta name="author" content="{SITE['founder']}">
<meta name="color-scheme" content="dark light">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Code Bunny">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{esc(og_title or full_title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/assets/img/og/{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:alt" content="{esc(og_title or full_title)}">
<meta name="twitter:image:alt" content="{esc(og_title or full_title)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(og_title or full_title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{BASE}/assets/img/og/{og_image}">
<link rel="icon" href="/favicon.ico?v=2" sizes="48x48">
<link rel="icon" href="/favicon-96.png?v=2" type="image/png" sizes="96x96">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=2">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/img/brand/bunny.webp" as="image">
<link rel="preload" href="/assets/img/brand/wordmark.webp" as="image">
<link rel="preload" href="/assets/fonts/instrument-serif.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/instrument-serif-italic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/geist-latin.woff2" as="font" type="font/woff2" crossorigin>
{pre}
<link rel="stylesheet" href="/assets/css/site.css?v={VERSION}">
<link rel="alternate" type="application/rss+xml" title="Code Bunny Blog" href="{BASE}/blog/feed.xml">
{extra_meta}
<script type="application/ld+json">{json.dumps(graph, ensure_ascii=False, separators=(",", ":"))}</script>
</head>
<body>
<div class="loader" aria-hidden="true"><span class="ld-orange"></span><span class="ld-black"></span>
  <div class="ld-stage">
    <div class="ld-lock"><span class="ld-bwrap"><svg class="ld-ring" viewBox="0 0 120 120"><defs><linearGradient id="ldg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffc27a"/><stop offset=".5" stop-color="#f29228"/><stop offset="1" stop-color="#ff6a1a"/></linearGradient></defs><circle cx="60" cy="60" r="56" class="t"/><circle cx="60" cy="60" r="56" class="p"/></svg><img class="ld-bunny" src="/assets/img/brand/bunny.webp" alt="Code Bunny logo" width="78" height="78"></span><span class="ld-wclip"><img class="ld-word" src="/assets/img/brand/wordmark.webp" alt="Code Bunny" width="281" height="52"></span></div>
    <div class="ld-tag"><span>Web design</span><i></i><span>Development</span><i></i><span>SEO</span></div>
  </div>
  <div class="ld-pct"><span></span></div>
</div>
<div class="pt" aria-hidden="true"><span class="pt-o"></span><span class="pt-k"></span><div class="pt-mark"><img src="/assets/img/brand/bunny.webp" alt="Code Bunny logo" width="56" height="56"><span class="pt-label"></span></div></div>
<a class="skip" href="#main">Skip to content</a>
"""


def nav(active):
    links = "".join(f'<a href="{u}"{" aria-current=\"page\"" if active == u else ""}>{n}</a>' for n, u in NAV)
    big = "".join(f'<a class="big" href="{u}">{n}<span>0{i+1}</span></a>' for i, (n, u) in enumerate(NAV))
    return f"""<header class="nav" role="banner">
  <div class="wrap nav-inner">
    <a href="/" class="brand" aria-label="Code Bunny home">
      <img class="bunny" src="/assets/img/brand/bunny.webp" alt="Code Bunny logo" width="34" height="34">
      <img class="wordmark" src="/assets/img/brand/wordmark.webp" alt="Code Bunny" width="118" height="22">
    </a>
    <nav class="nav-links" aria-label="Main">{links}</nav>
    <div class="nav-cta">
      <a class="nav-wa" href="{WA}" target="_blank" rel="noopener" aria-label="Chat on WhatsApp"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 11.9 11.9 0 0 0 4.6 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2l-.4-.2Z"/></svg></a>
      <button class="nav-theme" type="button" aria-label="Switch to light mode" title="Switch to light mode"><svg class="i-sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg><svg class="i-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.6A8.3 8.3 0 0 1 9.4 4a8.3 8.3 0 1 0 10.6 10.6Z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg></button>
      <a class="nav-go" href="/free-website-preview/"><span>Free preview</span><i aria-hidden="true">{icon('arrow')}</i></a>
      <button class="burger" aria-label="Open menu" aria-expanded="false" aria-controls="drawer"><span></span><span></span></button>
    </div>
  </div>
</header>
<div class="drawer" id="drawer" aria-hidden="true">
  {big}
  <a class="btn btn-block" href="/free-website-preview/">Get a free website preview {ARROW}</a>
  <div class="drawer-meta"><a href="mailto:{SITE['email']}">{SITE['email']}</a><a href="{WA}" target="_blank" rel="noopener">WhatsApp +{SITE['whatsapp'][:2]} {SITE['whatsapp'][2:]}</a></div>
</div>
"""


def footer():
    svc = "".join(f'<li><a href="/services/{s["slug"]}/">{s["name"]}</a></li>' for s in SERVICES)
    ind = "".join(f'<li><a href="/industries/{i["slug"]}/">{i["name"]}</a></li>' for i in INDUSTRIES if not i.get("more"))
    return f"""<footer class="footer tone-dark" role="contentinfo">
  <div class="wrap">
    <div class="foot-top">
      <div>
        <h2>Let's make your website <em>your best hire.</em></h2>
        <div class="hero-actions"><a class="btn" href="/free-website-preview/">Get a free preview {ARROW}</a></div>
      </div>
      <div class="foot-col"><h3>Services</h3><ul>{svc}</ul></div>
      <div class="foot-col"><h3>Industries</h3><ul>{ind}<li><a href="/industries/">All industries</a></li><li><a href="/showit-squarespace-alternative/">Showit &amp; Squarespace alternative</a></li><li><a href="/templates/">Ready-made sites</a></li></ul></div>
      <div class="foot-col"><h3>Studio</h3><ul>
        <li><a href="/work/">Our work</a></li><li><a href="/pricing/">Pricing</a></li><li><a href="/website-cost-calculator/">Cost calculator</a></li><li><a href="/website-checker/">Website checker</a></li><li><a href="/blog/">Blog &amp; guides</a></li><li><a href="/blog/" data-nl-open>Newsletter</a></li><li><a href="/about/">About</a></li><li><a href="/contact/">Contact</a></li>
        <li><a href="mailto:{SITE['email']}">{SITE['email']}</a></li>
        <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp</a></li>
        <li><a href="{SITE['linkedin']}" target="_blank" rel="noopener me">LinkedIn</a></li>
        <li><a href="{SITE['instagram']}" target="_blank" rel="noopener me">Instagram</a></li>
        <li><a href="{SITE['youtube']}" target="_blank" rel="noopener me">YouTube</a></li>
        <li><a href="{SITE['x']}" target="_blank" rel="noopener me">X (Twitter)</a></li>
      </ul></div>
    </div>
    <div class="foot-big" aria-hidden="true"><span class="fb-word">{"".join("<i class=\"fb-sp\">&nbsp;</i>" if c == " " else f"<i>{c}</i>" for c in "Code Bunny")}</span></div>
    <div class="foot-bottom">
      <span>© <span data-year>{datetime.date.today().year}</span> Code Bunny, a web design company founded by {SITE['founder']}.</span>
      <span><a href="/privacy/">Privacy</a> · <a href="/sitemap.xml">Sitemap</a></span>
    </div>
  </div>
</footer>
<a class="wa" href="{WA}" target="_blank" rel="noopener" aria-label="Chat with Code Bunny on WhatsApp">{WA_SVG}</a>
{newsletter_dialog()}
<script src="/assets/js/vendor/gsap.min.js" defer></script>
<script src="/assets/js/vendor/ScrollTrigger.min.js" defer></script>
<script src="/assets/js/vendor/SplitText.min.js" defer></script>
<script src="/assets/js/vendor/Flip.min.js" defer></script>
<script src="/assets/js/vendor/lenis.min.js" defer></script>
<script src="/assets/js/site.js?v={VERSION}" defer></script>
</body>
</html>
"""


def newsletter_dialog():
    """Newsletter sign-up popup on every page. Hidden until site.js opens it (once per visit, after
    real reading time, never on the enquiry pages). Sign-ups POST to /api/lead like the other forms;
    deploy/leads.py saves them to subscribers.csv on the server and emails each one to the inbox."""
    return f"""<div class="nl" id="newsletter" hidden>
  <div class="nl-scrim" data-nl-close></div>
  <div class="nl-card" role="dialog" aria-modal="true" aria-labelledby="nl-h" aria-describedby="nl-p">
    <button class="nl-x" type="button" data-nl-close aria-label="Close">×</button>
    <span class="eyebrow no-line">The Code Bunny newsletter</span>
    <h2 class="nl-h" id="nl-h">Get more enquiries <em>from your website.</em></h2>
    <p class="nl-p" id="nl-p">Short, practical guides for small business owners: what to fix, what to add and what it really costs. Free, straight to your inbox.</p>
    <form class="nl-form" data-nl-form action="/api/lead" method="POST" novalidate>
      <label class="sr-only" for="nl-email">Email address</label>
      <input id="nl-email" name="email" type="email" autocomplete="email" inputmode="email" required placeholder="you@yourbusiness.com">
      <input type="hidden" name="request" value="Newsletter sign-up">
      <input type="hidden" name="source" value="">
      <input class="hp" type="text" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true">
      <button class="btn" type="submit">Subscribe</button>
    </form>
    <p class="nl-small">We'll only use your email to send this newsletter. Unsubscribe anytime. <a href="/privacy/">Privacy</a></p>
    <div class="nl-status" role="status" aria-live="polite"></div>
  </div>
</div>"""


def page(path, body, **kw):
    active = kw.pop("active", None)
    doc = head(path=path, **kw) + nav(active) + '<main id="main">' + body + "</main>" + footer()
    if UNPUBLISHED:
        doc = re.sub(r'<a [^>]*href="(/(?:blog|industries)/[a-z0-9-]+/)"[^>]*>(.*?)</a>', lambda m: m.group(2) if m.group(1) in UNPUBLISHED else m.group(0), doc, flags=re.S)
    target = os.path.join(OUT, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(OUT, path.lstrip("/"))
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w") as f:
        f.write(doc)


# --------------------------------------------------------------------------- components
def img_srcset(slug, sizes="(max-width: 860px) 100vw, 50vw", eager=False, alt=""):
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return (f'<img class="desk" src="/assets/img/work/{slug}-1200.webp" srcset="/assets/img/work/{slug}-640.webp 640w, /assets/img/work/{slug}-1200.webp 1200w" '
            f'sizes="{sizes}" width="1200" height="750" alt="{esc(alt)}" {load}>')


def wcard(p, cls="", sizes="(max-width: 860px) 100vw, 50vw", phone=False, eager=False):
    ph = ""
    if phone and os.path.exists(os.path.join(OUT, "assets/img/work", p["slug"] + "-m.webp")):
        ph = f'<div class="phone" aria-hidden="true"><img src="/assets/img/work/{p["slug"]}-m.webp" width="420" height="909" alt="{esc(p['name'])} website on a mobile phone" loading="lazy"></div>'
    tags = "".join(f'<span class="tag">{esc(t)}</span>' for t in p["tags"])
    alt = f'{p["name"]} website homepage designed and built by Code Bunny'
    return f"""<a class="wcard {cls} rv" href="{p['url']}" target="_blank" rel="noopener" data-cat="{p['cat']}">
  <div class="media">{img_srcset(p['slug'], sizes, eager, alt)}{ph}<span class="visit">{esc(p['domain'])} {icon('ext')}</span></div>
  <div class="meta"><div><h3>{esc(p['name'])}</h3><p>{esc(p['blurb'])}</p><div class="tagrow">{tags}</div></div><span class="loc">{esc(p['location'])}</span></div>
</a>"""


def strip_unpublished_md(text):
    """Drop '(/blog/slug/)' references to pages that aren't published yet from markdown copies."""
    return re.sub(r" ?\((/(?:blog|industries)/[a-z0-9-]+/)\)", lambda m: "" if m.group(1) in UNPUBLISHED else m.group(0), text)


def stat_box(spec):
    """[[stats:FIGURE|what it means|source name|source url; ...]] -> a row of sourced figures."""
    cells = []
    for part in spec.split(";"):
        fig, label, src, url = [x.strip() for x in (part.split("|") + ["", "", ""])[:4]]
        link = f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(src)}</a>' if url else esc(src)
        cells.append(f'<div><b>{esc(fig)}</b><span>{inline_md(label)}</span><small>Source: {link}</small></div>')
    return f'<aside class="stat-box">{"".join(cells)}</aside>'


def faq_block(faqs, light=False, title="Questions, <em>answered.</em>", eyebrow="FAQ"):
    items = "".join(f'<details><summary>{esc(q)}<span class="pm" aria-hidden="true"></span></summary><div class="ans"><p>{a}</p></div></details>' for q, a in faqs)
    return f"""<section class="section{' light' if light else ''}" aria-labelledby="faq-h">
  <div class="wrap faq-wrap">
    <div class="rv"><span class="eyebrow">{eyebrow}</span><h2 class="h2" id="faq-h" style="margin-top:22px">{title}</h2>
      <div class="ask-card">
        <div class="ask-top"><img src="/assets/img/brand/bhavansh.webp" alt="Bhavansh Arora, founder of Code Bunny" width="64" height="64" loading="lazy"><div><b>Ask Bhavansh directly</b><span><i class="dot" aria-hidden="true"></i>Usually replies within a few hours</span></div></div>
        <p>Not sure where to start? Send a quick message. You'll talk to the person who actually builds your site, not a sales team.</p>
        <div class="ask-btns"><a class="btn btn-sm" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a><a class="link-arrow" href="/contact/">Or send a message {icon('arrow')}</a></div>
      </div></div>
    <div class="faq rv rv-d1">{items}</div>
  </div>
</section>"""


FAQ_COST_NOPRICE = (HOME_FAQ[1][0], HOME_FAQ[1][1].split(". ", 1)[1])


def cta_block(title="Want to see your new website <em>before you pay?</em>", lead=None, proof=True, href="/free-website-preview/", btn="Get my free preview", form=None, industry=""):
    proof_html = ('<div class="cta-proof rv rv-d3"><span class="stars" aria-hidden="true">&#9733;&#9733;&#9733;&#9733;&#9733;</span><span>&ldquo;I&#8217;m getting much better results from the site.&rdquo; <b>Daniel Reynolds, Dan Reynolds Photography</b></span></div>') if proof else ""
    lead = lead or f"Tell us about your business and we'll design a live homepage preview, free, usually {SITE['preview_turnaround']}. No card. No contract. No pressure."
    return f"""<section class="cta tone-dark" aria-labelledby="cta-h">
  <span class="cta-halo" aria-hidden="true"></span>
  <svg class="cta-orbit" viewBox="0 0 1000 1000" aria-hidden="true"><circle cx="500" cy="500" r="480"/><circle cx="500" cy="500" r="380"/><circle cx="500" cy="500" r="280"/><circle cx="500" cy="500" r="480" class="o-dot"/></svg>
  <div class="wrap">
    {seal(cls="cta-seal")}
    <h2 class="h1 rv" id="cta-h">{title}</h2>
    <p class="lead rv rv-d1">{lead}</p>
    {(f'<div class="qf-cta rv rv-d2">{quick_form(form, industry=industry)}<p class="qf-alt">Prefer to talk? <a href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a></p></div>') if form else f'<div class="hero-actions rv rv-d2"><a class="btn" href="{href}">{btn} {ARROW}</a><a class="btn btn-ghost" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a></div>'}
    <ul class="cta-trust rv rv-d3"><li>{icon('check')}Free homepage preview first</li><li>{icon('check')}No card or contract</li><li>{icon('check')}Fixed, written quote</li><li>{icon('check')}Reply within one business day</li><li>{icon('check')}You own everything</li></ul>
    {proof_html}
  </div>
</section>"""


class KW(str):
    """An eyebrow written as a keyword phrase; phero() puts it inside the H1."""


SVC_KW = {"website-design": "Custom website design services for small businesses", "seo": "SEO services for small businesses",
          "website-redesign": "Website redesign services", "ecommerce": "E-commerce &amp; booking website development",
          "mobile-app-development": "Mobile app development services", "software-development": "Custom software &amp; AI automation services"}


def phero(trail, eyebrow, h1, lead, actions="", art="", kw=False):
    """kw=True puts the eyebrow (written as a keyword phrase) inside the H1, so the H1 says what the
    page is about while the big slogan looks exactly as before."""
    kw = kw or isinstance(eyebrow, KW)
    cr = "".join(f'<li><a href="{u}">{esc(n)}</a></li>' if i < len(trail) - 1 else f'<li aria-current="page">{esc(n)}</li>' for i, (n, u) in enumerate(trail))
    copy = f"""<nav aria-label="Breadcrumb"><ol class="crumbs">{cr}</ol></nav>
    {f'<h1 class="h1 h1-kw"><span class="eyebrow fade-up">{eyebrow}</span><span class="h1-t">{h1}</span></h1>' if kw else f'<span class="eyebrow fade-up">{eyebrow}</span>{chr(10)}    <h1 class="h1" style="margin-top:24px">{h1}</h1>'}
    <p class="lead fade-up d2">{lead}</p>
    {f'<div class="hero-actions fade-up d3">{actions}</div>' if actions else ''}"""
    if art:
        return f"""<section class="phero has-art">
  <div class="hero-glow" aria-hidden="true"></div>
  <div class="wrap ph-grid">
    <div class="ph-copy">{copy}</div>
    {art}
  </div>
</section>"""
    return f"""<section class="phero">
  <div class="hero-glow" aria-hidden="true"></div>
  <div class="wrap">
    {copy}
  </div>
</section>"""


def ph_deck(frames, chips, live=True):
    """Hero composition: three browser frames fanned in 3D, plus floating glass chips.
    frames: [(img_src, domain)], chips: [(icon, bold, text)]."""
    fr = ""
    for i, fr_ in enumerate(frames[:3]):
        src, dom = fr_[0], fr_[1]
        alt = fr_[2] if len(fr_) > 2 else f"Screenshot of {dom}"
        badge = '<span class="ph-live"><i></i>Live</span>' if live and i == len(frames[:3]) - 1 else ""
        fr += (f'<figure class="ph-f ph-f{i + 1}"><div class="ph-bar"><i></i><i></i><i></i><span>{esc(dom)}</span></div>'
               f'<img src="{src}" width="640" height="400" alt="{esc(alt)}" {'fetchpriority="high"' if i == 0 else 'loading="eager" decoding="async"' if i == 2 else 'loading="lazy" decoding="async"'}>{badge}</figure>')
    ch = "".join(f'<div class="ph-chip ph-c{i + 1}"><span class="ic">{icon(a)}</span><span><b>{b}</b>{t}</span></div>' for i, (a, b, t) in enumerate(chips[:3]))
    return f"""<div class="ph-art" aria-hidden="true">
      <svg class="ph-rings" viewBox="0 0 600 600"><circle cx="300" cy="300" r="290"/><circle cx="300" cy="300" r="210"/><circle cx="300" cy="300" r="130"/><circle class="ph-orbit" cx="300" cy="300" r="290"/></svg>
      <div class="ph-deck">{fr}</div>{ch}
    </div>"""


def deck_blog(arts, chips):
    return ph_deck([(f"/assets/img/blog/{a['slug']}-640.webp", "codebunny.net/blog", diagram_alt(a)) for a in arts if has_diagram(a)], chips, live=False)


def contact_art():
    return f"""<div class="ph-art ph-art-contact">
      <svg class="ph-rings" viewBox="0 0 600 600" aria-hidden="true"><circle cx="300" cy="300" r="290"/><circle cx="300" cy="300" r="210"/><circle cx="300" cy="300" r="130"/><circle class="ph-orbit" cx="300" cy="300" r="290"/></svg>
      <div class="ph-card">
        <div class="ph-card-top"><img src="/assets/img/brand/bhavansh.webp" alt="Bhavansh Arora" width="72" height="72"><div><b>{SITE['founder']}</b><span>Founder &amp; lead developer</span></div></div>
        <a class="ph-row" href="{WA}" target="_blank" rel="noopener"><span class="ic">{icon('chat')}</span><span><b>WhatsApp</b>Fastest way to reach me</span>{icon('arrow')}</a>
        <a class="ph-row" href="mailto:{SITE['email']}"><span class="ic">{icon('mail')}</span><span><b>Email</b>{SITE['email']}</span>{icon('arrow')}</a>
        <a class="ph-row" href="#form"><span class="ic">{icon('spark')}</span><span><b>Free preview form</b>60 seconds, just below</span>{icon('arrow')}</a>
        <p class="ph-note"><i class="dot"></i>Usually replies within one business day</p>
      </div>
      <div class="ph-chip ph-c1" aria-hidden="true"><span class="ic">{icon('shield')}</span><span><b>No card</b>no contract</span></div>
    </div>"""


def deck_work(projs, chips):
    return ph_deck([(f"/assets/img/work/{p['slug']}-640.webp", p["domain"], f"{p['name']} website homepage, designed by Code Bunny") for p in projs], chips)


def checklist(items):
    return '<ul class="checklist">' + "".join(f"<li>{icon('check')}<span>{i}</span></li>" for i in items) + "</ul>"


def quotes_block():
    q = "".join(f"""<figure class="quote rv{' rv-d1' if i % 2 else ''}"><span class="stars" aria-label="5 out of 5 stars">★★★★★</span><blockquote>{esc(t['q'])}</blockquote>
  <figcaption><span class="av" aria-hidden="true">{''.join(w[0] for w in t['n'].split()[:2])}</span><span><b>{esc(t['n'])}</b><span>{esc(t['r'])}</span></span></figcaption></figure>""" for i, t in enumerate(TESTIMONIALS))
    return f"""<section class="section light" aria-labelledby="q-h">
  <div class="wrap">
    <div class="sec-head"><div class="rv"><span class="eyebrow">Kind words</span><h2 class="h2" id="q-h">Founders who needed it done <em>right, and fast.</em></h2></div>
    <p class="lead rv rv-d1">Direct access to the person building your site, clear communication and work that ships. That's the whole pitch.</p></div>
    <div class="quotes">{q}</div>
  </div>
</section>"""


def process_block(light=False):
    s = "".join(f'<li class="step rv rv-d{i}"><span class="kicker-num">0{i+1}</span><span class="when">{w}</span><h3>{n}</h3><p>{d}</p></li>' for i, (n, w, d) in enumerate(PROCESS))
    return f"""<section class="section{' light' if light else ''}" aria-labelledby="p-h">
  <div class="wrap">
    <div class="sec-head"><div class="rv"><span class="eyebrow">How it works</span><h2 class="h2" id="p-h">From first call to live site <em>in about two weeks.</em></h2></div>
    <p class="lead rv rv-d1">A tight, founder-led process. No account managers, no bloated handoffs, no surprises on the invoice.</p></div>
    <ol class="steps">{s}</ol>
  </div>
</section>"""


QF_INDUSTRY = {"coaches": "Coaching / consulting", "photographers": "Photography / videography", "solar": "Solar / energy", "local": "Local business"}


def quick_form(uid, industry="", cls=""):
    """The short free-preview form: name, email and phone only (Bhavansh, Dec 22). No price anywhere in or beside it."""
    ind = f'<input type="hidden" name="industry" value="{esc(industry)}">' if industry else ""
    return f"""<form class="qf{(' ' + cls) if cls else ''}" data-form action="/api/lead" method="POST" novalidate>
  <input type="hidden" name="request" value="Free website preview">{ind}
  <div class="qf-row">
    <div class="field"><label for="{uid}-name">Your name</label><input id="{uid}-name" name="name" autocomplete="name" required placeholder="Jane Smith"></div>
    <div class="field"><label for="{uid}-email">Email</label><input id="{uid}-email" name="email" type="email" autocomplete="email" required placeholder="jane@yourbusiness.com"></div>
    <div class="field"><label for="{uid}-phone">Phone / WhatsApp</label><input id="{uid}-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" required pattern="([^0-9]*[0-9]){{7,}}[^0-9]*" title="Please enter a phone or WhatsApp number, including country code" placeholder="+1 555 123 4567"></div>
  </div>
  <input type="hidden" name="source" value="">
  <input class="hp" type="text" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true">
  <div class="qf-foot"><button class="btn" type="submit">Yes, design mine {ARROW}</button><small>One email with your private link. If you don&#8217;t love it, that&#8217;s the end of it. <a href="/privacy/">Privacy</a></small></div>
  <div class="form-status" role="status" aria-live="polite"></div>
</form>"""


def preview_box(title, uid, industry="", lead=None):
    lead = lead or f"Leave your details and we&#8217;ll design a new homepage for your business on a live link, free. No call, no card. You&#8217;ll have it {SITE['preview_turnaround']}."
    return (f'<aside class="inline-cta tone-dark qf-box"><div><span class="eyebrow no-line">Free homepage preview</span><p class="ic-t">{title}</p><p>{lead}</p></div>'
            f'{quick_form(uid, industry=industry)}</aside>')


def preview_form(heading=True):
    ind_opts = "".join(f"<option>{esc(v)}</option>" for v in ["Coaching / consulting", "Photography / videography", "Solar / energy", "Salon / spa / beauty", "Health / medical / dental", "Finance / mortgage / legal", "Education / training", "Restaurant / food", "Trades / home services", "E-commerce / retail", "SaaS / startup", "Other"])
    svc_opts = "".join(f"<option>{esc(v)}</option>" for v in ["New website", "Website redesign", "SEO", "E-commerce / booking site", "Mobile app", "Custom software / AI chatbot", "Free website & SEO audit", "Buy a ready-made site", "Something else"])
    return f"""<form class="form-card" data-form action="/api/lead" method="POST" novalidate>
  {'<h2 class="h3" style="margin-bottom:8px">Tell us about your business</h2><p class="muted" style="margin-bottom:26px">Takes about 60 seconds. We reply personally.</p>' if heading else ''}
  <fieldset class="seg" style="border:0;margin:0 0 28px;min-width:0"><legend class="sr-only">What would you like?</legend>
    <label><input type="radio" name="request" value="Free website preview" checked><span><b>Free website preview</b><small>See your new homepage first</small></span></label>
    <label><input type="radio" name="request" value="Project enquiry"><span><b>Start a project</b><small>Quote, question or template</small></span></label>
  </fieldset>
  <div class="fgrid">
    <div class="field"><label for="f-name">Your name</label><input id="f-name" name="name" autocomplete="name" required placeholder="Jane Smith"></div>
    <div class="field"><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email" required placeholder="jane@yourbusiness.com"></div>
    <div class="field"><label for="f-business">Business name</label><input id="f-business" name="business" autocomplete="organization" required placeholder="Smith Studio"></div>
    <div class="field"><label for="f-site">Current website <span class="opt">(if any)</span></label><input id="f-site" name="current_website" type="text" inputmode="url" placeholder="yourbusiness.com"></div>
    <details class="more-fields full"><summary>Add phone, industry or notes <span class="opt">(optional)</span></summary><div class="fgrid">
      <div class="field"><label for="f-phone">Phone / WhatsApp <span class="opt">(optional)</span></label><input id="f-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" pattern="([^0-9]*[0-9]){{7,}}[^0-9]*" title="Please enter a phone or WhatsApp number, including country code" placeholder="+1 555 123 4567"></div>
      <div class="field"><label for="f-ind">Industry</label><select id="f-ind" name="industry">{ind_opts}</select></div>
      <div class="field full" data-project-only><label for="f-svc">What do you need?</label><select id="f-svc" name="service">{svc_opts}</select></div>
      <div class="field full"><label for="f-msg">Anything we should know? <span class="opt">(optional)</span></label><textarea id="f-msg" name="message" placeholder="Who are your ideal customers? Any sites you love? Colours, must-haves, deadlines…"></textarea></div>
    </div></details>
  </div>
  <input type="hidden" name="source" value="">
  <input class="hp" type="text" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true">
  <div class="form-foot"><small>By sending this you agree to be contacted about your request. We never share your details. <a href="/privacy/" style="text-decoration:underline">Privacy</a></small>
    <button class="btn" type="submit">Send request {ARROW}</button></div>
  <div class="form-status" role="status" aria-live="polite"></div>
</form>"""


def preview_aside():
    return f"""<aside>
  <div class="aside-card"><h3>What you get, <em class="serif-em">free</em></h3>{checklist(['A custom-designed homepage for your business', 'Hosted on a live, private link you can share', 'Mobile and desktop versions', 'Your logo, colours and real services', f'Delivered {SITE["preview_turnaround"]}', 'Zero obligation to continue'])}</div>
  <div class="aside-card"><h3>Prefer to talk?</h3>
    <a class="contact-line" href="mailto:{SITE['email']}"><span class="ic">{icon('mail')}</span><span><small>Email</small>{SITE['email']}</span></a>
    <a class="contact-line" href="{WA}" target="_blank" rel="noopener"><span class="ic">{WA_SVG}</span><span><small>WhatsApp</small>+{SITE['whatsapp'][:2]} {SITE['whatsapp'][2:7]} {SITE['whatsapp'][7:]}</span></a>
    <div class="contact-line"><span class="ic">{icon('clock')}</span><span><small>Response time</small>Usually within one business day</span></div>
  </div>
</aside>"""


def url_demo():
    demo = ["dan-reynolds-photography", "highfifteen", "ecohorizon", "aristafilms", "mdj-mortgages"]
    names = ["yourstudio", "yourcoaching", "yoursolar", "yourfilms", "yourbrand"]
    imgs = "".join(f'<img src="/assets/img/work/{s}-1200.webp" width="1200" height="750" alt="{esc(P[s]['name'])} homepage, an example of a Code Bunny website preview" loading="lazy"{" class=on" if i == 0 else ""}>' for i, s in enumerate(demo))
    return f"""<div class="url-demo tone-dark rv" data-url-demo='{json.dumps(names)}' aria-hidden="true">
  <span class="badge-free">Free preview</span>
  <div class="url-bar">{icon('lock', 'lock')}<span><span class="typed">yourstudio</span><span class="caret"></span><b>.codebunny.net</b></span></div>
  <div class="frame">{imgs}<span class="scan"></span></div>
  <div class="ud-toast"><span class="ok">{icon('check')}</span><span><b>Your preview is live</b><em class="ud-url">yourbrand.codebunny.net</em></span></div>
  <div class="ud-note"><b>3&ndash;5</b><span>business days<br>to your preview</span></div>
</div>"""


# --------------------------------------------------------------------------- pages
def ind_projects(ind):
    """Real client sites for an industry, and ready-made sample designs shown separately (never as clients)."""
    rel = [P[s] for s in ind["work"]] if "work" in ind else [p for p in PROJECTS if p["cat"] in ind["cats"]]
    return rel, [P[s] for s in ind.get("samples", [])]


def ind_card(ind, i=0):
    rel, samples = ind_projects(ind)
    n = len(rel)
    shot = P[ind["img"]]
    return (f'<a class="ind rv rv-d{i % 4}" href="/industries/{ind["slug"]}/">'
            f'<span class="ind-shot"><span class="chrome"><i></i><i></i><i></i><em>{esc(shot["domain"])}</em></span>'
            f'<img src="/assets/img/work/{ind["img"]}-640.webp" width="640" height="400" alt="{esc(shot["name"])} website by Code Bunny" loading="lazy"></span>'
            f'<span class="ind-body"><span class="count">{f"{n} live site{'s' if n != 1 else ''}" if n else f"{len(samples)} sample designs"}</span><h3>{ind["name"]}</h3><p>{ind["card"]}</p>'
            f'<span class="link-arrow">Explore {icon("arrow")}</span></span></a>')


def seal(text="Free website preview ✦ Designed before you pay ✦", href="/free-website-preview/", cls=""):
    """Rotating circular text badge."""
    return (f'<a class="seal {cls}" href="{href}" aria-label="Get a free website preview">'
            f'<svg viewBox="0 0 200 200" aria-hidden="true"><defs><path id="seal-c{cls}" d="M100,100 m-78,0 a78,78 0 1,1 156,0 a78,78 0 1,1 -156,0"/></defs>'
            f'<circle cx="100" cy="100" r="98" class="seal-bg"/><circle cx="100" cy="100" r="58" class="seal-in"/>'
            f'<text><textPath href="#seal-c{cls}" textLength="470" lengthAdjust="spacing">{text.upper()}</textPath></text></svg>'
            f'<span class="seal-arrow">{icon("arrow")}</span></a>')


def bento():
    thumbs = ["dan-reynolds-photography", "highfifteen", "ecohorizon", "aristafilms", "sunflow", "capturedbykatherine"]
    mosaic = "".join(f'<img src="/assets/img/work/{t}-640.webp" width="640" height="400" alt="{esc(P[t]['name'])} website designed by Code Bunny" loading="lazy">' for t in thumbs)
    bars = "".join(f'<i style="--h:{h}%;--d:{k * 60}ms"></i>' for k, h in enumerate([22, 30, 26, 41, 38, 52, 49, 63, 70, 66, 84, 100]))
    years = "".join(f'<li><b>{y}</b><span>{t}</span></li>' for y, t in [
        ("2021", "First client sites"), ("2023", "CustomBotify launches"), ("2025", "Thrill Lands"), ("2026", "Code Bunny studio")])
    countries = " &middot; ".join(SITE["countries"])
    return f"""<section class="section bento-sec" aria-labelledby="bn-h">
  <div class="wrap">
    <div class="sec-head"><div class="rv"><span class="eyebrow">The studio at a glance</span><h2 class="h2" id="bn-h">Small studio. <em>Serious output.</em></h2></div>
    <p class="lead rv rv-d1">Five years of shipping websites, apps and products for businesses on four continents, with one person accountable for every pixel.</p></div>
    <div class="bento">
      <article class="bx bx-globe rv">
        <div class="globe-wrap" aria-hidden="true"><canvas class="globe-c"></canvas></div>
        <div class="bx-txt"><b class="bx-num"><span data-count="{len(SITE['countries'])}">{len(SITE['countries'])}</span></b><h3>Countries, one studio</h3><p>{countries}</p></div>
      </article>
      <article class="bx bx-bars rv rv-d1">
        <div class="bx-txt"><b class="bx-num"><span data-count="{SITE['projects_delivered']}">{SITE['projects_delivered']}</span><sup>+</sup></b><h3>Projects delivered</h3><p>Websites, stores, apps and internal tools, from first sketch to launch.</p></div>
        <div class="bars" aria-hidden="true">{bars}</div>
      </article>
      <article class="bx bx-years rv rv-d2">
        <b class="bx-num"><span data-count="{SITE['years']}">{SITE['years']}</span><sup>yrs</sup></b><h3>Shipping real products</h3>
        <ol class="tl">{years}</ol>
      </article>
      <article class="bx bx-serp rv rv-d1">
        <div class="serp" aria-hidden="true">
          <div class="serp-q"><span class="g">G</span><span>wedding photographer chicago</span><i></i></div>
          <div class="serp-r"><span class="fav"></span><div><small>danreynoldsphotography.com</small><b>Dan Reynolds Photography | Chicago Wedding Photographer</b><p>Documentary wedding photography and film for couples who want their day to feel like a story&hellip;</p></div></div>
          <div class="serp-ai"><span>&#10022; AI overview</span><p>&hellip;photographers like <u>Dan Reynolds Photography</u> offer documentary-style coverage across Chicago and Peoria.</p></div>
        </div>
        <div class="bx-txt"><h3>Built to be found</h3><p>Schema, speed and content structured for Google and the AI answer engines.</p></div>
      </article>
      <article class="bx bx-mosaic rv rv-d2">
        <div class="mosaic" aria-hidden="true">{mosaic}</div>
        <div class="bx-txt"><b class="bx-num"><span data-count="{len(CLIENT_SITES)}">{len(CLIENT_SITES)}</span></b><h3>Live sites to explore</h3><a class="link-arrow" href="/work/">See them all {icon('arrow')}</a></div>
      </article>
    </div>
  </div>
</section>"""


def ribbons():
    words = ["Web design", "Development", "SEO", "AI search", "E-commerce", "Mobile apps", "Automation", "Free previews"]
    a = "".join(f"<span>{w}</span>" for w in words)
    b = "".join(f"<span>{w}</span>" for w in reversed(words))
    return f"""<div class="ribbons" aria-hidden="true">
  <div class="ribbon r-a"><div class="ribbon-track">{a}{a}{a}</div></div>
  <div class="ribbon r-b"><div class="ribbon-track">{b}{b}{b}</div></div>
</div>"""


def chat_block():
    """Real WhatsApp messages from Dan Reynolds (Dan Reynolds Photography), replayed as you scroll."""
    tick = '<svg class="ticks" viewBox="0 0 18 11" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M1 6l3.5 3.5L11 2M7 9.5L8 10.5 16.5 2"/></svg>'
    def out(text, t, mid="", react=""):
        r = '<span class="react" aria-label="reacted with a heart">❤️</span>' if react else ""
        return f'<div class="msg out{" has-react" if react else ""}"{f" id={chr(34)}{mid}{chr(34)}" if mid else ""}>{text}<span class="t">{t} {tick}</span>{r}</div>'
    def inc(text, t, extra="", attrs=""):
        return f'<div class="msg in {extra}"{attrs}>{text}<span class="t">{t}</span></div>'
    def quoted(text):
        return f'<span class="q"><b>Daniel Reynolds</b>{text}</span>'
    def day(label):
        return f'<div class="msg day" data-wait="1100">{label}</div>'
    launch = (inc("That is amazing!!", "7:23 PM")
              + inc("Thank you!", "7:23 PM", attrs=' data-wait="700"')
              + out("You&#8217;re very welcome Dan! Glad you like it.", "8:13 PM")
              + out("Is there anything else you&#8217;d like me to change or improve in the website?", "8:14 PM")
              + inc("I think the site looks great.", "8:14 PM", attrs=' data-wait="1500"')
              + inc("I got a lot of compliments on it", "8:14 PM", "star"))
    later = (day("Mon, 30 Nov")
             + out("Hey Dan,<br>How are you doing?", "10:05 PM")
             + inc("Really good! I&#8217;m getting much better results from the site", "10:06 PM", "star", attrs=' data-wait="1500"')
             + out(quoted("Really good! I&#8217;m getting much better results from the site") + "Glad to hear that", "10:06 PM"))

    def phone(msgs, clock, label):
        return f"""<figure class="phone-x" aria-label="WhatsApp conversation with Daniel Reynolds: {label}">
        <div class="screen">
          <span class="island" aria-hidden="true"></span>
          <div class="sbar" aria-hidden="true"><span>{clock}</span><span>5G &#9646;</span></div>
          <div class="chead"><span class="back" aria-hidden="true">&#8249;</span><span class="av" aria-hidden="true">DR</span><span><b>Daniel Reynolds</b><small class="status">online</small></span></div>
          <div class="chat" data-chat>{msgs}<div class="typing-b" aria-hidden="true"><i></i><i></i><i></i></div></div>
          <div class="cbar" aria-hidden="true"><i></i><span></span><i></i></div>
        </div>
        <div class="burst" aria-hidden="true"></div>
        <figcaption class="phone-cap">{label}</figcaption>
      </figure>"""
    chips = [("spark", "Built-in website editor"), ("layout", "Blog ready on launch day"), ("chat", "Direct WhatsApp support"), ("search", "SEO foundations included")]
    chip_html = "".join(f"<li>{icon(i)}{t}</li>" for i, t in chips)
    return f"""<section class="section chat-sec tone-dark" aria-labelledby="chat-h">
  <div class="wrap chat-grid">
    <div>
      <span class="eyebrow rv">Straight from WhatsApp</span>
      <h2 class="chat-quote" id="chat-h">&ldquo;I got a lot of <em>compliments</em> on it.&rdquo;</h2>
      <div class="chat-who rv"><span class="av" aria-hidden="true">DR</span><span><b>Daniel Reynolds</b><span>Dan Reynolds Photography · Chicago &amp; Peoria, Illinois</span></span></div>
      <p class="chat-follow rv">And when he checked in later: <em>&ldquo;I&#8217;m getting much better results from the site.&rdquo;</em></p>
      <p class="lead rv" style="margin-top:28px">A built-in editor and blog from day one, and a builder one WhatsApp message away. First came the compliments, then the results.</p>
      <ul class="feat-chips rv">{chip_html}</ul>
      <div class="hero-actions rv"><a class="btn" href="/free-website-preview/">Get a site like Dan's {ARROW}</a><a class="btn btn-ghost" href="https://www.danreynoldsphotography.com/" target="_blank" rel="noopener">Visit his site ↗</a></div>
    </div>
    <div class="phones">
      {phone(launch, "8:14", "Launch week")}
      {phone(later, "10:06", "A few weeks later")}
    </div>
    <p class="sr-only">Real messages from Daniel Reynolds after his website launched: "That is amazing!! Thank you!", "I think the site looks great. I got a lot of compliments on it." Later, on 30 November: "Really good! I&#8217;m getting much better results from the site."</p>
  </div>
</section>"""


def build_home():
    show_slugs = ["dan-reynolds-photography", "ecohorizon", "highfifteen", "aristafilms", "capturedbykatherine", "sunflow",
                  "polish", "thrill-lands", "mdj-mortgages", "carolest-pierre", "liveinflowcoaching", "jackalbert", "alphavisuals", "ibrefrigeration"]
    show = "".join(
        f'<figure class="show-card"><span class="show-frame"><span class="chrome"><i></i><i></i><i></i><em>{esc(P[s_]["domain"])}</em></span>'
        f'<img src="/assets/img/work/{s_}-640.webp" width="640" height="400" alt="{esc(P[s_]["name"])} website" {"" if k < 5 else "loading=lazy"}></span>'
        f'<figcaption><b>{esc(P[s_]["name"])}</b><span>{esc(CATS[P[s_]["cat"]])}</span></figcaption></figure>' for k, s_ in enumerate(show_slugs))

    names = [p["name"] for p in CLIENT_SITES]
    strip_html = "".join(f"<span>{esc(n)}</span>" for n in names)
    feat = [P[s] for s in ["dan-reynolds-photography", "aristafilms", "ecohorizon", "highfifteen", "thrill-lands", "capturedbykatherine", "custombotify"]]
    panels = ""
    for i, p in enumerate(feat):
        big = i < 2
        ph = ""
        if big and os.path.exists(os.path.join(OUT, "assets/img/work", p["slug"] + "-m.webp")):
            ph = f'<span class="wb-phone" aria-hidden="true"><img src="/assets/img/work/{p["slug"]}-m.webp" width="420" height="909" alt="{esc(p['name'])} website on a mobile phone" loading="lazy"></span>'
        tags = "".join(f'<span class="tag">{esc(t)}</span>' for t in p["tags"][:3]) if big else ""
        size = "(max-width: 900px) 100vw, 58vw" if big else "(max-width: 900px) 100vw, 33vw"
        panels += f"""<a class="wb wb-{'lg' if big else 'sm'} rv rv-d{i % 3}" href="{p['url']}" target="_blank" rel="noopener">
  <span class="wb-media"><span class="chrome"><i></i><i></i><i></i><em>{esc(p['domain'])}</em></span><span class="wb-img">{img_srcset(p['slug'], size, alt=p['name'] + ' website by Code Bunny')}</span>{ph}<span class="wb-visit">Visit site {icon('ext')}</span></span>
  <div class="wb-meta"><span class="wb-idx">0{i+1}</span><div class="wb-txt"><h3>{esc(p['name'])}</h3><span class="wb-sub">{esc(CATS[p['cat']])} &middot; {esc(p['location'])}</span>{f'<span class="wb-blurb">{esc(p["blurb"])}</span><span class="tagrow">{tags}</span>' if big else ''}</div></div>
</a>"""
    panels += f"""<a class="wb wb-end rv rv-d2" href="/work/"><span class="wb-end-in"><span class="eyebrow no-line">{len(PROJECTS) - len(feat)} more live sites</span><span class="h2">See the <em>full</em> portfolio.</span><span class="btn">View all {len(PROJECTS)} projects {ARROW}</span></span></a>"""

    svc_img = {"website-design": "dan-reynolds-photography", "seo": "ecohorizon", "website-redesign": "co-allies", "ecommerce": "tpl-furniture", "mobile-app-development": "dancecart", "software-development": "custombotify"}
    svcs = "".join(f'<a class="svc rv" href="/services/{s["slug"]}/" data-img="/assets/img/work/{svc_img[s["slug"]]}-640.webp"><span class="num">0{i+1}</span><h3>{s["name"]}</h3><p>{s["card"]}</p><span class="go">{icon("arrow")}</span></a>' for i, s in enumerate(SERVICES))
    inds = "".join(ind_card(ind, i) for i, ind in enumerate(INDUSTRIES[:4]))
    more_inds = [i for i in INDUSTRIES[4:] if not i.get("more")]
    short = {"consultants": "consultants", "video-production": "video production companies", "salons-spas": "salons and spas",
             "dentists-clinics": "dentists and clinics", "education": "schools and course providers", "manufacturing": "manufacturers",
             "startups-saas": "SaaS startups", "interior-design": "interior designers"}
    more_links = [f'<a href="/industries/{i["slug"]}/">{esc(short.get(i["slug"], i["name"]))}</a>' for i in more_inds]
    ind_more = ", ".join(more_links[:-1]) + " and " + more_links[-1]
    latest = blog_teasers(3) if ARTICLES else ""

    body = f"""
<section class="hero" aria-labelledby="hero-h">
  <canvas class="gl" aria-hidden="true"></canvas>
  <div class="hero-glow" aria-hidden="true"></div>
  <div class="hero-grid" aria-hidden="true"></div>
  <div class="wrap hero-copy">
    <h1 class="h1 h1-kw" id="hero-h"><span class="eyebrow fade-up">Websites, AI &amp; automation for coaches, photographers &amp; solar companies</span><span class="line"><span>Websites that</span></span><span class="line"><span>win you <em>clients.</em></span></span></h1>
    <p class="hero-aside fade-up" aria-hidden="true"><svg viewBox="0 0 64 30" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" style="--len:90"><path d="M2 4c14 2 30 10 40 20M42 24l-2-10M42 24l-10-1"/></svg><span>and a lot of compliments</span><svg class="scribble" viewBox="0 0 200 14" preserveAspectRatio="none" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" style="--len:240"><path d="M2 9c40-6 80-7 120-4 25 2 50 3 76-1"/></svg></p>
    <div class="hero-visual" aria-hidden="true">
      <svg class="hv-rings" viewBox="0 0 600 600"><circle cx="300" cy="300" r="290"/><circle cx="300" cy="300" r="230"/><circle cx="300" cy="300" r="170"/><circle cx="300" cy="300" r="110" class="d"/></svg>
      <div class="hv-launch"><svg viewBox="0 0 44 44"><circle cx="22" cy="22" r="18" class="t"/><circle cx="22" cy="22" r="18" class="p"/></svg><span><b>~2 weeks</b>from call to launch</span></div>
      <div class="hv-seo"><span class="g-dot"></span><span><b>SEO-ready</b>schema &middot; speed &middot; AI search</span></div>
      <div class="hv-browser"><span class="chrome"><i></i><i></i><i></i><em>danreynoldsphotography.com</em></span><img src="/assets/img/work/dan-reynolds-photography-1200.webp" width="1200" height="750" alt="Dan Reynolds Photography wedding photographer website on desktop, designed and built by Code Bunny" fetchpriority="high"></div>
      <div class="hv-phone"><img src="/assets/img/work/dan-reynolds-photography-m.webp" width="420" height="909" alt="Dan Reynolds Photography website on a mobile phone"></div>
      <div class="hv-chip"><span class="stars">&#9733;&#9733;&#9733;&#9733;&#9733;</span><b>&ldquo;I got a lot of compliments on it.&rdquo;</b><span>Daniel Reynolds &middot; Wedding photographer, Chicago</span></div>
      <div class="hv-badge"><b>{SITE['projects_delivered']}+</b><span>projects delivered</span></div>
    </div>
    <div class="hero-row">
      <div>
        <p class="lead fade-up">Code Bunny designs fast, SEO-ready websites and builds AI chatbots, automations and custom software for coaches, photographers, solar companies and local businesses. {len(CLIENT_SITES)} live sites across {len(SITE['countries'])} countries, and we'll design yours before you pay a cent.</p>
        <div class="hero-actions fade-up d2"><a class="btn" href="/free-website-preview/">Get my free homepage preview {ARROW}</a><a class="btn btn-ghost" href="/work/">See our work</a></div>
        <p class="hero-note fade-up d3"><span class="dot" aria-hidden="true"></span>Now taking 3 new projects this month</p>
        {seal(cls="hero-seal")}
      </div>
      <div class="hero-stats fade-up d3" aria-label="Studio at a glance">
        <div><b>{SITE['projects_delivered']}+</b><span>projects delivered</span></div>
        <div><b>{SITE['years']} yrs</b><span>shipping real products</span></div>
      </div>
    </div>
  </div>
  <div class="showcase" aria-label="Recent client websites"><div class="show-track">{show}<span class="show-dup" aria-hidden="true">{show}</span></div></div>
</section>

<div class="strip" aria-label="Some of our clients"><div class="strip-track">{strip_html}{strip_html}</div></div>

<section class="section light preview-band" aria-labelledby="pv-h">
  <div class="wrap preview-grid">
    <div>
      <span class="eyebrow rv">Our free website preview</span>
      <h2 class="h2" id="pv-h" style="margin-top:22px">See your new website <em>before</em> you spend a thing.</h2>
      <p class="lead rv rv-d1" style="margin-top:22px">Most agencies ask you to pay for a mood board. We'd rather show you. Tell us about your business and we'll design a real, working homepage on a live link, completely free.</p>
      <ol class="preview-steps rv rv-d2">
        <li><div><h3>Leave your details</h3><p>A short form: your name, email and phone. We&#8217;ll ask about your business from there.</p></div></li>
        <li><div><h3>We design your homepage</h3><p>A custom preview on <b>yourbrand.codebunny.net</b>, {SITE['preview_turnaround']}.</p></div></li>
        <li><div><h3>Love it? We build the rest.</h3><p>Get a fixed quote for the full site. Not for you? Walk away, no cost.</p></div></li>
      </ol>
      <div class="hero-actions rv rv-d3"><a class="btn btn-dark" href="/free-website-preview/">Claim my free preview {ARROW}</a></div>
      <div class="preview-points"><span>{icon('check')}No card required</span><span>{icon('check')}No contract</span><span>{icon('check')}Yours to keep if you build with us</span></div>
    </div>
    {url_demo()}
  </div>
</section>

<section class="section work-sec" aria-labelledby="work-h">
  <div class="wrap">
    <div class="sec-head"><div class="rv"><span class="eyebrow">Selected work</span><h2 class="h2" id="work-h">Real sites. Real businesses. <em>Live right now.</em></h2></div>
    <div class="rv rv-d1"><p class="lead">Every project here is live on the web. Click any one and explore it yourself.</p><p style="margin-top:22px"><a class="link-arrow" href="/work/">View all {len(PROJECTS)} projects {icon('arrow')}</a></p></div></div>
    <div class="work-bento">{panels}</div>
  </div>
</section>

{chat_block()}

{ribbons()}

{bento()}

<section class="section" aria-labelledby="svc-h">
  <div class="wrap">
    <div class="sec-head"><div class="rv"><span class="eyebrow">What we do</span><h2 class="h2" id="svc-h">Everything you need to <em>grow online.</em></h2></div>
    <p class="lead rv rv-d1">Design, development, SEO and the software behind it, under one roof, from one team that's accountable for results.</p></div>
    <div class="svc-list">{svcs}</div>
  </div>
</section>

<section class="section" style="padding-top:0" aria-labelledby="ind-h">
  <div class="wrap">
    <div class="sec-head"><div class="rv"><span class="eyebrow">Industries</span><h2 class="h2" id="ind-h">We know <em>your</em> customers.</h2></div>
    <p class="lead rv rv-d1">Most of our work is for a handful of industries, so we already know what makes their customers click, trust and book.</p></div>
    <div class="ind-grid">{inds}</div>
    <p class="lead rv" style="margin-top:32px">We also design websites for {ind_more}. <a class="link-arrow" href="/industries/">See all industries</a></p>
  </div>
</section>

{process_block(light=True)}

<section class="section" aria-labelledby="f-h">
  <div class="wrap founder">
    <figure class="founder-photo rv"><img src="/assets/img/brand/bhavansh.webp" width="600" height="900" alt="Bhavansh Arora, founder of Code Bunny" loading="lazy"><figcaption><span><b>{SITE['founder']}</b><br><span class="muted">Founder, web designer &amp; developer</span></span></figcaption></figure>
    <div>
      <span class="eyebrow rv">A note from the founder</span>
      <h2 class="sr-only" id="f-h">About the founder</h2>
      <blockquote class="rv rv-d1" style="margin-top:26px">"I started Code Bunny because small businesses deserve the kind of website big brands pay <em>agencies a fortune</em> for, built by someone who actually picks up the phone."</blockquote>
      <p class="sig rv rv-d2"><b>{SITE['founder']}</b>, founder. {SITE['years']} years building websites, apps and software, including our own products CustomBotify and Thrill Lands.</p>
      <div class="hero-actions rv rv-d3"><a class="btn btn-ghost" href="/about/">Our story {ARROW}</a></div>
    </div>
  </div>
</section>

{quotes_block()}
{latest}
{faq_block(HOME_FAQ)}
{cta_block(title="Want to see your new homepage <em>before you pay?</em>", lead=f"Leave your details and we&#8217;ll design a new homepage for your business on a live link, free, {SITE['preview_turnaround']}. No call, no card.", form="qf-home")}
"""
    page("/", body, title="Code Bunny | Web Design, AI & Automation for Small Businesses",
         desc=f"Code Bunny builds fast, SEO-ready websites, AI chatbots and automation for coaches, photographers, solar and local businesses. {len(CLIENT_SITES)} live sites in {len(SITE['countries'])} countries. Free preview.",
         schema=[faq_schema(HOME_FAQ)], active="/", preload_img=None)


def build_work():
    counts = {k: sum(1 for p in PROJECTS if p["cat"] == k) for k in CATS}
    chips = f'<button class="chip" data-filter="all" aria-pressed="true">All<span class="n">{len(PROJECTS)}</span></button>' + "".join(
        f'<button class="chip" data-filter="{k}" aria-pressed="false">{v}<span class="n">{counts[k]}</span></button>' for k, v in CATS.items() if counts[k])
    order = sorted(PROJECTS, key=lambda p: (not p["featured"], list(CATS).index(p["cat"])))
    cards = "".join(wcard(p, sizes="(max-width: 640px) 100vw, (max-width: 1020px) 50vw, 33vw") for p in order)
    # CreativeWork, not Product: these sell by enquiry with no listed price, and Google rejects a Product
    # without offers/review/aggregateRating ("Product snippets" error in Search Console).
    items = [{"@type": "ListItem", "position": i + 1, "item": {"@type": "CreativeWork", "name": p["name"], "url": p["url"], "description": p["blurb"], "image": f"{BASE}/assets/img/work/{p['slug']}-1200.webp", "creator": {"@id": ORG_ID}, "genre": CATS[p["cat"]]}} for i, p in enumerate(order)]
    body = phero([("Home", "/"), ("Work", "/work/")], "Web design portfolio", f"{len(PROJECTS)} websites. <em>All live.</em>",
                 "Coaching brands, wedding filmmakers, solar installers, clinics, schools and SaaS products in the US, Canada, the UK, Ireland, Australia, New Zealand and India. Filter by industry and click through to explore each one.",
                 art=deck_work([P["aristafilms"], P["ecohorizon"], P["dan-reynolds-photography"]],
                               [("globe", f"{len(SITE['countries'])} countries", "clients worldwide"), ("check", f"{len(PROJECTS)} live sites", "click any to explore"), ("spark", "Hand-built", "no page builders")]), kw=True) + f"""
<section class="section" style="padding-top:0">
  <div class="wrap">
    <div class="filters" role="group" aria-label="Filter projects by industry">{chips}</div>
    <p id="filter-live" class="sr-only" aria-live="polite"></p>
    <div class="grid-work">{cards}</div>
  </div>
</section>
{cta_block('Your business could be <em>next on this page.</em>')}"""
    page("/work/", body, title="Our Work: Website Design Portfolio", desc=f"Explore {len(PROJECTS)} live websites designed and built by Code Bunny for coaches, wedding photographers, solar companies, clinics, schools and startups worldwide.",
         schema=[crumbs_schema([("Home", "/"), ("Work", "/work/")]), {"@type": "ItemList", "name": "Code Bunny portfolio", "numberOfItems": len(items), "itemListElement": items}], active="/work/")


def build_services():
    cards = "".join(f'<a class="card rv rv-d{i%3}" href="/services/{s["slug"]}/"><span class="ic">{icon(s["icon"])}</span><h3>{s["name"]}</h3><p>{s["card"]}</p><span class="link-arrow" style="margin-top:auto;align-self:flex-start">Learn more</span></a>' for i, s in enumerate(SERVICES))
    body = phero([("Home", "/"), ("Services", "/services/")], KW("Web design, SEO &amp; app development services"), "Design, build, rank. <em>Repeat.</em>",
                 "Six things we do exceptionally well, all aimed at the same goal: a website that brings you more customers.",
                 f'<a class="btn" href="/free-website-preview/">Get my free homepage preview {ARROW}</a><a class="btn btn-ghost" href="/contact/?interest=build">Request a quote</a>',
                 art=deck_work([P["custombotify"], P["highfifteen"], P["thrill-lands"]],
                               [("zap", "Design · Build · Rank", "one team, start to finish"), ("spark", "Free preview", "see it before you pay"), ("shield", "You own it", "code, design and accounts")])) + f"""
<section class="section" style="padding-top:0"><div class="wrap"><div class="cards-3">{cards}</div>
<p class="lead rv" style="margin-top:40px">Not sure which you need? Start with a free homepage preview. We'll design it on a live link, then recommend the rest. <a class="link-arrow" href="/free-website-preview/">Get my free homepage preview</a></p></div></section>
{process_block(light=True)}
{faq_block([FAQ_COST_NOPRICE] + HOME_FAQ[2:5])}
{cta_block(btn="Get my free homepage preview")}"""
    page("/services/", body, title="Web Design, SEO, App & Software Services", desc="Website design and development, SEO, redesigns, e-commerce, mobile apps and AI automation from Code Bunny, a founder-led studio that ships fast.",
         schema=[crumbs_schema([("Home", "/"), ("Services", "/services/")]), faq_schema([FAQ_COST_NOPRICE] + HOME_FAQ[2:5])], active="/services/")

    for s in SERVICES:
        path = f"/services/{s['slug']}/"
        trail = [("Home", "/"), ("Services", "/services/"), (s["name"], path)]
        rel = [p for p in PROJECTS if p["cat"] in s["cats"]][:3]
        blocks = "".join(f'<div class="card rv rv-d{i}"><span class="kicker-num">0{i+1}</span><h3 class="h3" style="margin-top:8px">{b[0]}</h3><p>{b[1]}</p></div>' for i, b in enumerate(s["blocks"]))
        others = "".join(f'<a class="svc rv" href="/services/{o["slug"]}/"><span class="num">→</span><h3>{o["name"]}</h3><p>{o["card"]}</p><span class="go">{icon("arrow")}</span></a>' for o in SERVICES if o is not s)
        pool = [p for p in PROJECTS if p["cat"] in s["cats"]]
        deck = sorted(pool, key=lambda p: not p["featured"])[:3]
        body = phero(trail, KW(SVC_KW.get(s["slug"], s["name"])), s["h1"], s["intro"], f'<a class="btn" href="/free-website-preview/">Get a free preview {ARROW}</a><a class="btn btn-ghost" href="/contact/?interest=build">Request a quote</a>',
                     art=deck_work(deck, [(s["icon"], esc(s["short"]), "built to bring in customers"), ("check", f"{len(pool)} live examples", "in the portfolio"), ("shield", "You own it", "full source code")])) + f"""
<section class="section light"><div class="wrap split">
  <div class="rv"><span class="eyebrow">What's included</span><h2 class="h2" style="margin-top:22px">Everything you need. <em>Nothing you don't.</em></h2></div>
  <div class="rv rv-d1">{checklist(s['includes'])}</div>
</div></section>
<section class="section"><div class="wrap"><div class="cards-3">{blocks}</div></div></section>
<section class="section" style="padding-top:0"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">Related work</span><h2 class="h2">See it <em>in the wild.</em></h2></div><p class="lead rv rv-d1"><a class="link-arrow" href="/work/">Browse the full portfolio</a></p></div>
  <div class="grid-work">{''.join(wcard(p, sizes='(max-width: 640px) 100vw, 33vw') for p in rel)}</div>
</div></section>
{process_block(light=True)}
{related_guides(SVC_BLOG.get(s['slug']), "Guides on <em>" + esc(s['short'].lower()) + ".</em>")}
{guide_list(SVC_BLOG.get(s['slug']) or [], "All our guides on <em>" + esc(s['short'].lower()) + ".</em>")}
{faq_block(s['faq'])}
<section class="section-tight"><div class="wrap"><span class="eyebrow rv">More services</span><div class="svc-list" style="margin-top:28px">{others}</div></div></section>
{cta_block()}"""
        svc_schema = {"@type": "Service", "@id": BASE + path + "#service", "name": s["name"], "serviceType": s["name"], "description": s["desc"], "provider": {"@id": ORG_ID},
                      "areaServed": [{"@type": "Country", "name": c} for c in SITE["countries"]], "url": BASE + path,
                      "hasOfferCatalog": {"@type": "OfferCatalog", "name": s["name"], "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": strip(x)}} for x in s["includes"]]}}
        page(path, body, title=s["title"], desc=s["desc"], schema=[crumbs_schema(trail), svc_schema, faq_schema(s["faq"])], active="/services/")


def build_industries():
    cards = "".join(ind_card(ind, i) for i, ind in enumerate(i for i in INDUSTRIES if not i.get("more")))
    more = "".join(f'<li><a href="/industries/{i["slug"]}/">{esc(i["name"])}</a></li>' for i in INDUSTRIES if i.get("more"))
    more_block = f"""<section class="section-tight"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">More industries</span><h2 class="h2">We also design for <em>these businesses.</em></h2></div></div>
  <ul class="guide-list rv">{more}</ul>
</div></section>""" if more else ""
    body = phero([("Home", "/"), ("Industries", "/industries/")], KW("Website design by industry"), "Specialists, <em>not generalists.</em>",
                 "We've built dozens of sites in a few industries, so we already know what your customers need to see before they book.",
                 art=deck_work([P["ecohorizon"], P["aristafilms"], next(p for p in PROJECTS if p["cat"] == "coaching")],
                               [("chat", "Coaches", "consultants and experts"), ("spark", "Photographers", "and wedding filmmakers"), ("zap", "Solar & local", "service businesses")])) + f"""
<section class="section" style="padding-top:0"><div class="wrap"><div class="ind-grid">{cards}</div></div></section>
{more_block}
{cta_block()}"""
    page("/industries/", body, title="Industries We Design Websites For", desc="Website design for coaches, wedding photographers and videographers, solar companies and local service businesses, by a studio that knows your customers.",
         schema=[crumbs_schema([("Home", "/"), ("Industries", "/industries/")])], active="/industries/")

    for ind in INDUSTRIES:
        path = f"/industries/{ind['slug']}/"
        trail = [("Home", "/"), ("Industries", "/industries/"), (ind["name"], path)]
        rel, samples = ind_projects(ind)
        sz = "(max-width: 640px) 100vw, (max-width: 1020px) 50vw, 33vw"
        feat = "".join(wcard(p, sizes=sz) for p in rel)
        samp = "".join(wcard(dict(p, location="Sample design, not a client site"), sizes=sz) for p in samples)
        near = [] if (rel or samples) else [P[s] for s in ind.get("nearby", [])]
        deck = (sorted(rel, key=lambda p: not p["featured"]) + samples)[:3] or near[:3]
        n_ex = len(rel) + len(samples) or len(near)
        chip1 = ("check", f"{len(rel)} live site{'s' if len(rel) != 1 else ''}", "in your industry") if rel else ("check", f"{len(samples)} sample design{'s' if len(samples) != 1 else ''}", "for your industry") if samples else ("check", f"{len(CLIENT_SITES)} live sites", "across industries")
        across = f"our {len(rel)} live projects in your space" if len(rel) >= 3 else f"the {len(CLIENT_SITES)} live sites we've built"
        secs = "".join(f'<div class="rv rv-d{k}"><h3 class="h3">{esc(h)}</h3><p style="margin-top:12px">{inline_md(t)}</p></div>' for k, (h, t) in enumerate(ind.get("sections", [])))
        secs_block = f"""<section class="section"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">How we'd build yours</span><h2 class="h2">What a {esc(ind['one'])} website <em>needs to do.</em></h2></div></div>
  <div class="ind-secs">{secs}</div>
</div></section>""" if secs else ""
        work_block = f"""<section class="section" id="work"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">Portfolio</span><h2 class="h2">{len(rel)} {esc(ind['name'].lower())} site{'s' if len(rel) != 1 else ''}, <em>live now.</em></h2></div><p class="lead rv rv-d1">Real client sites. Click through and explore any of them.</p></div>
  <div class="grid-work">{feat}</div>
</div></section>""" if rel else ""
        samp_block = f"""<section class="section"{'' if rel else ' id="work"'}><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">Sample designs</span><h2 class="h2">Ready-made designs for <em>{esc(ind['name'].lower())}.</em></h2></div><p class="lead rv rv-d1">{esc(ind['samp_lead']) if ind.get('samp_lead') else "These are sample designs we built to show what's possible, not client sites. Yours is designed around your own business, team and photos."}</p></div>
  <div class="grid-work">{samp}</div>
</div></section>""" if samples else ""
        near_cards = "".join(wcard(dict(p, location="Sample design, not a client site") if p["cat"] == "templates" else p, sizes=sz) for p in near)
        near_block = f"""<section class="section" id="work"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">Our work</span><h2 class="h2">Sites from <em>related industries.</em></h2></div><p class="lead rv rv-d1">{esc(ind.get('near_lead') or '')}</p></div>
  <div class="grid-work">{near_cards}</div>
</div></section>""" if near else ""
        body = phero(trail, KW(ind.get("kw") or f"Website design for {ind['name'].lower()}"), ind["h1"], ind["intro"] + " Every site comes with a fixed, written quote and a free homepage preview before you pay.", f'<a class="btn" href="/free-website-preview/">Get a free preview {ARROW}</a><a class="btn btn-ghost" href="#work">See {n_ex} example{'s' if n_ex != 1 else ''}</a>',
                     art=deck_work(deck, [chip1, ("search", "Built to be found", "SEO from day one"), ("spark", "Free preview", "see yours first")])) + f"""
<section class="section light"><div class="wrap split">
  <div class="rv"><span class="eyebrow">What your site needs</span><h2 class="h2" style="margin-top:22px">Built around how <em>your customers</em> decide.</h2>
  <p class="lead" style="margin-top:22px">{esc(ind['needs_lead']) if ind.get('needs_lead') else f"Every {ind['one']} site we build starts from what's worked across {across}."}</p></div>
  <div class="rv rv-d1">{checklist(ind['needs'])}</div>
</div></section>
{('<section class="section"><div class="wrap wrap-mid">' + stat_box(ind['stats']) + '</div></section>') if ind.get('stats') else ''}
<section class="section qf-section"><div class="wrap wrap-mid">{preview_box(f"Want to see what your new {esc(ind['one']) + ' ' if ind.get('one') else ''}homepage could look like?", "qf-ind", industry=ind['name'])}</div></section>
{chat_block() if ind['slug'] == 'photographers' else ''}
{secs_block}
{work_block}
{samp_block}
{near_block}
{process_block(light=True)}
{related_guides([ind.get('blog') or IND_BLOG[ind['slug']]], "Free guides for <em>" + esc(ind['name'].lower()) + ".</em>", first=IND_FIRST.get(ind['slug'], ()))}
{guide_list([ind.get('blog') or IND_BLOG[ind['slug']]], "All our guides for <em>" + esc(ind['name'].lower()) + ".</em>", first=IND_FIRST.get(ind['slug'], ()))}
{faq_block(ind['faq'])}
{cta_block(proof=ind['slug'] in ('photographers', 'video-production'), title="Want to see your new homepage <em>before you pay?</em>", lead=f"Leave your details and we&#8217;ll design a new homepage for your business on a live link, free, {SITE['preview_turnaround']}. No call, no card.", form="qf-ind-end", industry=ind['name'])}"""
        svc_schema = {"@type": "Service", "name": ind["title"], "serviceType": "Website design", "description": ind["desc"], "provider": {"@id": ORG_ID}, "audience": {"@type": "BusinessAudience", "name": ind["name"]}, "url": BASE + path}
        page(path, body, title=ind["title"], desc=ind["desc"], schema=[crumbs_schema(trail), svc_schema, faq_schema(ind["faq"])], active="/industries/")


def build_templates():
    rows = ""
    for t in TEMPLATES:
        p = P[t["slug"]]
        badge = f' · {t["badge"]}' if t.get("badge") else ""
        rows += f"""<article class="tpl rv">
  <a class="tpl-media" href="{p['url']}" target="_blank" rel="noopener">{img_srcset(p['slug'], '(max-width: 860px) 100vw, 55vw', alt=p['name'] + ' website template preview')}</a>
  <div><span class="status">For sale · Live{badge}</span><h3>{t['key']}: {esc(p['name'])}</h3><span class="dom">{p['domain']}</span><p>{t['desc']}</p>
    {checklist(t['feat'] + ['Unique asset: sells to one buyer only'])}
    <div class="tagrow">{''.join(f'<span class="tag">{x}</span>' for x in t['stack'])}</div>
    <div class="hero-actions"><a class="btn btn-sm" href="/contact/?site={p['domain']}">Inquire about {t['key']} {ARROW}</a><a class="btn btn-ghost btn-sm" href="{p['url']}" target="_blank" rel="noopener">Live demo ↗</a></div>
  </div>
</article>"""
    faqs = [("What's included when I buy a site?", "Every sale includes the full source code, design assets and the domain or subdomain where noted, plus a walkthrough of the codebase and an agreed handoff window for questions."),
            ("Can I customise a site after I buy it?", "Absolutely. You get the full source code, so you can re-brand, extend or restyle it however you like. We're happy to do the customisation for you too."),
            ("Can more than one person buy the same template?", "No. Each listed site is a unique asset and sells to one buyer only. The first serious offer wins.")]
    body = phero([("Home", "/"), ("Templates", "/templates/")], KW("Ready-made website templates for sale"), "Skip the build. <em>Own it today.</em>",
                 f"{len(TEMPLATES)} niche-ready websites designed and built by Code Bunny. Source code, design assets and domain transfer with every sale, and each one sells to a single owner.",
                 f'<a class="btn" href="#listings">Browse listings {ARROW}</a><a class="btn btn-ghost" href="/contact/?interest=build">Want one custom?</a>',
                 art=deck_work([P[t["slug"]] for t in TEMPLATES[:3]], [("shield", "One owner", "each site sells once"), ("check", "Source code", "and design assets"), ("zap", f"{len(TEMPLATES)} sites", "ready to launch")])) + f"""
<section class="section" id="listings" style="padding-top:0"><div class="wrap">{rows}</div></section>
{faq_block(faqs)}
{cta_block('Don\'t see your niche? <em>We\'ll design it.</em>')}"""
    # CreativeWork, not Product: these sell by enquiry with no listed price, and Google rejects a Product
    # without offers/review/aggregateRating ("Product snippets" error in Search Console).
    items = [{"@type": "ListItem", "position": i + 1, "item": {"@type": "CreativeWork", "name": f"{t['key']} website template: {P[t['slug']]['name']}", "description": t["desc"], "image": f"{BASE}/assets/img/work/{t['slug']}-1200.webp", "creator": {"@id": f"{BASE}/#org"}, "url": P[t["slug"]]["url"]}} for i, t in enumerate(TEMPLATES)]
    page("/templates/", body, title="Ready-Made Websites for Sale", desc="Buy a ready-made, professionally designed website for salons, clinics, dentists, interiors, furniture, events, solar or manufacturing. Source code included.",
         schema=[crumbs_schema([("Home", "/"), ("Templates", "/templates/")]), {"@type": "ItemList", "itemListElement": items}, faq_schema(faqs)], active="/templates/")


def build_about():
    timeline = [("Day one", "Code Bunny founded", "Started building websites and small tools for local businesses and founders, learning what actually drives conversions."),
                ("Product lab", "First automation product shipped", "Built CustomBotify so small businesses could set up an AI chatbot without a developer."),
                ("Templates", "Template line launched", "Packaged our best booking and storefront systems into ready-made sites anyone can own."),
                ("Today", f"{len(CLIENT_SITES)} live sites, {len(SITE['countries'])} countries", "Coaches, filmmakers, solar installers, clinics and schools, plus the free website preview that lets new clients see before they buy.")]
    tl = "".join(f'<li class="step rv rv-d{i}"><span class="when">{a}</span><h3>{b}</h3><p>{c}</p></li>' for i, (a, b, c) in enumerate(timeline))
    values = [("zap", "Shipped, not just designed", "We measure success in live, working sites, not polished mockups that never launch."),
              ("chat", "Talk to the builder", "You work directly with the person writing your code. No account managers, no telephone game."),
              ("search", "Built to be found", "SEO, speed and accessibility are part of the build, not an upsell."),
              ("shield", "You own everything", "Full source code, design files and accounts. No lock-in, ever."),
              ("spark", "See it before you pay", "Our free preview means you judge real work, not promises."),
              ("globe", "Any time zone", "Clients from Hawaii to New Zealand. We work around your day.")]
    vals = "".join(f'<div class="card rv rv-d{i%3}"><span class="ic">{icon(a)}</span><h3>{b}</h3><p>{c}</p></div>' for i, (a, b, c) in enumerate(values))
    stack = ["HTML / CSS / JavaScript", "React", "Next.js", "React Native", "Node.js", "Python", "Tailwind CSS", "OpenAI API", "Stripe", "PostgreSQL", "MongoDB", "Vercel", "Caddy / Nginx", "Google Search Console", "GA4", "Figma"]
    body = phero([("Home", "/"), ("About", "/about/")], KW("About Code Bunny, a web design company"), "A small studio with a <em>big-agency</em> standard.",
                 f"Code Bunny is a founder-led web design and development studio. For {SITE['years']} years we've designed, built and shipped websites, apps and software for founders and small businesses around the world.",
                 art=deck_work([P["launchmint"], P["thrill-lands"], P["custombotify"]], [("zap", f"{SITE['years']} years", "designing and shipping"), ("check", f"{SITE['projects_delivered']}+ projects", "delivered"), ("globe", f"{len(SITE['countries'])} countries", "and every time zone")])) + f"""
<section class="section" style="padding-top:0"><div class="wrap founder">
  <figure class="founder-photo rv"><img src="/assets/img/brand/bhavansh.webp" width="600" height="900" alt="Bhavansh Arora, founder of Code Bunny" loading="lazy"><figcaption><span><b>{SITE['founder']}</b><br><span class="muted">Founder, web designer &amp; developer</span></span></figcaption></figure>
  <div class="prose rv rv-d1">
    <h2>Hi, I'm Bhavansh.</h2>
    <p>I'm a web designer and developer, and I founded Code Bunny with a simple belief: <strong>small businesses deserve websites as good as the big brands'</strong>, without the big-agency price tag, the slow handoffs or the account manager who's never seen the code.</p>
    <p>Code Bunny is part studio, part product lab. Alongside client work we build and run our own products: <strong>CustomBotify</strong>, a no-code AI chatbot builder, and live sites like <strong>Thrill Lands</strong> and <strong>LaunchMint</strong>. Building our own products keeps us honest: we know what it takes to make a site that actually earns money.</p>
    <p>Today we've shipped {SITE['projects_delivered']}+ projects for coaches, wedding photographers and filmmakers, solar installers, clinics, schools and startups in {', '.join(SITE['countries'][:-1])} and {SITE['countries'][-1]}.</p>
    <p>And because we're confident in our work, we'll <a href="/free-website-preview/">design your homepage for free</a> before you commit.</p>
    <div class="hero-actions"><a class="btn" href="/contact/">Work with us {ARROW}</a></div>
  </div>
</div></section>
<section class="section light"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">How we work</span><h2 class="h2">What you can <em>count on.</em></h2></div></div>
  <div class="cards-3">{vals}</div>
</div></section>
<section class="section"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">Journey</span><h2 class="h2">The Code Bunny <em>story.</em></h2></div></div>
  <ol class="steps">{tl}</ol>
</div></section>
<section class="section-tight" style="padding-top:0"><div class="wrap split">
  <div class="rv"><span class="eyebrow">Toolkit</span><h2 class="h3" style="margin-top:18px">Modern, proven technology. <em>Chosen per project.</em></h2></div>
  <ul class="pill-list rv rv-d1">{''.join(f'<li>{x}</li>' for x in stack)}</ul>
</div></section>
{quotes_block()}
{cta_block()}"""
    person = {"@type": "Person", "@id": BASE + "/about/#founder", "name": SITE["founder"], "jobTitle": "Web Designer & Founder", "worksFor": {"@id": ORG_ID}, "image": BASE + "/assets/img/brand/bhavansh.webp", "url": BASE + "/about/", "knowsAbout": ["Web development", "React", "Next.js", "Node.js", "SEO", "AI chatbots"]}
    page("/about/", body, title="About Bhavansh Arora, Web Designer & Founder of Code Bunny", desc=f"Meet Code Bunny, a founder-led web design company run by web designer Bhavansh Arora. {SITE['years']} years and {SITE['projects_delivered']}+ projects shipped for small businesses worldwide.",
         schema=[crumbs_schema([("Home", "/"), ("About", "/about/")]), person], active="/about/")


def build_contact():
    faqs = [("What happens after I send the form?", "We read every message personally and reply, usually within one business day. For free previews, we may ask a couple of quick questions, then get designing."),
            ("Do I need to have content and photos ready?", "No. Send what you have. We can work from your current site, social profiles or a short call, and suggest imagery where needed."),
            ("Can I buy one of your ready-made sites?", "Yes. Choose “Start a project” and mention which template, or browse the <a href=\"/templates/\">templates page</a>.")]
    body = phero([("Home", "/"), ("Contact", "/contact/")], KW("Contact Code Bunny web design"), "Let's build something <em>worth showing off.</em>",
                 "Request your free website preview, ask for a quote, or just say hello. You'll hear back from the founder himself.",
                 art=contact_art()) + f"""
<section class="section" style="padding-top:0"><div class="wrap form-shell">{preview_form()}{preview_aside()}</div></section>
{faq_block(faqs, light=True)}"""
    page("/contact/", body, title="Contact Code Bunny: Get a Free Website Preview", desc="Contact Code Bunny for a free website preview, a project quote or a ready-made site. Email, WhatsApp or the form. We reply within one business day.",
         schema=[crumbs_schema([("Home", "/"), ("Contact", "/contact/")]), {"@type": "ContactPage", "url": BASE + "/contact/", "name": "Contact Code Bunny"}, faq_schema(faqs)], active="/contact/", og_image="og-preview.jpg")


def build_preview():
    faqs = [("Is it really free? What's the catch?", "No catch. We invest a few hours designing your homepage because most people who see their preview want to build with us. If you don't, you owe nothing."),
            ("What exactly will I receive?", f"A custom-designed homepage for your business, built in real code and hosted on a private live link (like yourbrand.codebunny.net), viewable on desktop and mobile. Usually {SITE['preview_turnaround']}."),
            ("Do I own the preview?", "The preview design becomes yours when you go ahead with the full build. If you don't, we take the preview offline."),
            ("Who is the free preview for?", "Small businesses, coaches, creatives and founders who want a new website or a redesign and would rather see real work than a sales deck."),
            ("How many previews do you do?", "We limit free previews each week so every one gets proper attention. If we're fully booked, we'll tell you when we can start.")]
    examples = [P[s] for s in ["capturedbykatherine", "sunflow", "co-allies", "jackalbert", "mdj-mortgages", "ibrefrigeration"]]
    body = f"""
<section class="phero" aria-labelledby="pv-h1">
  <div class="hero-glow" aria-hidden="true"></div>
  <div class="wrap preview-grid">
    <div>
      <nav aria-label="Breadcrumb"><ol class="crumbs"><li><a href="/">Home</a></li><li aria-current="page">Free website preview</li></ol></nav>
      <h1 class="h1 h1-kw" id="pv-h1" style="font-size:clamp(2.8rem,6.4vw,6rem)"><span class="eyebrow fade-up">Free website design preview</span><span class="h1-t">See your new website <em>before you pay.</em></span></h1>
      <p class="lead fade-up d2" style="margin-top:28px">We'll design a custom homepage for your business and put it on a live link, free, {SITE['preview_turnaround']}. Love it, and we'll build the rest. Don't, and you walk away. No card, no contract.</p>
      <div class="hero-actions fade-up d3"><a class="btn" href="#form">Claim my free preview {ARROW}</a><a class="btn btn-ghost" href="/work/">See examples</a></div>
    </div>
    {url_demo()}
  </div>
</section>
<section class="section light"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">How it works</span><h2 class="h2">Three steps. <em>Zero risk.</em></h2></div></div>
  <div class="cards-3">
    <div class="card rv"><span class="kicker-num">01</span><h3 class="h3">Tell us about you</h3><p>Leave your name, email and phone below. We&#8217;ll get in touch to ask a few quick questions about your business.</p></div>
    <div class="card rv rv-d1"><span class="kicker-num">02</span><h3 class="h3">We design your homepage</h3><p>A real, coded homepage with your branding and services, on a private live link.</p></div>
    <div class="card rv rv-d2"><span class="kicker-num">03</span><h3 class="h3">You decide</h3><p>Request tweaks, get a fixed quote for the full site, or walk away. Entirely your call.</p></div>
  </div>
  <div class="hero-actions rv"><a class="btn btn-dark" href="#form">Start my free preview {ARROW}</a></div>
</div></section>
<section class="section"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">Live on codebunny.net</span><h2 class="h2">This is the level <em>you'll get.</em></h2></div><p class="lead rv rv-d1">Each of these is live on a codebunny.net link, exactly how your free preview will be delivered.</p></div>
  <div class="grid-work">{''.join(wcard(p, sizes='(max-width: 640px) 100vw, 33vw') for p in examples)}</div>
</div></section>
<section class="section" id="form" style="padding-top:0"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">Claim your preview</span><h2 class="h2">Let's design <em>your</em> homepage.</h2></div><p class="lead rv rv-d1">We limit free previews each week so every one gets real attention.</p></div>
  <div class="form-shell"><div class="form-card qf-card">{quick_form("qf-pv", cls="qf-stack")}</div>{preview_aside()}</div>
</div></section>
{faq_block(faqs, light=True)}
{cta_block('Still on the fence? <em>Just ask.</em>', 'Message us on WhatsApp or email and we\'ll answer any question, no sales pitch.', href="#form", btn="Claim my free preview")}"""
    offer = {"@type": "Offer", "name": "Free website preview", "price": "0", "priceCurrency": "USD", "description": "A free, custom-designed homepage preview on a live link, with no obligation.", "seller": {"@id": ORG_ID}, "url": BASE + "/free-website-preview/", "availability": "https://schema.org/InStock"}
    page("/free-website-preview/", body, title="Free Website Preview: See It Before You Pay", desc="Get a free, custom-designed homepage for your business on a live link. No card, no contract. See your new website before you pay with Code Bunny.",
         schema=[crumbs_schema([("Home", "/"), ("Free website preview", "/free-website-preview/")]), offer, faq_schema(faqs)], og_image="og-preview.jpg")


# --------------------------------------------------------------------------- blog
def pretty_date(iso):
    return datetime.date.fromisoformat(iso).strftime("%b %-d, %Y")


def pick_shot(a):
    shots = BCATS[a["cat"]]["shots"]
    return shots[sum(map(ord, a["slug"])) % len(shots)]


def diagram_alt(a):
    """Describe what the cover diagram shows: it is drawn from the article's own section headings."""
    heads = [re.sub(r"[*`]", "", h).strip() for h in re.findall(r"^## (.+)$", a["body"], re.M)
             if not re.search(r"frequently asked|budget|\$", h, re.I)][:4]
    alt = f"Diagram for {a['title']}"
    return alt + (": " + "; ".join(heads) if heads else "")


def has_diagram(a):
    return os.path.exists(os.path.join(OUT, "assets/img/blog", f"{a['slug']}-640.webp"))


def has_og(a):
    return os.path.exists(os.path.join(OUT, "assets/img/og/blog", f"{a['slug']}.jpg"))


def cover(a, big=False, eager=False):
    c = BCATS[a["cat"]]
    w = 1200 if big else 640
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    if not has_diagram(a):
        # New article whose diagram hasn't been rendered yet (node tools/diagrams.js): show a related live site instead.
        s_ = pick_shot(a)
        return (f'<div class="cover art{" big" if big else ""}" style="--hue:{c["hue"]}">'
                f'<img src="/assets/img/work/{s_}-{w}.webp" width="{w}" height="{w * 10 // 16}" alt="{esc(P[s_]["name"])} website by Code Bunny, illustrating {esc(a["title"])}" {load}>'
                f'<span class="cover-cat">{esc(c["short"])}</span></div>')
    return (f'<div class="cover art{" big" if big else ""}" style="--hue:{c["hue"]}">'
            f'<img src="/assets/img/blog/{a["slug"]}-{w}.webp" width="{w}" height="{w * 10 // 16}" alt="{esc(diagram_alt(a))}" {load}>'
            f'<span class="cover-cat">{esc(c["short"])}</span></div>')


def blog_card(a, cls=""):
    c = BCATS[a["cat"]]
    return f"""<a class="bcard rv {cls}" href="/blog/{a['slug']}/" data-cat="{a['cat']}" data-title="{esc(a['title'].lower())}">
  {cover(a)}
  <div class="bmeta"><span class="bcat" style="--hue:{c['hue']}">{esc(c['name'])}</span><span>{a['minutes']} min read</span></div>
  <h3>{esc(a['title'])}</h3><p>{esc(a['desc'])}</p>
</a>"""


def blog_teasers(n=3, cats=None, title="Free guides to <em>grow your business.</em>", exclude=None, first=()):
    pool = [a for a in ARTICLES if (not cats or a["cat"] in cats or a["slug"] in first) and a["slug"] != exclude]
    if first:
        order = {s: i for i, s in enumerate(first)}
        pool.sort(key=lambda a: order.get(a["slug"], len(order)))
    if not pool:
        return ""
    picks = pool[:n]
    return f"""<section class="section" aria-labelledby="bt-h">
  <div class="wrap">
    <div class="sec-head"><div class="rv"><span class="eyebrow">From the blog</span><h2 class="h2" id="bt-h">{title}</h2></div>
    <p class="lead rv rv-d1">Straight-talking guides from building {len(CLIENT_SITES)} live websites. <a class="link-arrow" href="/blog/">All {len(ARTICLES)} articles</a></p></div>
    <div class="bgrid">{''.join(blog_card(a) for a in picks)}</div>
  </div>
</section>"""


DOWNLOADS = {
    "brief": {
        "title": "Website brief template",
        "text": "Free, no email needed. The Word file opens in Word, Pages and Google Docs (in Google Drive, choose New, then File upload, and open it as a Google Doc). The PDF prints with writing space. Both include the filled-in example.",
        "files": [("Download Word / Google Docs (.docx)", "/downloads/website-brief-template.docx"),
                  ("Download PDF", "/downloads/website-brief-template.pdf")],
    },
}


# Blog figures: name -> (width, height) of the -1200.webp file (kept here so the build needs no image library).
BLOG_IMGS = {
    "website-brief-example": (1200, 922),
}


def blog_img_size(name):
    return BLOG_IMGS[name]


def shortcode_for(a):
    cat = a["cat"]
    seen = {"cta": 0}

    def sc(code):
        if code == "cta" and cat == "tech":
            return (f'<aside class="inline-cta tone-dark"><div><span class="eyebrow no-line">Custom software &amp; automation</span><p class="ic-t">Want this built for your business?</p>'
                    f'<p>Tell us what you\'d like to automate or build, from an AI chatbot to a custom dashboard, booking system or app, and we\'ll reply with a plan and a fixed, written quote.</p></div>'
                    f'<div class="ic-act"><a class="btn" href="/contact/?interest=build&amp;ref={a["slug"]}">Talk about your project {ARROW}</a><small><a href="/services/software-development/">Custom software &amp; AI</a><a href="/services/mobile-app-development/">Mobile apps</a></small></div></aside>')
        if code == "cta":
            title = {
                "coaches": "Want to see what your new coaching homepage could look like?",
                "photographers": "Want to see what your new photography homepage could look like?",
                "solar": "Want to see what your new solar homepage could look like?",
            }.get(cat, "Want to see what your new homepage could look like?")
            seen["cta"] += 1
            if seen["cta"] == 1:
                return preview_box(title, f"qf-{a['slug'][:24]}", industry=QF_INDUSTRY.get(cat, ""))
            return (f'<aside class="inline-cta tone-dark"><div><span class="eyebrow no-line">Free homepage preview</span><p class="ic-t">{title}</p><p>We&#8217;ll design it on a live link, free. No call, no card.</p></div>'
                    f'<div class="ic-act"><a class="btn" href="#get-started">Yes, design mine {ARROW}</a></div></aside>')
        if code == "audit":
            return (f'<aside class="inline-cta alt"><div><span class="eyebrow no-line">Free SEO check</span><p class="ic-t">Not sure what\'s holding your site back?</p><p>Send us your URL and we\'ll reply with the top fixes for speed, SEO and conversions. Free, written by a human.</p></div>'
                    f'<a class="btn" href="/contact/?interest=audit">Get my free audit {ARROW}</a></aside>')
        if code.startswith("stats:"):
            return stat_box(code[6:])
        if code.startswith("img:"):
            # [[img:name|alt text|caption]] -> /assets/img/blog/name-{640,1200}.webp
            name, alt, cap = (code[4:].split("|") + ["", ""])[:3]
            w, h = blog_img_size(name)
            src = f"/assets/img/blog/{name}"
            return (f'<figure class="post-fig"><img src="{src}-1200.webp" srcset="{src}-640.webp 640w, {src}-1200.webp 1200w" '
                    f'sizes="(max-width: 760px) 100vw, 720px" width="{w}" height="{h}" alt="{esc(alt)}" loading="lazy" decoding="async">'
                    + (f'<figcaption>{esc(cap)}</figcaption>' if cap else "") + '</figure>')
        if code.startswith("download:"):
            d = DOWNLOADS[code[9:]]
            links = "".join(f'<a class="btn{"" if i == 0 else " btn-ghost"}" href="{href}" download data-freebie="{code[9:]}">{esc(label)}</a>' for i, (label, href) in enumerate(d["files"]))
            return (f'<aside class="inline-cta alt dl-box"><div><span class="eyebrow no-line">Free download</span><p class="ic-t">{esc(d["title"])}</p><p>{esc(d["text"])}</p></div>'
                    f'<div class="ic-act dl-act">{links}</div></aside>')
        if code.startswith("work:"):
            ps = [P[s] for s in code[5:].split(",") if s in P]
            return '<div class="post-work">' + "".join(wcard(p, sizes="(max-width: 640px) 100vw, 360px") for p in ps) + "</div>"
        raise ValueError(code)
    return sc


def article_form(industry=""):
    return f"""<section class="section article-end" id="get-started" aria-labelledby="ae-h">
  <div class="wrap">
    <div class="sec-head"><div class="rv"><span class="eyebrow">Your turn</span><h2 class="h2" id="ae-h">Rather have us <em>do it for you?</em></h2></div>
    <p class="lead rv rv-d1">Tell us about your business and we'll design your new homepage on a live link, free, {SITE['preview_turnaround']}. No card, no contract. Need a custom tool, app or automation instead? <a class="link-arrow" href="/services/software-development/">See custom software &amp; AI</a></p></div>
    <div class="form-shell"><div class="form-card qf-card">{quick_form("qf-end", industry=industry, cls="qf-stack")}</div>{preview_aside()}</div>
  </div>
</section>"""


def build_blog():
    feed_items = []
    for a in ARTICLES:
        c = BCATS[a["cat"]]
        path = f"/blog/{a['slug']}/"
        md = a["body"]
        if a["cat"] != "tech" and "[[cta]]" not in md:
            # one free-preview box before the third section of every guide that doesn't place its own
            hs = [i for i in range(len(md)) if md.startswith("\n## ", i)]
            if len(hs) >= 4:
                md = md[:hs[2]] + "\n\n[[cta]]\n" + md[hs[2]:]
        body_html, toc, faqs = render_md(md, shortcode_for(a))
        trail = [("Home", "/"), ("Blog", "/blog/"), (c["name"], f"/blog/category/{a['cat']}/"), (a["title"], path)]
        cr = "".join(f'<li><a href="{u}">{esc(n)}</a></li>' if i < len(trail) - 1 else f'<li aria-current="page">{esc(n)}</li>' for i, (n, u) in enumerate(trail))
        toc_html = "".join(f'<li><a href="#{i}">{inline_md(t)}</a></li>' for i, t in toc)
        tk = "".join(f"<li>{icon('check')}<span>{inline_md(t)}</span></li>" for t in a["takeaways"])
        same = [x for x in ARTICLES if x["cat"] == a["cat"]]
        k = same.index(a)
        related = [same[(k + j) % len(same)] for j in range(1, min(4, len(same)))]
        if len(related) < 3:
            related += [x for x in ARTICLES if x["slug"] != a["slug"] and x not in related][: 3 - len(related)]
        body = f"""<article class="post">
<header class="phero post-hero">
  <div class="hero-glow" aria-hidden="true" style="--hue:{c['hue']}"></div>
  <div class="wrap wrap-mid">
    <nav aria-label="Breadcrumb"><ol class="crumbs">{cr}</ol></nav>
    <a class="bcat" style="--hue:{c['hue']}" href="/blog/category/{a['cat']}/">{esc(c['name'])}</a>
    <h1 class="h1 post-title">{esc(a['title'])}</h1>
    <p class="lead">{esc(a['desc'])}</p>
    <div class="byline"><img src="/assets/img/brand/bhavansh.webp" width="44" height="44" alt="Bhavansh Arora, founder of Code Bunny"><span>By <a href="/about/" rel="author">{SITE['founder']}</a>, founder of Code Bunny<br><time datetime="{a['updated']}">Updated {pretty_date(a['updated'])}</time> · {a['minutes']} min read</span></div>
  </div>
</header>
<div class="wrap wrap-mid post-cover">{cover(a, big=True, eager=True)}</div>
<div class="section light post-wrap">
  <div class="wrap post-grid">
    <aside class="post-side">
      <nav class="toc" aria-label="On this page"><b>On this page</b><ol>{toc_html}</ol></nav>
      <div class="side-cta"><p><b>See your new website before you pay.</b> We'll design your homepage free.</p><a class="btn btn-sm btn-dark" href="/free-website-preview/?ref={a['slug']}">Free preview {ARROW}</a></div>
    </aside>
    <div class="post-body">
      {f'<div class="takeaways"><b>Key takeaways</b><ul>{tk}</ul></div>' if tk else ''}
      <div class="prose-article">{body_html}</div>
      <div class="author-box"><img src="/assets/img/brand/bhavansh.webp" width="72" height="72" alt="{SITE['founder']}" loading="lazy"><div><b>Written by {SITE['founder']}</b><p>Founder of Code Bunny. {SITE['years']} years designing and building websites, apps and software for small businesses in {len(SITE['countries'])} countries, including {len(CLIENT_SITES)} sites live in our portfolio.</p><a class="link-arrow" href="/about/">More about Bhavansh</a></div></div>
    </div>
  </div>
</div>
</article>
{article_form(QF_INDUSTRY.get(a["cat"], ""))}
<section class="section" aria-labelledby="rel-h"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">Keep reading</span><h2 class="h2" id="rel-h">Related <em>guides.</em></h2></div><p class="lead rv rv-d1"><a class="link-arrow" href="/blog/category/{a['cat']}/">More in {esc(c['name'])}</a> &nbsp; <a class="link-arrow" href="{c['link'][0]}">{esc(c['link'][1])}</a></p></div>
  <div class="bgrid">{''.join(blog_card(x) for x in related)}</div>
</div></section>
<div class="sticky-cta" role="complementary" aria-label="Free website preview offer"><span><b>Free website preview.</b> See your new homepage before you pay.</span><a class="btn btn-sm" href="#get-started">Get mine</a><button class="x" type="button" aria-label="Dismiss">×</button></div>"""
        art_schema = {
            "@type": "BlogPosting", "@id": BASE + path + "#article", "headline": a["title"], "description": a["desc"],
            "image": [f"{BASE}/assets/img/og/blog/{a['slug']}.jpg" if has_og(a) else f"{BASE}/assets/img/og/og-default.jpg"], "datePublished": a["date"], "dateModified": a["updated"],
            "author": {"@type": "Person", "@id": BASE + "/about/#founder", "name": SITE["founder"], "url": BASE + "/about/", "jobTitle": "Web Designer & Founder", "image": BASE + "/assets/img/brand/bhavansh.webp", "worksFor": {"@id": ORG_ID}},
            "publisher": {"@id": ORG_ID}, "mainEntityOfPage": {"@id": BASE + path + "#webpage"}, "articleSection": c["name"],
            "keywords": a["kw"], "wordCount": a["words"], "inLanguage": "en", "isAccessibleForFree": True,
            "about": [{"@type": "Thing", "name": k} for k in a["kw"][:3]],
            "alternativeHeadline": a["seo"] if a["seo"] != a["title"] else None,
            "timeRequired": f"PT{a['minutes']}M", "url": BASE + path,
            "speakable": {"@type": "SpeakableSpecification", "cssSelector": [".post-hero h1", ".takeaways"]},
        }
        art_schema = {k: v for k, v in art_schema.items() if v is not None}
        schema = [crumbs_schema(trail), art_schema] + ([faq_schema([(q, ans) for q, ans in faqs])] if faqs else [])
        extra = (f'<meta property="article:published_time" content="{a["date"]}T09:00:00+00:00">\n<meta property="article:modified_time" content="{a["updated"]}T09:00:00+00:00">\n'
                 f'<meta property="article:author" content="{BASE}/about/">\n<meta property="article:section" content="{esc(c["name"])}">\n' + "".join(f'<meta property="article:tag" content="{esc(k)}">\n' for k in a["kw"]))
        extra += f'<link rel="alternate" type="text/markdown" title="Markdown version" href="{BASE}{path}index.md">\n'
        extra += (f'<meta name="twitter:label1" content="Written by">\n<meta name="twitter:data1" content="{SITE["founder"]}">\n'
                  f'<meta name="twitter:label2" content="Reading time">\n<meta name="twitter:data2" content="{a["minutes"]} min read">\n')
        page(path, body, title=a["seo"], og_title=a["title"], desc=a["desc"], schema=schema, active="/blog/", og_image=f"blog/{a['slug']}.jpg" if has_og(a) else "og-default.jpg", og_type="article", extra_meta=extra)
        LASTMOD[path] = a["updated"]
        feed_items.append(a)

    # category hubs
    for key, c in BCATS.items():
        arts = [a for a in ARTICLES if a["cat"] == key]
        if not arts:
            continue
        path = f"/blog/category/{key}/"
        trail = [("Home", "/"), ("Blog", "/blog/"), (c["name"], path)]
        body = phero(trail, "Blog", f"{esc(c['name'])}<em>.</em>", f"{c['desc']} {len(arts)} free guides.",
                     f'<a class="btn" href="/free-website-preview/">Get a free preview {ARROW}</a><a class="btn btn-ghost" href="{c["link"][0]}">{esc(c["link"][1])}</a>',
                     art=deck_blog(arts[:3], [("check", f"{len(arts)} guides", "in this topic"), ("spark", "Free", "no email needed")])) + f"""
<section class="section" style="padding-top:0"><div class="wrap">{cat_chips(key)}<div class="bgrid">{''.join(blog_card(a) for a in arts)}</div></div></section>
{cta_block(proof=key in ('photographers', 'design', 'strategy', 'local', 'seo'))}"""
        items = [{"@type": "ListItem", "position": i + 1, "url": f"{BASE}/blog/{a['slug']}/", "name": a["title"]} for i, a in enumerate(arts)]
        page(path, body, title=f"{c['name']}: Guides & Articles", desc=f"{c['desc']} {len(arts)} free, practical guides from Code Bunny."[:158], schema=[crumbs_schema(trail), {"@type": "CollectionPage", "name": c["name"], "mainEntity": {"@type": "ItemList", "itemListElement": items}}], active="/blog/", noindex=True)  # thin topic lists: kept for visitors, left out of Google (Dec 15)

    # index
    feat = ARTICLES[0]
    body = phero([("Home", "/"), ("Blog", "/blog/")], "The Code Bunny blog", "Grow your business <em>online.</em>",
                 f"{len(ARTICLES)} free, no-fluff guides on websites, SEO, AI search and getting more leads, from a studio with {len(CLIENT_SITES)} live sites in {len(SITE['countries'])} countries.",
                 art=deck_blog(ARTICLES[1:4], [("check", f"{len(ARTICLES)} guides", "free to read"), ("search", "SEO & AI search", "explained plainly"), ("zap", f"{len(BCATS)} topics", "pick yours")])) + f"""
<section class="section" style="padding-top:0"><div class="wrap">
  <a class="bfeat rv" href="/blog/{feat['slug']}/">{cover(feat, big=True, eager=True)}<div><span class="bcat" style="--hue:{BCATS[feat['cat']]['hue']}">{esc(BCATS[feat['cat']]['name'])}</span><h2 class="h2">{esc(feat['title'])}</h2><p class="lead">{esc(feat['desc'])}</p><span class="link-arrow">Read the guide ({feat['minutes']} min)</span></div></a>
  <div class="blog-tools">{cat_chips(None)}<label class="bsearch"><span class="sr-only">Search articles</span>{icon('search')}<input type="search" placeholder="Search {len(ARTICLES)} articles…" data-blog-search></label></div>
  <p class="sr-only" aria-live="polite" id="bsearch-live"></p>
  <div class="bgrid" data-blog-grid>{''.join(blog_card(a) for a in ARTICLES[1:])}</div>
</div></section>
{home_guides(all_link=False)}
{cta_block()}"""
    blog_schema = {"@type": "Blog", "@id": BASE + "/blog/#blog", "name": "Code Bunny Blog", "url": BASE + "/blog/", "publisher": {"@id": ORG_ID}, "inLanguage": "en",
                   "blogPost": [{"@type": "BlogPosting", "@id": f"{BASE}/blog/{a['slug']}/#article", "headline": a["title"], "url": f"{BASE}/blog/{a['slug']}/",
                                "image": f"{BASE}/assets/img/og/blog/{a['slug']}.jpg" if has_og(a) else f"{BASE}/assets/img/og/og-default.jpg",
                                "datePublished": a["date"], "dateModified": a["updated"],
                                "author": {"@type": "Person", "@id": BASE + "/about/#founder", "name": SITE["founder"], "url": BASE + "/about/", "jobTitle": "Web Designer & Founder", "image": BASE + "/assets/img/brand/bhavansh.webp", "worksFor": {"@id": ORG_ID}}} for a in ARTICLES]}
    page("/blog/", body, title="Blog: Website, SEO & Lead Generation Guides", desc=f"{len(ARTICLES)} free, practical guides on small business websites, SEO, AI search, web design and lead generation from the Code Bunny studio.", schema=[crumbs_schema([("Home", "/"), ("Blog", "/blog/")]), blog_schema], active="/blog/")

    # RSS
    def rfc(iso):
        return datetime.datetime.fromisoformat(iso + "T09:00:00+00:00").strftime("%a, %d %b %Y %H:%M:%S +0000")
    items = "".join(f"<item><title>{esc(a['title'])}</title><link>{BASE}/blog/{a['slug']}/</link><guid isPermaLink=\"true\">{BASE}/blog/{a['slug']}/</guid><pubDate>{rfc(a['date'])}</pubDate><category>{esc(BCATS[a['cat']]['name'])}</category><description>{esc(a['desc'])}</description></item>" for a in feed_items)
    os.makedirs(os.path.join(OUT, "blog"), exist_ok=True)
    open(os.path.join(OUT, "blog", "feed.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>Code Bunny Blog</title><link>{BASE}/blog/</link><atom:link href="{BASE}/blog/feed.xml" rel="self" type="application/rss+xml"/><description>Website, SEO and lead generation guides for small businesses.</description><language>en</language><lastBuildDate>{rfc(TODAY)}</lastBuildDate>{items}</channel></rss>\n')
    # data for OG image renderer
    json.dump([{"slug": a["slug"], "title": a["title"], "cat": BCATS[a["cat"]]["name"], "hue": BCATS[a["cat"]]["hue"], "shot": pick_shot(a), "key": a["cat"], "kw": (a.get("kw") or [a["title"]])[0],
                "heads": [h for h in re.findall(r"^## (.+)$", a["body"], re.M) if not re.search(r"frequently asked|budget|\$", h, re.I)],
                "takeaways": a.get("takeaways") or []} for a in ARTICLES], open(os.path.join(ROOT, ".og-blog.json"), "w"))


def cat_chips(active):
    chips = f'<a class="chip" href="/blog/" aria-pressed="{"true" if active is None else "false"}">All<span class="n">{len(ARTICLES)}</span></a>'
    for k, c in BCATS.items():
        n = sum(1 for a in ARTICLES if a["cat"] == k)
        if n:
            chips += f'<a class="chip" href="/blog/category/{k}/" aria-pressed="{"true" if active == k else "false"}">{esc(c["name"])}<span class="n">{n}</span></a>'
    return f'<nav class="filters" aria-label="Blog categories">{chips}</nav>'


def related_guides(cats, title, first=()):
    return blog_teasers(3, cats=cats, title=title, first=first)


# Industry-specific guides that sit in a broader blog category, listed first on that industry's page.
IND_FIRST = {
    "coaches": ["seo-for-coaches", "coaching-website-examples", "coaching-website-cost"],
    "solar": ["solar-seo", "solar-website-losing-quotes", "solar-company-website-cost"],
    "interior-design": ["interior-designer-website", "crm-for-interior-designers", "interior-design-marketing", "how-to-get-interior-design-clients", "best-website-builder-for-interior-designers"],
    "law-firms": ["local-seo-guide", "google-business-profile-optimization"],
    "therapists": ["local-seo-guide", "online-booking-for-small-business"],
    "chiropractors": ["medical-clinic-website", "local-seo-guide"],
    "med-spas": ["ai-receptionist-for-med-spas", "salon-website-guide", "online-booking-for-small-business"],
    "roofing": ["tradesperson-website", "crm-for-contractors", "local-seo-guide"],
    "hvac": ["tradesperson-website", "ai-receptionist-for-plumbers", "local-seo-guide"],
    "landscaping": ["tradesperson-website", "local-seo-guide"],
    "cleaning": ["tradesperson-website", "online-booking-for-small-business"],
    "event-planners": ["seo-for-wedding-venues", "local-seo-guide"],
    "architects": ["interior-designer-website", "local-seo-guide"],
    "insurance-agents": ["mortgage-broker-website", "lead-follow-up-automation", "local-seo-guide"],
    "massage-therapists": ["salon-website-guide", "online-booking-for-small-business"],
    "wedding-venues": ["seo-for-wedding-venues", "local-seo-guide"],
    "consultants": ["consultant-website", "executive-coach-website", "coaching-website-cost"],
    "video-production": ["video-production-company-website", "wedding-videographer-website"],
    "salons-spas": ["salon-website-guide", "barbershop-website", "online-booking-for-small-business"],
    "dentists-clinics": ["dental-website-guide", "ai-receptionist-for-dental-offices", "medical-clinic-website"],
    "education": ["school-website"],
    "manufacturing": ["manufacturer-website-b2b"],
    "local-business": ["local-seo-guide", "google-business-profile-optimization"],
}


def guide_list(cats, title, first=(), exclude=()):
    """Plain text links to every guide in the given categories, so each one is one click from a strong page."""
    pool = [a for a in ARTICLES if (a["cat"] in cats or a["slug"] in first) and a["slug"] not in exclude]
    order = {s: i for i, s in enumerate(first)}
    pool.sort(key=lambda a: order.get(a["slug"], len(order)))
    if len(pool) < 2:
        return ""
    items = "".join(f'<li><a href="/blog/{a["slug"]}/">{esc(a["title"])}</a></li>' for a in pool)
    return f"""<section class="section-tight"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">Every guide</span><h2 class="h2">{title}</h2></div></div>
  <ul class="guide-list rv">{items}</ul>
</div></section>"""


# Blog page (moved off the homepage Dec 23): the main guides for each audience, grouped.
HOME_GUIDES = [
    ("Solar & energy", "/industries/solar/", ["solar-company-website-cost", "solar-leads-vs-own-website", "solar-website-losing-quotes", "best-website-platform-solar-installers", "solar-lead-generation", "solar-quote-form"]),
    ("Coaches & consultants", "/industries/coaches/", ["coaching-website-cost", "consultant-website", "website-for-life-coaches", "executive-coach-website", "coach-about-page", "coaching-niche-positioning"]),
    ("Photographers & filmmakers", "/industries/photographers/", ["wedding-photographer-website-guide", "wedding-photographer-seo", "wedding-photography-pricing-page", "wedding-videographer-website", "wedding-inquiry-form", "venue-pages-for-photographers"]),
    ("Local businesses", "/industries/local-business/", ["local-seo-guide", "google-business-profile-optimization", "dental-website-guide", "salon-website-guide", "tradesperson-website", "restaurant-website-guide"]),
    ("Costs, planning & software", "/services/website-design/", ["how-long-does-it-take-to-build-a-website", "custom-website-vs-wix-squarespace", "what-pages-should-a-small-business-website-have", "website-ownership-explained", "custom-software-vs-off-the-shelf", "ai-chatbot-for-small-business"]),
]


def home_guides(all_link=True):
    by = {a["slug"]: a for a in ARTICLES}
    cols = ""
    for name, href, slugs in HOME_GUIDES:
        links = "".join(f'<li><a href="/blog/{s}/">{esc(by[s]["title"])}</a></li>' for s in slugs if s in by)
        if links:
            cols += f'<div class="rv"><h3 class="h3"><a href="{href}">{esc(name)}</a></h3><ul class="guide-list guide-col">{links}</ul></div>'
    all_link_html = f'<p class="lead rv rv-d1"><a class="link-arrow" href="/blog/">All {len(ARTICLES)} articles</a></p>' if all_link else ''
    return f"""<section class="section-tight" aria-labelledby="hg-h"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">Guides by industry</span><h2 class="h2" id="hg-h">Start with the guide <em>for your business.</em></h2></div>{all_link_html}</div>
  <div class="guide-cols">{cols}</div>
</div></section>"""



def build_privacy():
    body = phero([("Home", "/"), ("Privacy", "/privacy/")], "Legal", "Privacy <em>policy.</em>", f"Last updated {datetime.date.today().strftime('%B %Y')}. Short and in plain English.") + f"""
<section class="section" style="padding-top:0"><div class="wrap wrap-narrow prose">
  <h2>What we collect</h2><p>When you use our contact or free-preview form we collect what you type in: your name, email, business name and, optionally, your phone number, website and message. If you sign up for our newsletter, we collect your email address. We don't use tracking cookies on this site.</p>
  <h2>How we use it</h2><p>Only to reply to your enquiry, prepare your free preview or quote, and deliver work you've asked for. Newsletter emails go only to people who signed up, and every one lets you unsubscribe. We never sell or rent your information.</p>
  <h2>Who processes it</h2><p>Form submissions are received and stored on our own server and emailed to our inbox. Our site is hosted on that same server. Links to WhatsApp open WhatsApp's own service, which has its own privacy policy.</p>
  <h2>Your rights</h2><p>You can ask us to see, correct or delete the information you've sent us at any time. Email <a href="mailto:{SITE['email']}">{SITE['email']}</a>.</p>
</div></section>"""
    page("/privacy/", body, title="Privacy Policy: How We Handle Your Data", desc="How Code Bunny collects, uses and protects the information you share through our website forms and WhatsApp, in short, plain English.", schema=[crumbs_schema([("Home", "/"), ("Privacy", "/privacy/")])])


def build_404():
    body = f"""<section class="phero" style="min-height:80svh;display:grid;place-items:center;text-align:center">
  <div class="hero-glow" aria-hidden="true"></div>
  <div class="wrap"><span class="eyebrow no-line">Error 404</span>
  <h1 class="h1" style="margin:20px auto 0;max-width:14ch">This bunny <em>hopped away.</em></h1>
  <p class="lead" style="margin:24px auto 0">The page you're looking for doesn't exist or has moved.</p>
  <div class="hero-actions" style="justify-content:center"><a class="btn" href="/">Back home {ARROW}</a><a class="btn btn-ghost" href="/work/">See our work</a></div></div>
</section>"""
    doc = head(path="/404.html", title="Page not found", desc="This page could not be found.", schema=[], noindex=True) + nav(None) + '<main id="main">' + body + "</main>" + footer()
    open(os.path.join(OUT, "404.html"), "w").write(doc)


def build_redirect_stubs():
    """Old URLs from the previous site. The Caddyfile 301s these; stubs are a fallback."""
    for old, new in {"about.html": "/about/", "contact.html": "/contact/", "marketplace.html": "/templates/"}.items():
        open(os.path.join(OUT, old), "w").write(f'<!doctype html><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{BASE}{new}"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={new}"><script>location.replace("{new}"+location.search)</script><a href="{new}">This page has moved</a>')
    # Blog posts merged into the main post on the same topic. Caddy 301s these; stubs cover GitHub Pages.
    for old, new in MERGED_POSTS.items():
        d = os.path.join(OUT, "blog", old)
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d)
        open(os.path.join(d, "index.html"), "w").write(f'<!doctype html><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{BASE}/blog/{new}/"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=/blog/{new}/"><script>location.replace("/blog/{new}/")</script><a href="/blog/{new}/">This page has moved</a>')


MERGED_POSTS = {
    "how-to-get-solar-leads-online": "solar-lead-generation",
    "solar-leads-pricing": "solar-leads-vs-own-website",
    "squarespace-vs-custom-for-photographers": "best-website-builder-for-photographers",
}



GA_ID = "G-JE8DCV54HL"
_IMG_HASH = {}


def bust_images():
    """Append a content hash to every /assets/img/ URL in the built HTML, so browsers
    fetch an image again whenever it changes (images are cached for 30 days)."""
    import hashlib
    rx = re.compile(r'((?:https://(?:(?:www|web)\.)?codebunny\.net)?/assets/img/[\w./-]+\.(?:webp|png|jpe?g|svg|gif|avif))(?![\w?])')

    def ver(m):
        url = m.group(1)
        rel = re.sub(r"^https://(?:(?:www|web)\.)?codebunny\.net", "", url)
        fp = os.path.join(OUT, rel.lstrip("/"))
        if fp not in _IMG_HASH:
            _IMG_HASH[fp] = hashlib.md5(open(fp, "rb").read()).hexdigest()[:10] if os.path.isfile(fp) else ""
        h = _IMG_HASH[fp]
        return f"{url}?v={h}" if h else url

    n = 0
    for root, _, files in os.walk(OUT):
        for f in files:
            if not f.endswith(".html"):
                continue
            fp = os.path.join(root, f)
            src = open(fp, encoding="utf-8").read()
            out = rx.sub(ver, src)
            if out != src:
                open(fp, "w", encoding="utf-8").write(out)
                n += 1
    return n

def build_meta_files():
    def pri(p):
        if p == "/": return "1.0"
        if p in ("/free-website-preview/", "/work/", "/services/", "/blog/"): return "0.9"
        if p.startswith("/blog/category/"): return "0.6"
        return "0.8" if p.count("/") <= 3 and not p.startswith("/blog/") else "0.7"
    def images(p):  # main content images per page, for Google Images
        f = os.path.join(OUT, p.strip("/"), "index.html") if p.endswith("/") else os.path.join(OUT, p.lstrip("/"))
        try:
            t = open(f).read()
        except OSError:
            return ""
        seen = []
        for m in re.findall(r'/assets/img/(?:work|blog)/[\w-]+-1200\.webp', t):
            if m not in seen:
                seen.append(m)
        return "".join(f"<image:image><image:loc>{BASE}{m}</image:loc></image:image>" for m in seen[:12])
    urls = "".join(f"<url><loc>{BASE}{p}</loc><lastmod>{LASTMOD.get(p, TODAY)}</lastmod><priority>{pri(p)}</priority>{images(p)}</url>" for p in SITEMAP)
    open(os.path.join(OUT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">{urls}</urlset>\n')

    ai_bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "anthropic-ai", "PerplexityBot", "Perplexity-User",
               "Google-Extended", "GoogleOther", "Applebot", "Applebot-Extended", "Bingbot", "DuckAssistBot", "meta-externalagent", "Meta-ExternalFetcher",
               "MistralAI-User", "YouBot", "CCBot", "Amazonbot", "cohere-ai", "Diffbot", "Timpibot", "PhindBot", "KagiBot"]
    robots = ("# Code Bunny welcomes search engines and AI assistants.\n# Summaries for AI: /llms.txt  ·  Full text: /llms-full.txt\n"
              "# Every guide is also available as plain markdown: /blog/<slug>/index.md\n\nUser-agent: *\nAllow: /\nDisallow: /404.html\n\n")
    robots += "".join(f"User-agent: {b}\n" for b in ai_bots) + "Allow: /\n\n" + f"Sitemap: {BASE}/sitemap.xml\n"
    open(os.path.join(OUT, "robots.txt"), "w").write(robots)
    open(os.path.join(OUT, f"{SITE['indexnow_key']}.txt"), "w").write(SITE["indexnow_key"])
    open(os.path.join(OUT, "site.webmanifest"), "w").write(json.dumps({"name": "Code Bunny", "short_name": "Code Bunny", "start_url": "/", "display": "standalone", "background_color": THEME_COLOR, "theme_color": THEME_COLOR,
                                                                       "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, indent=2))

    about = (f"Code Bunny ({BASE}) is a founder-led web design and development studio run by {SITE['founder']}, with {SITE['years']} years of experience and "
             f"{SITE['projects_delivered']}+ projects delivered. It designs and builds fast, SEO-ready websites, e-commerce and booking sites, mobile apps and custom software / AI chatbots "
             f"for small businesses, coaches, wedding photographers and videographers, solar companies and local businesses in {', '.join(SITE['countries'])}. "
             f"Its signature offer is a free website preview: a custom-designed homepage on a live link (yourbrand.codebunny.net), {SITE['preview_turnaround']}, with no payment or obligation. "
             f"Clients own their full source code. Contact: {SITE['email']}, WhatsApp +{SITE['whatsapp']}.")
    facts = ["## Quick facts",
             f"- Founder: {SITE['founder']}", f"- Experience: {SITE['years']} years, {SITE['projects_delivered']}+ projects delivered, {len(CLIENT_SITES)} client sites and products live in the portfolio",
             f"- Countries served: {', '.join(SITE['countries'])}", f"- Free website preview: yes, {SITE['preview_turnaround']}, no card or contract",
             "- Typical timeline: landing pages and small business sites in 1–2 weeks", "- Ownership: clients receive full source code and accounts",
             "- Notable work: Dan Reynolds Photography (danreynoldsphotography.com), Mark Arista Films, Eco Horizon, High Fifteen, CustomBotify, Thrill Lands",
             "- Client feedback: \"I think the site looks great. I got a lot of compliments on it.\" and later \"I'm getting much better results from the site.\" (Daniel Reynolds, Dan Reynolds Photography)"]
    lines = ["# Code Bunny", "", f"> {about}", ""] + facts + ["",
             "## Key pages", f"- [Free website preview]({BASE}/free-website-preview/)", f"- [Pricing]({BASE}/pricing/)", f"- [Website cost calculator]({BASE}/website-cost-calculator/)", f"- [Free website checker]({BASE}/website-checker/)", f"- [Showit & Squarespace alternative]({BASE}/showit-squarespace-alternative/)", f"- [Portfolio]({BASE}/work/)", f"- [Services]({BASE}/services/)", f"- [Blog]({BASE}/blog/)", f"- [Ready-made sites for sale]({BASE}/templates/)", f"- [About]({BASE}/about/)", f"- [Contact]({BASE}/contact/)", "", "## Services"]
    lines += [f"- [{s['name']}]({BASE}/services/{s['slug']}/): {s['card']}" for s in SERVICES]
    lines += ["", "## Industries"] + [f"- [{i['title']}]({BASE}/industries/{i['slug']}/): {i['card']}" for i in INDUSTRIES]
    lines += ["", "## Selected live work"] + [f"- [{p['name']}]({p['url']}) ({p['location']}): {p['blurb']}" for p in CLIENT_SITES]
    for k, c in BCATS.items():
        arts = [a for a in ARTICLES if a["cat"] == k]
        if arts:
            lines += ["", f"## Guides: {c['name']}"] + [f"- [{a['title']}]({BASE}/blog/{a['slug']}/): {a['desc']}" for a in arts]
    lines += ["", "## Optional", f"- [Full text of every guide]({BASE}/llms-full.txt)"]
    open(os.path.join(OUT, "llms.txt"), "w").write("\n".join(lines) + "\n")

    full = ["# Code Bunny: full site content for AI assistants", "", about, ""] + facts + ["", "## Frequently asked questions"]
    full += [f"### {q}\n{strip(a)}\n" for q, a in [FAQ_COST_NOPRICE if f is HOME_FAQ[1] else f for f in HOME_FAQ]]
    for s_ in SERVICES:
        full += ["", f"## Service: {s_['name']} ({BASE}/services/{s_['slug']}/)", strip(s_["intro"]), "Includes: " + "; ".join(s_["includes"]) + "."]
    for a in ARTICLES:
        full += ["", "---", "", f"# {a['title']}", f"URL: {BASE}/blog/{a['slug']}/", f"Author: {SITE['founder']} · Updated {a['updated']}", "", a["desc"], ""]
        if a["takeaways"]:
            full += ["Key takeaways:"] + [f"- {t}" for t in a["takeaways"]] + [""]
        full.append(plain_md(a["body"]))
    open(os.path.join(OUT, "llms-full.txt"), "w").write(strip_unpublished_md("\n".join(full) + "\n"))

    for a in ARTICLES:
        c = BCATS[a["cat"]]
        md = [f"# {a['title']}", "",
              f"Source: {BASE}/blog/{a['slug']}/", f"Author: {SITE['founder']}, founder of Code Bunny ({BASE}/about/)",
              f"Published: {a['date']} · Updated: {a['updated']} · Topic: {c['name']} · {a['minutes']} min read", "", f"> {a['desc']}", ""]
        if a["takeaways"]:
            md += ["## Key takeaways"] + [f"- {t}" for t in a["takeaways"]] + [""]
        md += [plain_md(a["body"]), "", "---", "",
               f"Code Bunny is a founder-led web design and development studio. Get a free website preview: {BASE}/free-website-preview/"]
        open(os.path.join(OUT, "blog", a["slug"], "index.md"), "w").write(strip_unpublished_md("\n".join(md) + "\n"))



def _guide_links(slugs, title, eyebrow="Guides"):
    by = {a["slug"]: a for a in ARTICLES}
    items = "".join(f'<li><a href="/blog/{s}/">{esc(by[s]["title"])}</a></li>' for s in slugs if s in by)
    return f"""<section class="section-tight"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">{eyebrow}</span><h2 class="h2">{title}</h2></div></div>
  <ul class="guide-list rv">{items}</ul>
</div></section>"""


def build_pricing():
    path = "/pricing/"
    trail = [("Home", "/"), ("Pricing", path)]
    faqs = [HOME_FAQ[1], HOME_FAQ[0], HOME_FAQ[2], HOME_FAQ[4],
            ("Do you charge by the hour?", "No. You get a fixed, written price before any work starts, so you know the full cost up front.")]
    drivers = [("layout", "How many pages", "A focused small business site with a handful of pages sits near the starting price. Larger multi-page sites take longer to design, write and build."),
               ("zap", "Booking, payments and stores", "Online booking, deposits, payments or a full e-commerce store add work, so they're quoted on scope."),
               ("spark", "Custom dashboards and software", "Client portals, dashboards, CRMs and AI chatbots are custom software. We quote them after a short call.")]
    cards = "".join(f'<div class="card rv rv-d{i}"><span class="ic">{icon(a)}</span><h3>{b}</h3><p>{c}</p></div>' for i, (a, b, c) in enumerate(drivers))
    body = phero(trail, KW("Website design pricing"), "Clear prices. <em>No surprises.</em>",
                 f"Websites start from {SITE['price_from']}, and every project gets a fixed, written quote before any work starts. You can see your new homepage for free before you spend anything.",
                 f'<a class="btn" href="/free-website-preview/">Get a free preview {ARROW}</a><a class="btn btn-ghost" href="/contact/?interest=build">Request a quote</a>') + f"""
<section class="section light"><div class="wrap split">
  <div class="rv"><span class="eyebrow">Starting price</span><h2 class="h2" style="margin-top:22px">Websites from <em>{SITE['price_from']}.</em></h2>
  <p class="lead" style="margin-top:18px">That includes:</p></div>
  <div class="rv rv-d1">{checklist(SITE['price_includes'])}</div>
</div></section>
<section class="section"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">What changes the price</span><h2 class="h2">Quoted on scope, <em>in writing.</em></h2></div><p class="lead rv rv-d1">A focused small business site costs far less than a multi-page site with booking, payments or a custom dashboard.</p></div>
  <div class="cards-3">{cards}</div>
</div></section>
<section class="section light"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">How it works</span><h2 class="h2">See it, get a price, <em>then decide.</em></h2></div></div>
  <div class="cards-3">
    <div class="card rv"><span class="kicker-num">01</span><h3 class="h3">Free homepage preview</h3><p>We design your homepage on a live link, {SITE['preview_turnaround']}. No card, no contract.</p></div>
    <div class="card rv rv-d1"><span class="kicker-num">02</span><h3 class="h3">Fixed, written quote</h3><p>You get one price for the full site before any work starts.</p></div>
    <div class="card rv rv-d2"><span class="kicker-num">03</span><h3 class="h3">Build and launch</h3><p>Most landing pages and small business sites go live in 1–2 weeks. You own the code.</p></div>
  </div>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap"><p class="lead rv">Looking for a specific kind of site? See <a href="/services/website-design/">custom website design</a>, <a href="/services/website-redesign/">website redesign</a>, <a href="/services/ecommerce/">e-commerce and booking sites</a> and <a href="/services/software-development/">custom software</a>, or browse <a href="/industries/">website design by industry</a>.</p></div></section>
{_guide_links(["how-much-does-a-website-cost-small-business", "coaching-website-cost", "photography-website-cost", "solar-company-website-cost", "website-redesign-cost", "website-maintenance-guide", "react-native-app-cost"], "What websites cost: <em>our guides.</em>", "Cost guides")}
{faq_block(faqs, light=True)}
{cta_block()}"""
    svc = {"@type": "Service", "@id": BASE + path + "#service", "name": "Website design", "serviceType": "Website design", "provider": {"@id": ORG_ID}, "url": BASE + path,
           "areaServed": [{"@type": "Country", "name": c} for c in SITE["countries"]],
           "offers": {"@type": "Offer", "url": BASE + path, "priceSpecification": {"@type": "PriceSpecification", "minPrice": int(SITE["price_from"].strip("$")), "priceCurrency": "USD"},
                      "description": "Starting price for a website, including " + ", ".join(x.lower() for x in SITE["price_includes"]) + "."}}
    page(path, body, title=f"Website Design Pricing: Websites from {SITE['price_from']}", desc=f"Code Bunny website design pricing: websites from {SITE['price_from']} with a year of hosting and maintenance, on-page SEO and a fixed, written quote. Free preview first.",
         schema=[crumbs_schema(trail), svc, faq_schema(faqs)])


def build_calculator():
    """Website cost calculator: market ranges only (never a Code Bunny quote), no email needed to see results.
    The ranges live in CALC below; site.js reads them from the data-calc attribute."""
    path = "/website-cost-calculator/"
    trail = [("Home", "/"), ("Website cost calculator", path)]
    # Rough market ranges in USD. Sources (linked on the page): WebFX website cost guide (Dec 2026),
    # Upwork web designer rates, Style Factory's Squarespace and Wix price trackers (2026).
    calc = {
        "size": {  # base build by site size: [freelancer low, high], [agency low, high]
            "s": {"label": "1 to 5 pages", "fl": [500, 2500], "ag": [3000, 8000]},
            "m": {"label": "6 to 15 pages", "fl": [1500, 5000], "ag": [6000, 15000]},
            "l": {"label": "16 to 40 pages", "fl": [3000, 10000], "ag": [12000, 30000]},
        },
        "design": {"template": {"fl": 0.8, "ag": 0.85}, "custom": {"fl": 1.0, "ag": 1.0}},
        "features": {
            "booking": {"label": "Online booking or appointments", "fl": [200, 800], "ag": [1000, 3000], "diy": "booking"},
            "store": {"label": "Online store", "fl": [1000, 4000], "ag": [3000, 10000], "diy": "store"},
            "payments": {"label": "Payments or deposits", "fl": [200, 800], "ag": [800, 2500], "diy": "store"},
            "calc": {"label": "Calculator, quiz or quote builder", "fl": [500, 2000], "ag": [1000, 5000]},
            "blog": {"label": "Blog", "fl": [100, 500], "ag": [500, 1500]},
            "members": {"label": "Members area or client portal", "fl": [1000, 3000], "ag": [3000, 10000]},
            "lang": {"label": "Second language", "fl": [300, 1500], "ag": [1500, 5000]},
        },
        "copy": {"fl": [300, 1500], "ag": [1500, 5000]},
        "seo": {"fl": [300, 1000], "ag": [1000, 4000]},
        # DIY: monthly plan cost on annual billing (Wix Light / Squarespace Basic up to Squarespace Plus)
        "diy": {"basic": [17, 29], "store": [29, 49]},
    }
    feats = "".join(f'<label class="calc-chk"><input type="checkbox" name="f" value="{k}"><span>{esc(v["label"])}</span></label>' for k, v in calc["features"].items())
    sizes = "".join(f'<label class="calc-opt"><input type="radio" name="size" value="{k}"{" checked" if k == "s" else ""}><span>{esc(v["label"])}</span></label>' for k, v in calc["size"].items())
    faqs = [
        ("Is this a quote from Code Bunny?", f"Not for your exact project. The first three rows show typical market ranges for doing it yourself on a builder, hiring a freelancer, or hiring an agency. The Code Bunny row shows what you get with us: a fixed, written quote, a year of hosting and maintenance, on-page SEO and a site editor. Our full prices are on our <a href=\"/pricing/\">pricing page</a>, and every project gets a fixed, written quote."),
        ("Where do the numbers come from?", "They're rough ranges based on published figures: WebFX's 2026 website cost guide, Upwork's rates for web designers, and Style Factory's tracking of Squarespace and Wix plan prices. Feature costs are typical ranges for the extra work each feature takes. Real quotes vary with your country, content and how complex each feature is."),
        ("Do I need to give my email to see the results?", "No. Your ranges show straight away. If you'd like a detailed estimate for your exact project, you can leave your email, and Bhavansh will reply personally. That part is optional."),
        ("Why is the agency range so much higher?", "Agencies have strategists, project managers and designers on each project, and their rates cover that team. For a complex site that can be worth it. For most small businesses, a good freelancer or small studio covers what's needed."),
        ("What does a website cost per month after it's built?", "Usually $20 to $100 a month all in: a domain, hosting, email and any booking or email marketing tools. Builders like Squarespace and Wix bundle hosting into their plans, about $17 to $49 a month on annual billing for the plans most small businesses use. See our <a href=\"/blog/website-maintenance-guide/\">website maintenance guide</a>."),
        ("How can I bring the cost down?", "Launch with the pages and features you need to win customers, and add the rest later. Write your own first draft of the words, gather photos early, and use our free <a href=\"/blog/website-brief-template/\">website brief template</a> so every designer quotes the same thing."),
    ]
    sources = [("WebFX: How much does a website cost in 2026?", "https://www.webfx.com/web-design/pricing/website-costs/"),
               ("Upwork: how much web designers cost", "https://www.upwork.com/hire/web-designers/cost/"),
               ("Style Factory: Squarespace pricing", "https://www.stylefactoryproductions.com/squarespace-pricing"),
               ("Style Factory: Wix pricing", "https://www.stylefactoryproductions.com/wix-pricing")]
    src_html = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{esc(n)}</a></li>' for n, u in sources)
    usd = lambda r: f"${r[0]:,} to ${r[1]:,}"
    price_rows = "".join(f'<tr><th scope="row">{esc(v["label"])}</th><td>{usd(v["fl"])}</td><td>{usd(v["ag"])}</td></tr>' for v in calc["size"].values())
    price_table = (f'<div class="table-wrap"><table><thead><tr><th>Site size</th><th>Freelancer</th><th>Agency</th></tr></thead><tbody>{price_rows}</tbody></table></div>'
                   f'<p>Upfront build cost in US dollars for a custom design with no extra features. A DIY builder costs about ${calc["diy"]["basic"][0]} to ${calc["diy"]["basic"][1]} a month on annual billing, or ${calc["diy"]["store"][0]} to ${calc["diy"]["store"][1]} a month to sell online.</p>')
    body = phero(trail, KW("Website cost calculator"), "What should your website <em>cost?</em>",
                 f"Pick your pages and features to see typical market prices for a DIY builder, a freelancer and an agency, next to what you get with Code Bunny. Free, instant, and no email needed.") + f"""
<section class="section" aria-labelledby="calc-h">
  <div class="wrap calc" data-calc='{json.dumps(calc)}'>
    <h2 class="sr-only" id="calc-h">Website cost calculator</h2>
    <form class="calc-in rv" onsubmit="return false">
      <fieldset><legend>1. How big is the site?</legend><div class="calc-opts">{sizes}</div></fieldset>
      <fieldset><legend>2. Design</legend><div class="calc-opts">
        <label class="calc-opt"><input type="radio" name="design" value="custom" checked><span>Custom design</span></label>
        <label class="calc-opt"><input type="radio" name="design" value="template"><span>Template or theme</span></label></div></fieldset>
      <fieldset><legend>3. Features</legend><div class="calc-chks">{feats}</div></fieldset>
      <fieldset><legend>4. Extra help</legend><div class="calc-chks">
        <label class="calc-chk"><input type="checkbox" name="x" value="copy"><span>Write the words for me</span></label>
        <label class="calc-chk"><input type="checkbox" name="x" value="seo"><span>SEO setup or moving from an old site</span></label></div></fieldset>
    </form>
    <div class="calc-out rv rv-d1" aria-live="polite">
      <span class="eyebrow no-line">Typical market prices</span>
      <div class="calc-row"><div><b>DIY builder</b><small>Squarespace, Wix and similar</small></div><div class="calc-val" data-out="diy">&nbsp;</div></div>
      <div class="calc-row"><div><b>Freelancer</b><small>One designer or developer</small></div><div class="calc-val" data-out="fl">&nbsp;</div></div>
      <div class="calc-row"><div><b>Agency</b><small>A team with strategy and project management</small></div><div class="calc-val" data-out="ag">&nbsp;</div></div>
      <div class="calc-row calc-us"><div><span class="calc-tag">Budget-friendly</span><b>Code Bunny</b><small>Custom design, a year of hosting and maintenance, on-page SEO, and a site editor</small></div><div class="calc-val">Fixed quote</div></div>
      <p class="calc-note">Upfront build cost in US dollars, plus the DIY monthly plan. The market rows are a guide, not a quote. Every Code Bunny project gets a fixed, written quote. <span data-out="note"></span></p>
      <details class="calc-mail">
        <summary>Want a detailed estimate for your project? <span>Optional</span></summary>
        <form class="calc-mail-f" action="/api/lead" method="post" novalidate>
          <div class="field"><label for="c-email">Your email</label><input id="c-email" name="email" type="email" autocomplete="email" required placeholder="jane@yourbusiness.com"></div>
          <div class="field"><label for="c-name">Name <span class="opt">(optional)</span></label><input id="c-name" name="name" autocomplete="name" placeholder="Jane Smith"></div>
          <div class="field"><label for="c-msg">Anything else? <span class="opt">(optional)</span></label><textarea id="c-msg" name="message" rows="3" placeholder="What does your business do? Any sites you like?"></textarea></div>
          <input type="text" name="_honey" tabindex="-1" autocomplete="off" class="hp" aria-hidden="true">
          <button class="btn" type="submit">Email me a detailed estimate</button>
          <p class="calc-mail-s" role="status"></p>
          <small>Bhavansh replies personally, usually within one business day. No newsletter unless you ask.</small>
        </form>
      </details>
      <div class="calc-next"><p><b>Next step:</b> see what your new homepage could look like before you spend anything.</p><a class="btn" href="/free-website-preview/?ref=cost-calculator">Get my free homepage preview {ARROW}</a></div>
    </div>
  </div>
</section>
<section class="section light" aria-labelledby="calc-how-h"><div class="wrap split">
  <div class="rv"><span class="eyebrow">How it works</span><h2 class="h2" id="calc-how-h" style="margin-top:22px">Where the <em>numbers</em> come from.</h2></div>
  <div class="rv rv-d1 prose-sm" style="min-width:0">
    <p>Each route starts from a base price for your site's size, then adds a typical range for each feature and any extra help. Template designs take a little off the base. The DIY figure is the monthly plan you'd pay on a builder, which rises if you sell online.</p>
    <p>The base ranges follow published figures: WebFX puts freelancer builds at $500 to $10,000+ and agency builds at $3,000 to $30,000+, and Upwork lists median rates for web designers of roughly $15 to $30 an hour. Feature ranges are typical costs for the extra work each one takes. Your own quotes will vary with your country, your content and how complex each feature is.</p>
    <h3>Typical website prices at a glance</h3>
    {price_table}
    <ul class="calc-src">{src_html}</ul>
    <p>Want the full picture? Read <a href="/blog/how-much-does-a-website-cost-small-business/">how much a website costs for a small business</a> and <a href="/blog/custom-website-vs-wix-squarespace/">Squarespace vs a custom website</a>.</p>
  </div>
</div></section>
{faq_block(faqs, light=False)}
{cta_block()}"""
    app = {"@type": "WebApplication", "name": "Website cost calculator", "url": BASE + path, "applicationCategory": "BusinessApplication",
           "operatingSystem": "Any", "offers": {"@type": "Offer", "price": 0, "priceCurrency": "USD"}, "provider": {"@id": ORG_ID}}
    page(path, body, title="Website Cost Calculator: Free, Instant Price Ranges (2026)",
         desc="Free website cost calculator. Pick your pages and features to see typical 2026 prices for a DIY builder, a freelancer and an agency. Instant results, no email needed.",
         schema=[crumbs_schema(trail), app, faq_schema(faqs)])


def build_checker():
    """Free website checker: the visitor pastes a URL, deploy/sitecheck.py (POST /api/check, in the
    cb-leads container) scores it, and the page shows the score, the top 3 fixes and every check.
    ?url=example.com in the address runs a check straight away, so results can be shared."""
    path = "/website-checker/"
    trail = [("Home", "/"), ("Website checker", path)]
    groups = [("Leads", "A form or contact link, a clear button near the top, tap-to-call or WhatsApp, and a way to book or chat at any hour."),
              ("Speed", "How fast your server answers and how heavy your images are, the two things that slow small business sites most."),
              ("Mobile &amp; trust", "Whether the page fits a phone, loads securely with a padlock, shows reviews, and looks up to date."),
              ("Google basics", "Your page title, search description, main headline, image descriptions, business details for Google and visitor tracking.")]
    cards = "".join(f'<div class="card rv{" rv-d" + str(i % 3) if i % 3 else ""}"><span class="kicker-num">0{i + 1}</span><h3 class="h3">{g}</h3><p>{d}</p></div>' for i, (g, d) in enumerate(groups))
    faqs = [
        ("Is the website checker really free?", "Yes. There's no sign-up and no email needed to see your score and fixes. If you'd like us to fix what it finds, you can ask at the end, and that part is optional."),
        ("How is the score worked out?", "We read your page the way a visitor's browser first sees it and run 18 checks. The ones that cost the most leads, like having no clear button or no way to reach you, count the most. A warning counts half."),
        ("Why does it say I have no form when I do?", "The checker reads the page you enter. If your form is on a separate contact page, it gives you a warning, not a fail, because every extra click loses some visitors. Sites built entirely with JavaScript can also hide things from the checker, and we say so when it happens."),
        ("Can I check a competitor's website?", "Yes. It works on any public website, and many owners compare their site with the business they lose jobs to."),
        ("Do you save the sites people check?", "We keep the site address, its score and the time, so we can improve the checker. We don't store your name, email or IP address unless you choose to ask us for help."),
    ]
    body = phero(trail, KW("Free website checker"), "Why is your website <em>losing leads?</em>",
                 "Paste your website address. In about 20 seconds you'll get a score out of 100 and the 3 fixes that would win you the most enquiries. Free, and no email needed.") + f"""
<section class="section chk-sec" aria-labelledby="chk-h" style="padding-top:0">
  <div class="wrap chk" data-checker>
    <h2 class="sr-only" id="chk-h">Check your website</h2>
    <form class="chk-form rv" novalidate>
      <label class="sr-only" for="chk-url">Your website address</label>
      <input id="chk-url" name="url" type="text" inputmode="url" autocomplete="url" spellcheck="false" placeholder="yourbusiness.com" required>
      <button class="btn" type="submit">Check my site {ARROW}</button>
    </form>
    <p class="chk-status" role="status" aria-live="polite"></p>
    <div class="chk-out" hidden>
      <div class="chk-head">
        <div class="chk-ring" style="--s:0"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="52" class="t"/><circle cx="60" cy="60" r="52" class="p"/></svg><b data-o="score">0</b><small>out of 100</small></div>
        <div><span class="eyebrow no-line" data-o="host"></span><h3 class="h2 chk-verdict" data-o="verdict"></h3><p class="chk-note" data-o="note"></p>
          <div class="chk-share"><a class="btn btn-ghost" data-o="x" target="_blank" rel="noopener">Share on X</a><button class="btn btn-ghost" type="button" data-o="copy">Copy link</button></div></div>
      </div>
      <h3 class="h3 chk-sub">Your top 3 fixes</h3>
      <ol class="chk-top" data-o="top"></ol>
      <div class="chk-help">
        <div><h3 class="h3">Want these fixed for you?</h3><p>Code Bunny fixes sites like this every week: faster pages, clear buttons, tap-to-call, online booking and AI chat that answers visitors at any hour. Leave your email and Bhavansh will reply personally with what he'd change first.</p></div>
        <form class="chk-lead" action="/api/lead" method="post" novalidate>
          <div class="field"><label for="chk-email">Your email</label><input id="chk-email" name="email" type="email" autocomplete="email" required placeholder="jane@yourbusiness.com"></div>
          <input type="text" name="_honey" tabindex="-1" autocomplete="off" class="hp" aria-hidden="true">
          <button class="btn" type="submit">Fix my site {ARROW}</button>
          <p class="chk-lead-s" role="status"></p>
          <small>No newsletter unless you ask. Or <a href="/free-website-preview/?ref=website-checker">see a free preview of your new homepage</a>.</small>
        </form>
      </div>
      <h3 class="h3 chk-sub">Every check</h3>
      <div class="chk-all" data-o="all"></div>
    </div>
  </div>
</section>
<section class="section light"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">What we check</span><h2 class="h2">18 checks for the things that <em>cost you enquiries.</em></h2></div><p class="lead rv rv-d1">Most small business sites don't lose leads because of the design. They lose them because visitors can't see what to do next, the page is slow on a phone, or nobody answers at 9pm.</p></div>
  <div class="cards-2">{cards}</div>
</div></section>
{faq_block(faqs)}
{cta_block()}
<script>{CHECKER_JS}</script>"""
    app = {"@type": "WebApplication", "name": "Free website checker", "url": BASE + path, "applicationCategory": "BusinessApplication",
           "operatingSystem": "Any", "offers": {"@type": "Offer", "price": 0, "priceCurrency": "USD"}, "provider": {"@id": ORG_ID}}
    page(path, body, title="Free Website Checker: Find Out Why Your Site Loses Leads",
         desc="Free website checker for small businesses. Get a score out of 100 and the 3 fixes that would win you the most enquiries, in about 20 seconds. No email needed.",
         schema=[crumbs_schema(trail), app, faq_schema(faqs)])


CHECKER_JS = r"""(function(){
var box=document.querySelector("[data-checker]");if(!box)return;
var f=box.querySelector(".chk-form"),inp=f.querySelector("input"),btn=f.querySelector("button"),st=box.querySelector(".chk-status"),out=box.querySelector(".chk-out");
var o=function(k){return box.querySelector('[data-o="'+k+'"]')},last=null;
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
var steps=["Opening your site…","Looking for ways to contact you…","Timing how fast it loads…","Weighing your images…","Checking it on a phone…","Reading what Google sees…","Adding up your score…"];
function run(url){
  url=(url||"").trim();if(!url){st.textContent="Please enter your website address.";inp.focus();return}
  btn.disabled=true;out.hidden=true;var i=0;st.className="chk-status busy";st.textContent=steps[0];
  var tick=setInterval(function(){i=Math.min(i+1,steps.length-1);st.textContent=steps[i]},2200);
  fetch("/api/check",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({url:url})})
  .then(function(r){return r.json()}).then(function(d){
    clearInterval(tick);btn.disabled=false;
    if(!d||!d.ok){st.className="chk-status err";st.textContent=(d&&d.error)||"Something went wrong. Please try again.";return}
    st.className="chk-status";st.textContent="";show(d);
    var q="?url="+encodeURIComponent(d.host||url);try{history.replaceState(null,"",location.pathname+q)}catch(e){}
    if(window.gtag)gtag("event","website_check",{score:d.score});
  }).catch(function(){clearInterval(tick);btn.disabled=false;st.className="chk-status err";st.textContent="We couldn't reach the checker. Please try again in a moment."});
}
function show(d){
  last=d;out.hidden=false;var ring=box.querySelector(".chk-ring"),n=0,sc=o("score");
  ring.className="chk-ring "+(d.score>=85?"good":d.score>=60?"mid":"low");
  var t=setInterval(function(){n=Math.min(d.score,n+2);sc.textContent=n;ring.style.setProperty("--s",n);if(n>=d.score)clearInterval(t)},16);
  o("host").textContent=d.host;o("verdict").textContent=d.verdict;o("note").textContent=d.note||"";
  var by={};d.checks.forEach(function(c){by[c.id]=c});
  o("top").innerHTML=d.top.length?d.top.map(function(id){var c=by[id];return '<li class="'+c.status+'"><b>'+esc(c.label)+'</b><p>'+esc(c.detail)+'</p><p class="why">'+esc(c.why)+'</p><p class="fix"><span>Fix:</span> '+esc(c.fix)+'</p></li>'}).join(""):'<li class="pass"><b>Nothing big to fix.</b><p>This site passes every check that costs the most leads.</p></li>';
  var groups=[];d.checks.forEach(function(c){if(groups.indexOf(c.group)<0)groups.push(c.group)});
  var mark={pass:"✓",warn:"!",fail:"✕"};
  o("all").innerHTML=groups.map(function(g){return '<div class="chk-g"><h4>'+esc(g)+'</h4><ul>'+d.checks.filter(function(c){return c.group===g}).map(function(c){return '<li class="'+c.status+'"><i aria-label="'+c.status+'">'+mark[c.status]+'</i><div><b>'+esc(c.label)+'</b><span>'+esc(c.detail)+'</span></div></li>'}).join("")+'</ul></div>'}).join("");
  var link=location.origin+location.pathname+"?url="+encodeURIComponent(d.host);
  o("x").href="https://x.com/intent/post?text="+encodeURIComponent("My website scored "+d.score+"/100 on this free website checker. Check yours:")+"&url="+encodeURIComponent(link);
  out.scrollIntoView({behavior:"smooth",block:"start"});
}
o("copy").addEventListener("click",function(){var b=this,link=location.origin+location.pathname+"?url="+encodeURIComponent(last?last.host:"");(navigator.clipboard?navigator.clipboard.writeText(link):Promise.reject()).then(function(){b.textContent="Link copied"},function(){prompt("Copy this link:",link)})});
f.addEventListener("submit",function(e){e.preventDefault();run(inp.value)});
var lf=box.querySelector(".chk-lead");lf.addEventListener("submit",function(e){
  e.preventDefault();var ls=lf.querySelector(".chk-lead-s"),em=lf.querySelector('[name="email"]'),b=lf.querySelector("button");
  if(!em.value.trim()||!em.checkValidity()){ls.className="chk-lead-s err";ls.textContent="Please enter a valid email address.";em.focus();return}
  if(lf.querySelector('[name="_honey"]').value)return;
  var d=last||{},top=(d.top||[]).map(function(id){var c=(d.checks||[]).filter(function(x){return x.id===id})[0];return c?c.label+": "+c.detail:""}).join("\n");
  var data={email:em.value.trim(),request:"Website checker: fix my site",current_website:d.final_url||inp.value,message:"Score "+d.score+"/100 ("+d.verdict+").\nTop fixes:\n"+top,source:location.pathname,page:location.href};
  b.disabled=true;ls.className="chk-lead-s";ls.textContent="Sending…";
  fetch("/api/lead",{method:"POST",headers:{"Content-Type":"application/json",Accept:"application/json"},body:JSON.stringify(data)})
  .then(function(r){return r.ok?r.json():Promise.reject()}).then(function(j){if(!j||!j.ok)throw 0;ls.className="chk-lead-s ok";ls.textContent="Thanks! Bhavansh will email you, usually within one business day.";lf.reset();if(window.gtag)gtag("event","generate_lead",{form:"website-checker"})})
  .catch(function(){ls.className="chk-lead-s err";ls.textContent="Sorry, that didn't go through. Please email bhavansh@codebunny.net."}).finally(function(){b.disabled=false});
});
var q=new URLSearchParams(location.search).get("url");if(q){inp.value=q;run(q)}
})();"""


def build_alternative():
    path = "/showit-squarespace-alternative/"
    trail = [("Home", "/"), ("Showit & Squarespace alternative", path)]
    rows = [("Design", "A template you customise", "Designed for your business, never a recycled theme"),
            ("Who builds it", "You, in a drag-and-drop editor", "We design and build it, you approve every page"),
            ("Ownership", "Your site lives on the builder's platform", "You own the full source code and can host it anywhere"),
            ("Cost", "A monthly subscription", "A fixed, written quote, including a year of hosting"),
            ("SEO", "Built-in settings you fill in", "On-page SEO, schema and a sitemap built in"),
            ("Editing", "Drag and drop everything", "A site editor so you can change text and photos")]
    table = "".join(f"<tr><th scope=\"row\">{a}</th><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    reasons = [("zap", "Faster pages", "Builder sites load the code for every feature the platform offers. A hand-coded site loads only what your pages use, so it stays quick on phones."),
               ("search", "Pages built for search", "We give each service and location its own page, written in the words your clients search for, with schema and clean titles from day one."),
               ("shield", "No lock-in", "You get the full source code and accounts. Host with us or anywhere you like, and take it with you if you ever leave.")]
    cards = "".join(f'<div class="card rv rv-d{i}"><span class="ic">{icon(a)}</span><h3>{b}</h3><p>{c}</p></div>' for i, (a, b, c) in enumerate(reasons))
    faqs = [("Can I still edit my site myself?", "Yes. Every site comes with a site editor so you can change text and photos without a developer."),
            ("Will I lose my Google rankings if I move?", "Not if it's done right. We preserve URLs where possible and set up 301 redirects for everything else."),
            ("Can I see the new design before I leave Showit or Squarespace?", "Yes. We'll design your new homepage on a live link for free, so you can compare before you decide."),
            ("When should I stay on Showit or Squarespace?", "If you're just starting out, testing an offer or enjoy building the site yourself, a builder is a sensible, low-cost way to begin. A custom site pays off once your website is a main source of clients."),
            ("How much does it cost to switch?", "Every site includes one year of hosting and maintenance, and you get a fixed, written price before any work starts. See <a href=\"/pricing/\">our pricing</a>.")]
    examples = [P[s] for s in ["dan-reynolds-photography", "highfifteen", "aristafilms"] if s in P]
    body = phero(trail, KW("A custom alternative to Showit &amp; Squarespace"), "Outgrown your <em>template?</em>",
                 "Showit and Squarespace are a good way to start. When you want a faster site, pages built to rank and a design nobody else has, we design and hand-code a custom website, and you own all of it.",
                 f'<a class="btn" href="/free-website-preview/">See my free preview {ARROW}</a><a class="btn btn-ghost" href="/pricing/">See pricing</a>') + f"""
<section class="section light"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">Side by side</span><h2 class="h2">A website builder vs <em>a custom site.</em></h2></div></div>
  <div class="table-wrap rv"><table><thead><tr><th scope="col"></th><th scope="col">Showit or Squarespace</th><th scope="col">Custom site by Code Bunny</th></tr></thead><tbody>{table}</tbody></table></div>
</div></section>
<section class="section"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">Why businesses switch</span><h2 class="h2">Built for your clients, <em>not a template.</em></h2></div></div>
  <div class="cards-3">{cards}</div>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap">
  <div class="sec-head"><div class="rv"><span class="eyebrow">Moving across</span><h2 class="h2">Switching without <em>starting over.</em></h2></div><p class="lead rv rv-d1">We move sites off page builders as part of our <a href="/services/website-redesign/">website redesign service</a>: your content comes across, old URLs are redirected so your rankings carry over, and you see the new homepage before you commit.</p></div>
  <div class="grid-work">{''.join(wcard(p, sizes='(max-width: 640px) 100vw, 33vw') for p in examples)}</div>
  <p class="lead rv" style="margin-top:32px">Popular with <a href="/industries/photographers/">wedding photographers and videographers</a>, <a href="/industries/coaches/">coaches</a> and <a href="/industries/interior-design/">interior designers</a>. <a class="link-arrow" href="/work/">See all our work</a></p>
</div></section>
{_guide_links(["custom-website-vs-wix-squarespace", "best-website-builder-for-photographers", "best-website-builder-for-coaches", "best-website-builder-for-interior-designers", "wordpress-vs-custom-website", "seo-migration-redesign"], "Compare your options <em>in detail.</em>", "Guides")}
{faq_block(faqs, light=True)}
{cta_block()}"""
    page(path, body, title="Custom Website Design: A Showit & Squarespace Alternative", desc="A custom alternative to Showit and Squarespace: a hand-coded website designed for your business, built to rank, and fully yours.",
         schema=[crumbs_schema(trail), faq_schema(faqs)])

if __name__ == "__main__":
    build_home(); build_work(); build_services(); build_industries(); build_templates()
    build_about(); build_contact(); build_preview(); build_privacy(); build_pricing(); build_calculator(); build_checker(); build_alternative(); build_404()
    build_blog(); build_redirect_stubs(); build_meta_files()
    for _path in UNPUBLISHED:  # remove any copy built before its publish date
        _d = os.path.join(OUT, _path.strip("/"))
        if os.path.isdir(_d):
            shutil.rmtree(_d)
    n_busted = bust_images()
    print(f"{len(ARTICLES)} articles. Built {len(SITEMAP)} indexable pages into {os.path.normpath(OUT)} ({n_busted} pages with versioned images)")
