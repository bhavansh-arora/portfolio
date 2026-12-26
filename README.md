# codebunny.net

The Code Bunny studio website: a fast, static, SEO-first site with no framework and no build dependencies beyond Python 3.

- **Live site:** https://web.codebunny.net, served from the VPS (45.195.129.15). This repo is cloned at `/opt/portfolio` on the server; the shared Caddy container `crm-caddy-1` serves `/opt/portfolio/public`.
- **Web root:** `public/` is the complete built website
- **Previous site:** preserved on the `old-site-2026-10` branch
- **VPS auto-deploy:** `.github/workflows/deploy-vps.yml` runs `deploy/server-deploy.sh` on the server after every push to `main`, once the `DEPLOY_SSH_KEY` secret is set (setup steps are at the top of that file). Without the secret it skips itself.
- **GitHub Pages:** `.github/workflows/deploy.yml` also publishes `public/` to Pages on every push to `main`, as a backup copy

## What's in here

```
public/            ← the website (this folder is what gets deployed)
tools/content.py   ← all page copy: services, industries, FAQs, testimonials, contact details
tools/projects.json← portfolio: every live site, its category, blurb and URL
tools/articles/*.md← the blog: 100 guides in Markdown (several per file)
tools/blog.py      ← blog engine: Markdown → HTML, categories, FAQ extraction
tools/build.py     ← generates every HTML page, sitemap.xml, robots.txt, llms.txt, RSS
tools/screenshots.js / optimize.py ← re-capture portfolio screenshots from the live sites
tools/og.js        ← renders the social-share images (site + one per article)
deploy/            ← Caddyfile + rsync deploy script for the VPS
```

Free website checker at `/website-checker/`: the page posts to `/api/check`, which `deploy/leads.py` answers with `deploy/sitecheck.py` (18 checks, score out of 100, top 3 fixes). Checked sites and scores are logged to `checks.jsonl` next to the leads.

Pages: Home, Work (filterable portfolio, 39 projects), Services + 6 service pages, Industries + 11 industry pages, Templates (sites for sale), Free website preview, Blog (108 guides in 8 categories), About, Contact, Privacy, 404. 143 indexable pages in total.

## The experience layer

Animations use self-hosted GSAP (ScrollTrigger, SplitText, Flip) and Lenis smooth scroll, all loaded after the page is readable:

- First-visit loading screen, WebGL shader background in the hero, letter-by-letter headline
- Sideways-scrolling work gallery (desktop), image reveals, 3D tilt, custom cursor, magnetic buttons
- Dan Reynolds' real WhatsApp messages replayed as an animated phone conversation
- Page-to-page transitions, service hover previews, footer wordmark that fills as you scroll
- Click the bunny for an easter egg

Everything is progressive enhancement: with JavaScript off, or with the visitor's "reduce motion" setting on, all content is visible and static.

## Colour themes

The site uses a classic palette: **Heritage** (Oxford navy, ivory paper, antique gold). Two alternatives are built in:

- `bordeaux`: deep claret, cream and gold
- `forest`: racing green, cream and brass

Switch by setting `SITE["theme"]` in `tools/content.py`, then run `python3 tools/build.py` and `node tools/og.js --all` (so the share images match). All colours live in the `:root` block at the top of `public/assets/css/site.css`, including the hero background's `--gl-*` values, so a new palette is one block of variables.

## Everyday edits

1. Change copy in `tools/content.py` (or add a project to `tools/projects.json`).
2. Rebuild: `python3 tools/build.py`
3. Preview: `cd public && python3 -m http.server 8080`, then open http://localhost:8080
4. Commit and push to `main`
5. Deploy, on the server: `bash /opt/portfolio/deploy/server-deploy.sh` (or from your computer: `DEPLOY_HOST=root@45.195.129.15 ./deploy/deploy.sh`). It pulls `main`, updates only the codebunny blocks in `/opt/crm/Caddyfile`, validates and reloads Caddy, and rolls everything back automatically if Caddy rejects the config.

### Writing a new article

Add a block to any file in `tools/articles/` (format is documented at the top of `tools/blog.py`):

```
=== url-slug
title: Article title
desc: Meta description under 160 characters
cat: strategy | coaches | photographers | solar | local | seo | design | tech
kw: main keyword, second keyword
takeaways: First point | Second point | Third point
---
Markdown body with ## headings. Shortcodes: [[cta]]  [[audit]]  [[work:slug,slug]]

## Frequently asked questions
### A question?
The answer.
```

Then `python3 tools/build.py`, and `node tools/og.js` (with the local server running) to render its share image.

### Adding a new portfolio site

1. Add an entry to `tools/projects.json` (`cat` is one of: coaching, weddings, energy, local, education, products, templates; `featured: true` also captures a phone screenshot).
2. `node tools/screenshots.js <slug>` (uses Playwright + Chromium), then `python3 tools/optimize.py`
3. `python3 tools/build.py`

## SEO built in

- Unique, keyword-targeted `<title>` and meta description on every page; canonical URLs
- JSON-LD structured data: Organization, WebSite, WebPage, BreadcrumbList, Service, OfferCatalog, FAQPage, ItemList (portfolio), Product (templates), Person (founder), Offer (free preview)
- Open Graph + Twitter cards with custom 1200×630 share images
- `sitemap.xml` with real last-modified dates, RSS feed, web manifest, favicons
- AI search: `robots.txt` explicitly welcomes GPTBot, ClaudeBot, PerplexityBot, Google-Extended and others; `llms.txt` summarises the business; `llms-full.txt` contains the full text of every guide
- BlogPosting + FAQ schema, author, dates, key-takeaways box and question-style headings on every article
- IndexNow: `deploy/deploy.sh` pings Bing, Yandex and others with every URL on each deploy
- Service and industry landing pages targeting real search intent ("website design for coaches", "solar company website", etc.)
- Self-hosted fonts, WebP images with `srcset`, lazy loading, no render-blocking third-party JS (~650 KB first load)
- 301 redirects from the old `about.html` / `contact.html` / `marketplace.html` URLs (in the Caddyfile, plus fallback stubs)

### After launch

1. Add the site to [Google Search Console](https://search.google.com/search-console) and submit `https://web.codebunny.net/sitemap.xml`.
2. Do the same in Bing Webmaster Tools.
3. Create or update the Google Business Profile with the same name, email and website.
4. Optional: add GA4 (the contact form already fires a `generate_lead` event if `gtag` is present).

## Contact form

Submissions POST to `/api/lead`, a small receiver on our own server (`deploy/leads.py`, run in the `cb-leads` container by `deploy/server-deploy.sh`). It saves every enquiry to `/opt/portfolio-leads/leads.jsonl` before replying, then emails it using the settings in `/opt/portfolio-leads/smtp.env`, retrying every minute until delivery succeeds. Two modes: **Free website preview** (default) and **Start a project**. Links like `/contact/?site=beauty.codebunny.net` pre-fill a purchase enquiry.
