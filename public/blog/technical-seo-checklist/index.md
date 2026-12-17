# Technical SEO Checklist for Small Business Websites

Source: https://web.codebunny.net/blog/technical-seo-checklist/
Author: Bhavansh Arora, founder of Code Bunny (https://web.codebunny.net/about/)
Published: 2026-11-16 · Updated: 2026-11-16 · Topic: SEO & AI Search · 3 min read

> A plain-English technical SEO checklist for small business websites: crawling, indexing, speed, mobile, structured data, security and the tools to check each.

## Key takeaways
- Technical SEO makes sure search engines can find, read and trust your pages
- Most small sites only need to get a dozen fundamentals right
- Free tools like Search Console and PageSpeed Insights reveal most problems
- Fix crawling and indexing issues before worrying about anything else

Technical SEO sounds intimidating, but for a small business website it comes down to a short list of things that must be right. Get them right and your content has a fair chance to rank. Get them wrong and nothing else you do will matter much.

Work through this checklist with your developer, or use it to audit your own site.

If you'd rather start with these in place, technical SEO is built into our custom website design services (/services/website-design/).

## Crawling and indexing

- [ ] **Your site is indexed.** Search `site:yourdomain.com` on Google. Your main pages should appear.
- [ ] **No accidental noindex.** Check that important pages don't carry a `noindex` tag left over from development.
- [ ] **robots.txt isn't blocking key pages** and points to your sitemap.
- [ ] **An XML sitemap exists** at `/sitemap.xml` and is submitted in Search Console.
- [ ] **Canonical tags** point each page to its preferred URL.
- [ ] **One version of the site.** `http`, `https`, `www` and non-`www` all redirect to a single version.

## Site structure

- [ ] **Clean, readable URLs:** `/services/boiler-repair/`, not `/page?id=47`
- [ ] **Every important page is reachable** within three clicks of the homepage
- [ ] **Internal links** connect related pages (guide (/blog/internal-linking-guide/))
- [ ] **Breadcrumbs** on deeper pages
- [ ] **No broken links** or orphan pages

## On-page elements

- [ ] **A unique title tag** on every page, under about 60 characters
- [ ] **A unique meta description,** under about 155 characters
- [ ] **One H1 per page,** with H2s and H3s in logical order
- [ ] **Descriptive alt text** on meaningful images

See title tags and meta descriptions (/blog/title-tags-meta-descriptions/).

## Speed and Core Web Vitals

- [ ] **Largest Contentful Paint** under 2.5 seconds on mobile
- [ ] **Interaction to Next Paint** under 200 milliseconds
- [ ] **Cumulative Layout Shift** under 0.1
- [ ] **Images compressed** and in modern formats
- [ ] **Lazy loading** for off-screen images
- [ ] **Minimal third-party scripts**

Explained in Core Web Vitals for business owners (/blog/core-web-vitals-explained/).

## Mobile

- [ ] **Responsive design** that works on all screen sizes
- [ ] **Readable text** without zooming
- [ ] **Tap targets** large enough for thumbs
- [ ] **No horizontal scrolling**
- [ ] **Same content on mobile and desktop** (Google indexes the mobile version)

## Security

- [ ] **HTTPS everywhere** with a valid certificate
- [ ] **No mixed content** warnings
- [ ] **Software up to date** if you use a CMS

## Structured data

- [ ] **Organization or LocalBusiness** schema on the homepage
- [ ] **Service, Product, Article, FAQ** schema where relevant
- [ ] **Breadcrumb** schema
- [ ] **Validated** with Google's Rich Results Test

See the schema markup guide (/blog/schema-markup-guide/).

## Redirects and errors

- [ ] **301 redirects** for any changed or removed URLs
- [ ] **A helpful 404 page**
- [ ] **No redirect chains** (A to B to C)
- [ ] **No server errors** in Search Console

## International and language

- [ ] **Correct `lang` attribute** on the HTML
- [ ] **hreflang tags** if you have multiple language or country versions

## AI and modern search

- [ ] **Key content is in the HTML,** not only rendered by JavaScript
- [ ] **AI crawlers allowed** in robots.txt, if you want to appear in AI answers
- [ ] **llms.txt** summary file

See how to get mentioned in AI search (/blog/ai-search-optimization/).

## Tools to check it all

| Tool | What it checks | Cost |
| --- | --- | --- |
| Google Search Console | Indexing, errors, queries | Free |
| PageSpeed Insights | Speed and Core Web Vitals | Free |
| Rich Results Test | Schema markup | Free |
| Screaming Frog | Full crawl, up to 500 URLs | Free tier |
| Bing Webmaster Tools | Bing indexing and audit | Free |

Our Search Console guide (/blog/google-search-console-guide/) shows how to use the most important one.

## What to fix first

1. Anything stopping pages being indexed
2. HTTPS and duplicate versions
3. Mobile usability
4. Speed
5. Titles, descriptions and headings
6. Schema

## Frequently asked questions

### How often should I run a technical audit?
A quick check monthly in Search Console, and a fuller audit every six months or after any major site change.

### Do I need a developer?
For some fixes, yes. Many checks you can run yourself with free tools.

### Does technical SEO alone make a site rank?
No. It removes obstacles. You still need useful content and a good reputation.

---

Code Bunny is a founder-led web design and development studio. Get a free website preview: https://web.codebunny.net/free-website-preview/
