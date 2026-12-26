#!/usr/bin/env python3
"""Code Bunny lead receiver: the website's contact forms POST here (/api/lead).

Every enquiry is written to disk BEFORE the visitor is told it was received, then emailed to
the inbox. If an email can't be sent (no SMTP settings yet, mail server down, wrong password),
the lead stays in the outbox and is retried every minute until it goes through, so nothing is
ever lost.

Runs in its own small Docker container next to Caddy (see deploy/server-deploy.sh). Standard
library only. Files, all in DATA (default /data, i.e. /opt/portfolio-leads on the server):
  leads.jsonl   every enquiry ever received, one JSON object per line (permanent record)
  subscribers.csv  newsletter sign-ups from the website popup: email, signed up (UTC), page
                (one row per address; open it in any spreadsheet app)
  outbox/       enquiries not yet emailed (deleted once delivered)
  smtp.env      mail settings, created by you on the server (never committed):
                  SMTP_HOST=smtp.gmail.com
                  SMTP_PORT=465
                  SMTP_USER=you@gmail.com
                  SMTP_PASS=your 16-letter app password
                  MAIL_TO=you@gmail.com          (optional, defaults to SMTP_USER)
  leads.log     what happened to each send

  python3 leads.py --test    sends a test email with the current settings and exits
"""
import datetime
import html
import json
import os
import re
import smtplib
import ssl
import sys
import threading
import time
import uuid
from email.message import EmailMessage
from email.utils import formataddr
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

try:  # free website checker (/api/check); the lead receiver works without it
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sitecheck
except Exception as _e:  # noqa: BLE001
    sitecheck = None
    print(f"website checker not loaded: {_e}", flush=True)

DATA = os.environ.get("LEADS_DATA", "/data")
OUTBOX = os.path.join(DATA, "outbox")
PORT = int(os.environ.get("LEADS_PORT", "8787"))
ALLOWED_ORIGINS = {"https://web.codebunny.net", "https://codebunny.net", "https://www.codebunny.net",
                   "http://localhost:8080", "http://127.0.0.1:8080"}
MAX_BODY = 32 * 1024
RATE = {}  # ip -> [timestamps]
LOCK = threading.Lock()
WAKE = threading.Event()
CHECK_RATE = {}  # ip -> [timestamps] for /api/check
CHECK_CACHE = {}  # url -> (time, result)
CHECK_SLOTS = threading.BoundedSemaphore(3)  # at most 3 site checks at once

# fields in the order they appear in the email; anything else is appended after
ORDER = [("request", "Request"), ("name", "Name"), ("email", "Email"), ("phone", "Phone / WhatsApp"),
         ("business", "Business"), ("current_website", "Current website"), ("industry", "Industry"),
         ("service", "Needs"), ("message", "Message"), ("source", "Form on page"), ("page", "Full URL")]


def log(msg):
    line = f"{datetime.datetime.now().isoformat(timespec='seconds')} {msg}"
    print(line, flush=True)
    try:
        with open(os.path.join(DATA, "leads.log"), "a") as f:
            f.write(line + "\n")
    except OSError:
        pass


def smtp_settings():
    cfg = {}
    try:
        for line in open(os.path.join(DATA, "smtp.env")):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip().strip('"').strip("'")
    except FileNotFoundError:
        return None
    if not (cfg.get("SMTP_HOST") and cfg.get("SMTP_USER") and cfg.get("SMTP_PASS")):
        return None
    cfg.setdefault("SMTP_PORT", "465")
    cfg.setdefault("MAIL_TO", cfg["SMTP_USER"])
    return cfg


def add_subscriber(lead):
    """Newsletter sign-ups also go into subscribers.csv (once per address), for easy export later."""
    f = lead["fields"]
    email = one_line(f.get("email", ""), 200).lower()
    if not re.fullmatch(r"[^@\s,\"]+@[^@\s,\"]+\.[^@\s,\"]+", email):
        return
    path = os.path.join(DATA, "subscribers.csv")
    try:
        known = {line.split(",", 1)[0] for line in open(path)}
    except FileNotFoundError:
        known = set()
        with open(path, "w") as out:
            out.write("email,signed_up_utc,page\n")
    if email in known:
        return
    page = one_line(f.get("source", ""), 200).replace(",", " ").replace('"', "")
    with open(path, "a") as out:
        out.write(f"{email},{lead['received']},{page}\n")


def one_line(s, n=200):
    return re.sub(r"[\r\n\t]+", " ", str(s)).strip()[:n]


def build_email(lead, cfg):
    f = lead["fields"]
    req = f.get("request", "").lower()
    kind = "New newsletter entry" if "newsletter" in req else "Free preview request" if "preview" in req else "New project enquiry"
    who = one_line(f.get("business") or f.get("name") or f.get("email") or "website visitor", 80)
    msg = EmailMessage()
    msg["Subject"] = f"{'📬' if kind == 'New newsletter entry' else '🐇'} {kind} — {who}"
    msg["From"] = formataddr(("Code Bunny website", cfg["SMTP_USER"]))
    msg["To"] = cfg["MAIL_TO"]
    email = one_line(f.get("email", ""), 120)
    if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        msg["Reply-To"] = formataddr((one_line(f.get("name", ""), 80), email))
    rows = [(label, f[k]) for k, label in ORDER if f.get(k)]
    rows += [(k, v) for k, v in f.items() if v and k not in dict(ORDER)]
    rows.append(("Received", lead["received"]))
    text = "\n".join(f"{label}: {value}" for label, value in rows)
    msg.set_content(f"{kind}\n\n{text}\n\nHit reply to answer {f.get('name') or 'them'} directly.\n")
    trs = "".join(
        f'<tr><td style="padding:8px 14px;color:#777;vertical-align:top;white-space:nowrap">{html.escape(label)}</td>'
        f'<td style="padding:8px 14px;white-space:pre-wrap">{html.escape(str(value))}</td></tr>' for label, value in rows)
    msg.add_alternative(
        f'<div style="font:15px/1.5 -apple-system,Segoe UI,Arial,sans-serif;color:#1a1714">'
        f'<h2 style="margin:0 0 12px">{html.escape(kind)}</h2>'
        f'<table style="border-collapse:collapse;background:#faf7f3;border-radius:10px">{trs}</table>'
        f'<p style="color:#777">Hit reply to answer {html.escape(f.get("name") or "them")} directly.</p></div>',
        subtype="html")
    return msg


def send(msg, cfg):
    port = int(cfg["SMTP_PORT"])
    ctx = ssl.create_default_context()
    if port == 465:
        with smtplib.SMTP_SSL(cfg["SMTP_HOST"], port, context=ctx, timeout=30) as s:
            s.login(cfg["SMTP_USER"], cfg["SMTP_PASS"]); s.send_message(msg)
    else:
        with smtplib.SMTP(cfg["SMTP_HOST"], port, timeout=30) as s:
            s.starttls(context=ctx); s.login(cfg["SMTP_USER"], cfg["SMTP_PASS"]); s.send_message(msg)


def sender():
    """Delivers everything in the outbox; wakes on each new lead and at least once a minute."""
    warned = False
    while True:
        WAKE.wait(60); WAKE.clear()
        files = sorted(os.listdir(OUTBOX)) if os.path.isdir(OUTBOX) else []
        if not files:
            continue
        cfg = smtp_settings()
        if not cfg:
            if not warned:
                log(f"{len(files)} lead(s) waiting: no mail settings in {DATA}/smtp.env yet; they'll send once it exists")
                warned = True
            continue
        warned = False
        for name in files:
            path = os.path.join(OUTBOX, name)
            try:
                lead = json.load(open(path))
                send(build_email(lead, cfg), cfg)
                os.remove(path)
                log(f"emailed lead {lead['id']} to {cfg['MAIL_TO']}")
            except Exception as e:  # keep it in the outbox and try again next round
                log(f"could not email {name} yet ({type(e).__name__}: {e}); will retry")
                break


class Handler(BaseHTTPRequestHandler):
    server_version = "cb-leads"

    def log_message(self, *a):
        pass

    def reply(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        origin = self.headers.get("Origin", "")
        if origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        origin = self.headers.get("Origin", "")
        if origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Methods", "POST")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        self.reply(200, {"ok": True, "service": "cb-leads"})

    def do_POST(self):
        origin = self.headers.get("Origin", "")
        if origin and origin not in ALLOWED_ORIGINS:
            return self.reply(403, {"ok": False, "error": "origin"})
        if self.path.split("?")[0].rstrip("/") == "/api/check":
            return self.site_check()
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > MAX_BODY:
            return self.reply(413, {"ok": False, "error": "size"})
        try:
            data = json.loads(self.rfile.read(n))
            assert isinstance(data, dict)
        except Exception:
            return self.reply(400, {"ok": False, "error": "json"})
        if data.get("_honey"):  # bot filled the hidden field: pretend success, store nothing
            return self.reply(200, {"ok": True})
        ip = (self.headers.get("X-Forwarded-For") or self.client_address[0]).split(",")[0].strip()
        now = time.time()
        with LOCK:
            hits = [t for t in RATE.get(ip, []) if now - t < 3600]
            if len(hits) >= 12:
                return self.reply(429, {"ok": False, "error": "rate"})
            RATE[ip] = hits + [now]
        fields = {str(k)[:40]: str(v)[:5000] for k, v in data.items()
                  if not str(k).startswith("_") and isinstance(v, (str, int, float))}
        if not (fields.get("email") or fields.get("phone")):
            return self.reply(400, {"ok": False, "error": "contact"})
        lead = {"id": uuid.uuid4().hex[:12], "received": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                "ip": ip, "ua": one_line(self.headers.get("User-Agent", ""), 300), "fields": fields}
        line = json.dumps(lead, ensure_ascii=False)
        with LOCK:  # saved to disk before we say "received"
            with open(os.path.join(DATA, "leads.jsonl"), "a") as f:
                f.write(line + "\n"); f.flush(); os.fsync(f.fileno())
            tmp = os.path.join(OUTBOX, f".{lead['id']}.tmp")
            with open(tmp, "w") as f:
                f.write(line); f.flush(); os.fsync(f.fileno())
            os.replace(tmp, os.path.join(OUTBOX, f"{lead['received'][:19].replace(':', '')}-{lead['id']}.json"))
            if "newsletter" in fields.get("request", "").lower():
                try:
                    add_subscriber(lead)
                except OSError as e:  # the sign-up is already safe in leads.jsonl
                    log(f"could not add {lead['id']} to subscribers.csv ({e})")
        log(f"received lead {lead['id']} from {fields.get('email', '?')} ({fields.get('request', '')})")
        WAKE.set()
        self.reply(200, {"ok": True, "id": lead["id"]})


    def site_check(self):
        """Free website checker: {"url": "..."} -> score and fixes. Nothing about the visitor is stored;
        checks.jsonl keeps the time, the site checked and its score."""
        if sitecheck is None:
            return self.reply(503, {"ok": False, "error": "The checker is offline for a moment. Please try again soon."})
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > 2048:
            return self.reply(413, {"ok": False, "error": "size"})
        try:
            raw = str(json.loads(self.rfile.read(n)).get("url", ""))[:300]
        except Exception:
            return self.reply(400, {"ok": False, "error": "Please enter a website address."})
        ip = (self.headers.get("X-Forwarded-For") or self.client_address[0]).split(",")[0].strip()
        key = raw.strip().lower().rstrip("/").replace("https://", "").replace("http://", "").removeprefix("www.")
        now = time.time()
        with LOCK:
            hit = CHECK_CACHE.get(key)
            if hit and now - hit[0] < 600:
                return self.reply(200, hit[1])
            hits = [t for t in CHECK_RATE.get(ip, []) if now - t < 600]
            if len(hits) >= 20:
                return self.reply(429, {"ok": False, "error": "You've run a lot of checks in a few minutes. Please wait a little and try again."})
            CHECK_RATE[ip] = hits + [now]
        if not CHECK_SLOTS.acquire(timeout=25):
            return self.reply(503, {"ok": False, "error": "The checker is busy right now. Please try again in a minute."})
        try:
            result = sitecheck.run(raw)
        finally:
            CHECK_SLOTS.release()
        result.pop("debug", None)
        with LOCK:
            if result.get("ok"):
                CHECK_CACHE[key] = (now, result)
                if len(CHECK_CACHE) > 500:
                    for k in sorted(CHECK_CACHE, key=lambda k: CHECK_CACHE[k][0])[:250]:
                        CHECK_CACHE.pop(k, None)
            try:
                with open(os.path.join(DATA, "checks.jsonl"), "a") as f:
                    f.write(json.dumps({"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                                        "site": result.get("host") or key[:120], "score": result.get("score"),
                                        "error": result.get("error", "")[:80]}) + "\n")
            except OSError:
                pass
        self.reply(200, result)


def main():
    os.makedirs(OUTBOX, exist_ok=True)
    if "--test" in sys.argv:
        cfg = smtp_settings()
        if not cfg:
            sys.exit(f"No mail settings: create {DATA}/smtp.env first (see the top of this file).")
        lead = {"id": "test", "received": datetime.datetime.now().isoformat(timespec="seconds"),
                "fields": {"request": "Test", "name": "Test", "email": cfg["SMTP_USER"], "message": "If you can read this, website leads will reach your inbox."}}
        send(build_email(lead, cfg), cfg)
        print(f"Test email sent to {cfg['MAIL_TO']}.")
        return
    threading.Thread(target=sender, daemon=True).start()
    WAKE.set()
    log(f"listening on :{PORT}, data in {DATA}, mail {'configured' if smtp_settings() else 'NOT configured yet'}")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
