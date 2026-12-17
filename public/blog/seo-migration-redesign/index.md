# How to Redesign Your Website Without Losing SEO

Source: https://web.codebunny.net/blog/seo-migration-redesign/
Author: Bhavansh Arora, founder of Code Bunny (https://web.codebunny.net/about/)
Published: 2026-11-16 · Updated: 2026-11-16 · Topic: SEO & AI Search · 3 min read

> A step-by-step guide to protecting your Google rankings during a website redesign or migration: URL mapping, 301 redirects, content, testing and monitoring.

## Key takeaways
- Most ranking losses after a redesign come from missing redirects
- Map every old URL to its closest new equivalent before launch
- Keep the content and titles that already rank
- Monitor Search Console closely for the first month

A redesign should make your site rank better: it's faster, clearer and better structured. Yet redesigns are one of the most common causes of sudden traffic loss. The reason is almost always the same. URLs changed, nobody set up redirects, and Google found a site full of dead ends.

Follow these steps and you'll keep what you've earned.

If you'd like the move handled for you, see our website redesign services (/services/website-redesign/).

## Before: take stock

### 1. Crawl your current site

Use Screaming Frog (free up to 500 URLs) or a similar tool to export every URL, title, description and H1.

### 2. Identify your valuable pages

In Search Console, export the Pages report for the past 12 to 16 months. Sort by clicks. In analytics, find pages that drive enquiries. These are the pages you can't afford to break.

### 3. Find pages with backlinks

Check Search Console's Links report for pages other sites link to. Their URLs must be preserved or redirected.

### 4. Record benchmarks

Note current traffic, rankings for key terms and conversion numbers so you can compare afterwards.

## During: plan the move

### 5. Keep URLs where you can

If a URL ranks, the safest option is not to change it.

### 6. Build a redirect map

A spreadsheet:

| Old URL | New URL | Notes |
| --- | --- | --- |
| /about.html | /about/ | |
| /services.html#seo | /services/seo/ | Split into own page |
| /old-blog-post | /blog/new-slug/ | Updated |
| /discontinued-service | /services/ | Closest relevant page |

Rules:

- Every old URL gets a destination
- Redirect to the most relevant page, not everything to the homepage
- Use 301 (permanent) redirects
- Avoid chains: A should go straight to C, not via B

### 7. Preserve what works

For pages that rank:

- Keep the main topic, headings and substantial content
- Keep or improve the title tag
- Don't cut a detailed page down to two sentences for design reasons

### 8. Carry over technical elements

- Title tags (/blog/title-tags-meta-descriptions/) and meta descriptions
- Schema markup (/blog/schema-markup-guide/)
- Canonical tags
- Image alt text
- Analytics and tag manager code
- Any verification codes

### 9. Build on staging, blocked from search

Use a staging URL with noindex or password protection so the unfinished site isn't indexed.

## Launch day

### 10. Remove the noindex

The most common launch mistake is going live with search engines still blocked.

### 11. Implement and test redirects

Test a sample of old URLs. Each should land on the right page with a 301 status.

### 12. Submit the new sitemap

In Search Console and Bing Webmaster Tools.

### 13. Check robots.txt

Make sure it isn't blocking the new site.

### 14. Test everything

Forms, phone links, booking, payments, mobile layout, speed.

## After: monitor

### 15. Watch Search Console daily for two weeks

- **Pages report:** 404 errors and "not indexed" reasons
- **Performance:** clicks and impressions for your key pages

Fix 404s by adding missing redirects.

### 16. Update external links you control

Google Business Profile (/blog/google-business-profile-optimization/), social profiles, directory listings, email signatures.

### 17. Compare with benchmarks

A dip in the first couple of weeks is normal as Google recrawls. Traffic should recover and then improve. A sustained drop after four weeks needs investigation.

## Changing domain too?

A domain change adds steps:

- Redirect every URL on the old domain to the same path on the new one
- Use Search Console's Change of Address tool
- Keep the old domain registered and redirecting for at least a year, ideally permanently

## Platform changes

Moving from WordPress, Wix or Squarespace to a custom build (or vice versa) usually changes URL formats. That makes the redirect map essential. On this site, for example, old `.html` URLs redirect to clean folder-style URLs.

## What to do if rankings have already dropped

1. Check for a leftover noindex or robots.txt block
2. Find 404s in Search Console and redirect them
3. Compare old and new versions of key pages (use the Wayback Machine) and restore missing content
4. Check titles and headings weren't changed for the worse
5. Confirm the site isn't slower than before

Most losses are recoverable if you act within a few weeks.

For the complete project plan, see our 30-step website redesign checklist (/blog/website-redesign-checklist/).

## Frequently asked questions

### How long do redirects need to stay in place?
Indefinitely is best. At minimum, a year.

### Will I lose rankings temporarily?
Small fluctuations are normal for a few weeks. With correct redirects, rankings usually stabilise or improve.

### Can I redirect all old pages to the homepage?
No. Google treats irrelevant redirects like missing pages. Redirect each to its closest match.

---

Code Bunny is a founder-led web design and development studio. Get a free website preview: https://web.codebunny.net/free-website-preview/
