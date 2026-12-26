#!/usr/bin/env python3
"""Free website checker for /website-checker/ (POST /api/check, served by leads.py).

Reads one public web page the way a visitor's browser first sees it and scores it on what makes
small business sites lose leads: a way to get in touch, a clear next step, speed, mobile, trust and
the Google basics. Standard library only.

Safety: only http/https on ports 80/443, every hostname is resolved and must point to a public IP
(no localhost, private, link-local or cloud metadata addresses), the connection is pinned to that IP
so DNS can't change in between, redirects are checked hop by hop, bodies are capped and every
request has a short timeout.

  python3 sitecheck.py https://example.com     prints the JSON result
"""
import concurrent.futures
import datetime
import gzip
import http.client
import ipaddress
import json
import re
import socket
import ssl
import sys
import time
import zlib
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0 Safari/537.36 CodeBunnySiteChecker/1.0 (+https://web.codebunny.net/website-checker/)")
MAX_HTML = 3 * 1024 * 1024
TIMEOUT = 9
MAX_IMAGES = 24


class CheckError(Exception):
    """A problem to show the visitor in plain words."""


# --------------------------------------------------------------------------- safe fetching
def normalise(raw):
    raw = (raw or "").strip()
    if not raw or len(raw) > 300 or any(c.isspace() for c in raw):
        raise CheckError("Please enter a website address, like yourbusiness.com.")
    if "://" not in raw:
        raw = "https://" + raw
    parts = urlsplit(raw)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise CheckError("Please enter a website address, like yourbusiness.com.")
    if parts.username or parts.password:
        raise CheckError("Please enter the address without a username or password in it.")
    if "." not in parts.hostname:
        raise CheckError("That doesn't look like a website address. Try something like yourbusiness.com.")
    return raw


def public_ip(host, port):
    try:
        ipaddress.ip_address(host)
        raise CheckError("Please enter the website's name, like yourbusiness.com, not an IP address.")
    except ValueError:
        pass
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except socket.gaierror:
        raise CheckError("We couldn't find that website. Check the spelling and try again.")
    ips = [i[4][0] for i in infos]
    for ip in ips:
        a = ipaddress.ip_address(ip.split("%")[0])
        if not a.is_global or a.is_multicast:
            raise CheckError("That address isn't a public website.")
    v4 = [ip for ip in ips if ":" not in ip]
    return (v4 or ips)[0]


class _PinnedHTTP(http.client.HTTPConnection):
    def __init__(self, host, ip, port, timeout):
        super().__init__(host, port, timeout=timeout)
        self._ip = ip

    def connect(self):
        self.sock = socket.create_connection((self._ip, self.port), self.timeout)


class _PinnedHTTPS(http.client.HTTPSConnection):
    def __init__(self, host, ip, port, timeout, context):
        super().__init__(host, port, timeout=timeout, context=context)
        self._ip = ip

    def connect(self):
        sock = socket.create_connection((self._ip, self.port), self.timeout)
        self.sock = self._context.wrap_socket(sock, server_hostname=self.host)


def fetch(url, method="GET", max_bytes=MAX_HTML, redirects=6, timeout=TIMEOUT, verify=True):
    """Returns dict(url, status, headers, body, ttfb, cert_ok, hops). Raises CheckError."""
    hops = []
    for _ in range(redirects + 1):
        p = urlsplit(url)
        if p.scheme not in ("http", "https") or not p.hostname:
            raise CheckError("The website sent us to an address we can't check.")
        port = p.port or (443 if p.scheme == "https" else 80)
        if port not in (80, 443):
            raise CheckError("We can only check websites on the usual web ports.")
        ip = public_ip(p.hostname, port)
        if p.scheme == "https":
            ctx = ssl.create_default_context()
            if not verify:
                ctx.check_hostname = False
                ctx.verify_mode = ssl.CERT_NONE
            conn = _PinnedHTTPS(p.hostname, ip, port, timeout, ctx)
        else:
            conn = _PinnedHTTP(p.hostname, ip, port, timeout)
        path = (p.path or "/") + (("?" + p.query) if p.query else "")
        t0 = time.monotonic()
        try:
            conn.request(method, path, headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
                                                "Accept-Encoding": "gzip, deflate", "Accept-Language": "en"})
            r = conn.getresponse()
            ttfb = time.monotonic() - t0
            body = b""
            if method == "GET" and r.status < 300:
                body = r.read(max_bytes + 1)
                if len(body) > max_bytes:
                    body = body[:max_bytes]
            headers = {k.lower(): v for k, v in r.getheaders()}
        except ssl.SSLError:
            conn.close()
            if verify and p.scheme == "https":
                res = fetch(url, method, max_bytes, redirects, timeout, verify=False)
                res["cert_ok"] = False
                return res
            raise CheckError("We couldn't make a secure connection to that website.")
        except (socket.timeout, TimeoutError):
            raise CheckError("That website took too long to answer. It may be down or very slow.")
        except (OSError, http.client.HTTPException):
            raise CheckError("We couldn't connect to that website. It may be down.")
        finally:
            conn.close()
        if r.status in (301, 302, 303, 307, 308) and headers.get("location"):
            hops.append(url)
            url = urljoin(url, headers["location"])
            if method == "HEAD" or r.status == 303:
                pass
            continue
        enc = headers.get("content-encoding", "")
        if body and "gzip" in enc:
            try:
                body = gzip.GzipFile(fileobj=__import__("io").BytesIO(body)).read(max_bytes)
            except Exception:
                pass
        elif body and "deflate" in enc:
            try:
                body = zlib.decompressobj().decompress(body, max_bytes)
            except Exception:
                pass
        return {"url": url, "status": r.status, "headers": headers, "body": body, "ttfb": ttfb, "cert_ok": True, "hops": hops}
    raise CheckError("That website redirects too many times.")


# --------------------------------------------------------------------------- reading the page
# words that make any link a call to action, and softer ones that count only on a button
CTA_STRONG = re.compile(r"\b(book|quote|call (us|now|today)|get started|schedule|free|consult|consultation|appointment|order|buy|shop now|hire|"
                        r"demo|reserve|sign up|apply|estimate|request|join|start (your|a|now|today|here)|work with)\b", re.I)
CTA_WORDS = re.compile(r"\b(book|quote|call|contact|get started|start|schedule|free|consult|consultation|appointment|order|buy|shop|hire|enquire|inquire|"
                       r"demo|talk|reserve|sign up|apply|estimate|request|join|get in touch|let'?s chat|work with)\b", re.I)
CONTACT_HREF = re.compile(r"contact|quote|book|enquir|inquir|appointment|schedule|get-in-touch|estimate", re.I)
BOOKING = re.compile(r"calendly\.com|acuityscheduling|squareup\.com/appointments|setmore|cal\.com/|tidycal|youcanbook\.me|meetings\.hubspot|"
                     r"simplybook|booksy|vagaro|fresha|mindbodyonline|opentable|resy\.com|honeybook|dubsado|jobber|housecallpro|getjobber", re.I)
CHAT = re.compile(r"intercom|crisp\.chat|tawk\.to|driftt?\.com|tidio|livechatinc|hs-scripts\.com|zopim|zdassets|smartsupp|olark|chatra|"
                  r"wa\.me/|wa\.link/|api\.whatsapp\.com|web\.whatsapp\.com|whatsapp[-_](button|widget|chat|float)|joinchat|elfsight.*whatsapp|getbutton\.io|podium|birdeye|chatbase|voiceflow|botpress", re.I)
ANALYTICS = re.compile(r"googletagmanager\.com|google-analytics\.com|gtag\(|plausible\.io|usefathom|clarity\.ms|connect\.facebook\.net|fbq\(|"
                       r"hotjar|posthog|segment\.com|matomo|simpleanalytics|umami|cloudflareinsights|squarespace-analytics|wix-analytics|static\.wixstatic", re.I)
REVIEWS = re.compile(r"testimonial|review|what (our )?(clients|customers) say|★|5 stars|five stars|trustpilot|google reviews|rated", re.I)
PHONE_TXT = re.compile(r"(\+?\d[\d\s().-]{8,}\d)")
YEAR = re.compile(r"(?:©|&copy;|copyright)\s*(?:\d{4}\s*[-–]\s*)?(\d{4})", re.I)


class PageReader(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.meta = {}
        self.h1 = []
        self.imgs = []
        self.scripts = 0
        self.forms = 0
        self.form_fields = 0
        self.links = []          # (href, text, text_pos)
        self.buttons = []        # (text, text_pos)
        self.styled = []         # links styled as buttons: (text, text_pos)
        self.ldjson = 0
        self.text_len = 0
        self.text = []
        self._stack = []
        self._skip = 0
        self._in_title = False
        self._in_h1 = False
        self._a = None
        self._btn = None
        self._script_type = None

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag in ("script", "style", "noscript", "template", "svg"):
            self._skip += 1
            if tag == "script":
                self._script_type = a.get("type", "").lower()
                if a.get("src"):
                    self.scripts += 1
                if "ld+json" in self._script_type:
                    self.ldjson += 1
            return
        if tag == "title":
            self._in_title = True
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key:
                self.meta[key] = a.get("content", "")
        elif tag == "h1":
            self._in_h1 = True
            self.h1.append("")
        elif tag == "img":
            self.imgs.append({"src": a.get("src") or a.get("data-src") or (a.get("srcset", "").split(" ")[0]), "alt": a.get("alt"), "has_alt": "alt" in a})
        elif tag == "form":
            self.forms += 1
        elif tag in ("input", "textarea", "select"):
            if a.get("type", "").lower() not in ("hidden", "submit", "button"):
                self.form_fields += 1
        elif tag == "a":
            self._a = [a.get("href", ""), "", self.text_len, a.get("aria-label", ""), a.get("class", "") + " " + a.get("role", "")]
        elif tag == "button" or (tag == "input" and a.get("type", "").lower() == "submit"):
            if tag == "input":
                self.buttons.append((a.get("value", ""), self.text_len))
            else:
                self._btn = ["", self.text_len]

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "template", "svg"):
            self._skip = max(0, self._skip - 1)
            return
        if tag == "title":
            self._in_title = False
        elif tag == "h1":
            self._in_h1 = False
        elif tag == "a" and self._a:
            href, text, pos, label, cls = self._a
            self.links.append((href, (text.strip() or label).strip(), pos))
            if re.search(r"btn|button|cta", cls, re.I):
                self.styled.append(((text.strip() or label).strip(), pos))
            self._a = None
        elif tag == "button" and self._btn:
            self.buttons.append((self._btn[0].strip(), self._btn[1]))
            self._btn = None

    def handle_data(self, data):
        if self._skip:
            return
        if self._in_title:
            self.title += data
            return
        t = " ".join(data.split())
        if not t:
            return
        if self._in_h1 and self.h1:
            self.h1[-1] += " " + t
        if self._a is not None:
            self._a[1] += " " + t
        if self._btn is not None:
            self._btn[0] += " " + t
        self.text.append(t)
        self.text_len += len(t) + 1


# --------------------------------------------------------------------------- the checks
def check(raw_url):
    started = time.monotonic()
    url = normalise(raw_url)
    res = fetch(url)
    if res["status"] >= 400:
        if res["status"] in (401, 403, 429, 503):
            raise CheckError("That website blocks automated checks, so we couldn't read it. Most small business sites can be checked; try another page or address.")
        raise CheckError(f"That page answered with an error ({res['status']}). Check the address and try again.")
    ctype = res["headers"].get("content-type", "")
    if "html" not in ctype and not res["body"].lstrip()[:15].lower().startswith((b"<!doctype", b"<html")):
        raise CheckError("That address isn't a web page we can read.")
    charset = (re.search(r"charset=([\w-]+)", ctype) or [None, "utf-8"])[1]
    try:
        html = res["body"].decode(charset, "replace")
    except LookupError:
        html = res["body"].decode("utf-8", "replace")
    page = PageReader()
    try:
        page.feed(html)
        page.close()
    except Exception:
        pass
    final = res["url"]
    host = urlsplit(final).hostname or ""
    text = " ".join(page.text)
    total = max(page.text_len, 1)
    js_built = page.text_len < 400 and page.scripts >= 3

    # image weight: HEAD up to MAX_IMAGES images on the page
    srcs = []
    for im in page.imgs:
        s = (im["src"] or "").strip()
        if s and not s.startswith("data:"):
            u = urljoin(final, s)
            if u not in srcs and urlsplit(u).scheme in ("http", "https"):
                srcs.append(u)
    img_bytes, img_counted = 0, 0

    def head(u):
        try:
            r = fetch(u, method="HEAD", redirects=2, timeout=4)
            if r["status"] >= 300 or "image" not in r["headers"].get("content-type", "image"):
                return 0
            return int(r["headers"].get("content-length") or 0)
        except Exception:
            return 0
    if srcs:
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            for n in ex.map(head, srcs[:MAX_IMAGES]):
                if n:
                    img_bytes += n
                    img_counted += 1

    checks = []

    def add(cid, group, label, weight, status, detail, why, fix):
        checks.append({"id": cid, "group": group, "label": label, "weight": weight, "status": status, "detail": detail, "why": why, "fix": fix})

    links = page.links
    hrefs = " ".join(h for h, _, _ in links)
    # --- Leads
    contact_links = [h for h, t, _ in links if CONTACT_HREF.search(h) or CONTACT_HREF.search(t)]
    mail = any(h.lower().startswith("mailto:") for h, _, _ in links)
    if page.forms and page.form_fields >= 2:
        add("contact", "Leads", "A way to get in touch", 12, "pass", "There's a form on this page.", "", "")
    elif contact_links or mail:
        add("contact", "Leads", "A way to get in touch", 12, "warn", "There's no form on this page, only a link to contact you.",
            "Every extra click to reach you loses some visitors before they ever ask.", "Put a short enquiry form, 3 or 4 fields, on the homepage itself.")
    else:
        add("contact", "Leads", "A way to get in touch", 12, "fail", "We couldn't find a form or a contact link.",
            "If visitors can't see how to reach you, they go back to Google and pick someone else.", "Add a clear contact form and a Contact link in the menu.")

    soft = [(t, p) for t, p in page.buttons + page.styled if t and CTA_WORDS.search(t) and len(t) < 60]
    strong = [(t, p) for h, t, p in links if t and CTA_STRONG.search(t) and len(t) < 60 and not h.startswith("#")]
    cta_top = [t for t, p in soft + strong if p <= total * 0.3]
    cta_any = [t for t, p in soft + strong]
    if cta_top:
        add("cta", "Leads", "A clear next step near the top", 10, "pass", f"Found \"{cta_top[0][:40]}\" near the top.", "", "")
    elif cta_any:
        add("cta", "Leads", "A clear next step near the top", 10, "warn", f"There's a \"{cta_any[0][:40]}\" button, but only further down.",
            "Most visitors decide in the first few seconds. If the next step isn't on screen, many leave.", "Put one main button, like \"Book a call\" or \"Get a quote\", right under your headline.")
    else:
        add("cta", "Leads", "A clear next step near the top", 10, "fail", "We couldn't find a button like \"Book\", \"Get a quote\" or \"Contact us\".",
            "Without a clear next step, interested visitors don't know what to do and leave.", "Add one main button under your headline that says exactly what happens next.")

    tel = any(h.lower().startswith("tel:") for h, _, _ in links)
    wa = any(re.search(r"wa\.me/|api\.whatsapp\.com", h) for h, _, _ in links)
    phone_txt = any(10 <= len(re.sub(r"\D", "", m.group(1))) <= 15 for m in PHONE_TXT.finditer(text))
    if tel or wa:
        add("phone", "Leads", "Tap to call or message", 8, "pass",
            "Your phone number can be tapped to call." if tel else "Visitors can tap to message you on WhatsApp.", "", "")
    elif phone_txt:
        add("phone", "Leads", "Tap to call or message", 8, "warn", "Your number is on the page, but phones can't tap it to call.",
            "On a phone, people won't copy a number by hand. They'll call the next business instead.", "Make the number a tap-to-call link (a tel: link).")
    else:
        add("phone", "Leads", "Tap to call or message", 8, "fail", "We couldn't find a phone number.",
            "Many customers would rather call than fill in a form, especially for urgent jobs.", "Show a tap-to-call number in the header, if you take calls.")

    if BOOKING.search(html) or CHAT.search(html):
        what = "online booking" if BOOKING.search(html) else "chat or WhatsApp"
        add("instant", "Leads", "Book or chat any time", 6, "pass", f"Visitors can use {what} straight away.", "", "")
    else:
        add("instant", "Leads", "Book or chat any time", 6, "fail", "No online booking, chat or WhatsApp button.",
            "People browse at night and on weekends. If they can't book or get an answer then, the lead goes cold.", "Add online booking, a WhatsApp button or an AI chat that answers questions and takes details 24/7.")

    # --- Speed
    t = res["ttfb"]
    if t < 0.8:
        add("server", "Speed", "Server response", 8, "pass", f"Answered in {t:.1f}s.", "", "")
    elif t < 1.8:
        add("server", "Speed", "Server response", 8, "warn", f"Took {t:.1f}s to start answering.",
            "Every extra second of waiting loses visitors, most of all on phones.", "Use faster hosting or caching. Fast sites answer in under half a second.")
    else:
        add("server", "Speed", "Server response", 8, "fail", f"Took {t:.1f}s just to start answering.",
            "Slow pages lose a big share of visitors before anything appears.", "Move to faster hosting and turn on caching.")
    mb = img_bytes / 1e6
    note_imgs = f" across {img_counted} images" if img_counted else ""
    if not srcs:
        add("weight", "Speed", "Image weight", 8, "pass", "Light page, with few or no images to load.", "", "")
    elif mb <= 1.5:
        add("weight", "Speed", "Image weight", 8, "pass", f"About {mb:.1f} MB of images{note_imgs}.", "", "")
    elif mb <= 4:
        add("weight", "Speed", "Image weight", 8, "warn", f"About {mb:.1f} MB of images{note_imgs}.",
            "Heavy images make the page slow on mobile data, where most visitors are.", "Resize and compress images, and use WebP. Most pages need under 1.5 MB.")
    else:
        add("weight", "Speed", "Image weight", 8, "fail", f"About {mb:.0f} MB of images{note_imgs}.",
            "On a phone this can take many seconds to load, and most people won't wait.", "Compress and resize every image, use WebP, and load lower images only when scrolled to.")
    if page.scripts > 30:
        add("scripts", "Speed", "Number of scripts", 3, "warn", f"{page.scripts} separate scripts load.", "Every add-on slows the page a little.", "Remove plugins and trackers you don't use.")
    else:
        add("scripts", "Speed", "Number of scripts", 3, "pass", f"{page.scripts} scripts load.", "", "")

    # --- Mobile & trust
    vp = page.meta.get("viewport", "")
    if "width=device-width" in vp.replace(" ", ""):
        add("mobile", "Mobile & trust", "Made for phones", 8, "pass", "The page is set up to fit phone screens.", "", "")
    else:
        add("mobile", "Mobile & trust", "Made for phones", 8, "fail", "The page isn't set up to fit phone screens.",
            "Most visitors are on a phone. A tiny, zoomed-out page sends them straight back.", "Make the site responsive and add the mobile viewport tag.")
    if final.startswith("https://") and res["cert_ok"]:
        add("https", "Mobile & trust", "Secure padlock (HTTPS)", 8, "pass", "The site loads securely.", "", "")
    else:
        add("https", "Mobile & trust", "Secure padlock (HTTPS)", 8, "fail",
            "The security certificate has a problem." if not res["cert_ok"] else "The site doesn't load securely.",
            "Browsers show \"Not secure\" warnings, and people won't fill in a form after seeing one.", "Turn on a free SSL certificate and send all visitors to the https address.")
    if REVIEWS.search(text):
        add("reviews", "Mobile & trust", "Reviews or testimonials", 6, "pass", "Reviews or testimonials are on the page.", "", "")
    else:
        add("reviews", "Mobile & trust", "Reviews or testimonials", 6, "fail", "We couldn't find reviews or testimonials.",
            "People trust other customers more than anything you say about yourself.", "Add 2 or 3 short reviews with real names, near your main button.")
    years = [int(y) for y in YEAR.findall(html) if 1995 < int(y) <= datetime.date.today().year + 1]
    this_year = datetime.date.today().year
    if years and max(years) < this_year - 1:
        add("fresh", "Mobile & trust", "Looks up to date", 3, "warn", f"The footer says © {max(years)}.",
            "An old year makes visitors wonder if you're still in business.", "Update the year, or have it fill in automatically.")
    else:
        add("fresh", "Mobile & trust", "Looks up to date", 3, "pass", "Nothing looks out of date.", "", "")

    # --- Google basics
    title = " ".join(page.title.split())
    if 10 <= len(title) <= 65:
        add("title", "Google basics", "Page title", 4, "pass", f"\"{title[:70]}\"", "", "")
    elif title:
        add("title", "Google basics", "Page title", 4, "warn", f"{len(title)} characters: \"{title[:70]}{'…' if len(title) > 70 else ''}\"",
            "Google cuts long titles and short ones say too little, so fewer people click.", "Write a 40 to 60 character title with what you do and where.")
    else:
        add("title", "Google basics", "Page title", 4, "fail", "The page has no title.", "Google shows the title as your headline in search results.", "Add a title with what you do and where.")
    desc = " ".join(page.meta.get("description", "").split())
    if 50 <= len(desc) <= 170:
        add("desc", "Google basics", "Search description", 4, "pass", "There's a search description.", "", "")
    else:
        add("desc", "Google basics", "Search description", 4, "warn" if desc else "fail",
            f"It's {len(desc)} characters long." if desc else "There's no search description.",
            "This is the text under your name in Google. A good one gets more clicks.", "Write a 140 to 160 character description that ends with a reason to click.")
    h1s = [" ".join(h.split()) for h in page.h1 if h.strip()]
    if len(h1s) == 1:
        add("h1", "Google basics", "One main headline", 4, "pass", f"\"{h1s[0][:70]}\"", "", "")
    else:
        add("h1", "Google basics", "One main headline", 4, "warn" if h1s else "fail",
            f"There are {len(h1s)} main headlines." if h1s else "There's no main headline (H1).",
            "Google and visitors both use the main headline to understand what you do.", "Use one clear H1 that says what you do and for whom.")
    if page.imgs:
        with_alt = sum(1 for im in page.imgs if im["has_alt"] and (im["alt"] or "").strip())
        pct = with_alt * 100 // len(page.imgs)
        add("alt", "Google basics", "Image descriptions", 3, "pass" if pct >= 80 else "warn", f"{pct}% of images have a description.",
            "" if pct >= 80 else "Google can't see images without descriptions, and neither can screen readers.", "" if pct >= 80 else "Add short alt text to each image.")
    add("schema", "Google basics", "Business details for Google", 3, "pass" if page.ldjson else "warn",
        "Structured business details are on the page." if page.ldjson else "No structured business details (schema).",
        "" if page.ldjson else "Schema helps Google show your hours, reviews and location.", "" if page.ldjson else "Add LocalBusiness schema with your name, address, phone and hours.")
    add("share", "Google basics", "Share preview image", 2, "pass" if page.meta.get("og:image") else "warn",
        "Links to this page show a preview image." if page.meta.get("og:image") else "Shared links show no preview image.",
        "" if page.meta.get("og:image") else "Links shared on WhatsApp or social media look bare and get fewer clicks.", "" if page.meta.get("og:image") else "Add an og:image for nicer link previews.")
    if ANALYTICS.search(html):
        add("analytics", "Google basics", "Visitor tracking", 4, "pass", "Visitor tracking is set up.", "", "")
    else:
        add("analytics", "Google basics", "Visitor tracking", 4, "warn", "We couldn't find visitor tracking.",
            "Without it you can't see where visitors come from or where they drop off.", "Add Google Analytics or a simple privacy-friendly tracker.")

    got = sum(c["weight"] * (1 if c["status"] == "pass" else .5 if c["status"] == "warn" else 0) for c in checks)
    score = round(100 * got / sum(c["weight"] for c in checks))
    rank = {"fail": 0, "warn": 1}
    top = sorted([c for c in checks if c["status"] != "pass"], key=lambda c: (rank[c["status"]], -c["weight"]))[:3]
    return {
        "ok": True, "url": url, "final_url": final, "host": host, "score": score,
        "verdict": "Strong" if score >= 85 else "Good, with gaps" if score >= 70 else "Losing leads" if score >= 50 else "Losing a lot of leads",
        "checks": checks, "top": [c["id"] for c in top],
        "note": "This site builds most of its page with JavaScript, so some checks may have missed things." if js_built else "",
        "ms": int((time.monotonic() - started) * 1000),
    }


def run(raw_url):
    """Never raises: returns the result or {ok: False, error: '...'}."""
    try:
        return check(raw_url)
    except CheckError as e:
        return {"ok": False, "error": str(e)}
    except Exception as e:  # anything unexpected: a plain message for the visitor
        return {"ok": False, "error": "Something went wrong while checking that site. Please try again.", "debug": type(e).__name__}


if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1] if len(sys.argv) > 1 else "example.com"), indent=2))
