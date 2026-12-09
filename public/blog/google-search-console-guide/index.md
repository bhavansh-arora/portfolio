# Google Search Console for Beginners: What to Check and Why

Source: https://web.codebunny.net/blog/google-search-console-guide/
Author: Bhavansh Arora, founder of Code Bunny (https://web.codebunny.net/about/)
Published: 2026-11-16 · Updated: 2026-11-16 · Topic: SEO & AI Search · 3 min read

> A beginner's guide to Google Search Console: setup, the reports that matter, how to find quick SEO wins and a simple monthly routine for small businesses.

## Key takeaways
- Search Console is free and shows exactly how Google sees your site
- The Performance report reveals the searches you appear for and where you rank
- The Pages report tells you which pages aren't indexed and why
- Fifteen minutes a month is enough to catch problems and find opportunities

Google Search Console is a free tool from Google that shows how your website performs in search: which queries bring people to you, which pages are indexed and what's going wrong. If you only use one SEO tool, make it this one.

## Setting up

1. Go to search.google.com/search-console (https://search.google.com/search-console)
2. Add your site as a **Domain property** (covers all versions) and verify through a DNS record, or as a **URL prefix** and verify with an HTML tag
3. Submit your sitemap under **Sitemaps** (usually `yourdomain.com/sitemap.xml`)

Data starts appearing within a couple of days.

## The Performance report

This is where you'll spend most of your time.

### Four numbers

- **Clicks:** visits from Google search
- **Impressions:** how often you appeared
- **CTR:** clicks divided by impressions
- **Average position:** your typical ranking

### Queries

The actual searches you showed up for. Look for:

- Searches you didn't know you ranked for
- Queries with lots of impressions and few clicks
- Queries where you rank between positions 5 and 20

### Pages

Which pages bring traffic. Click a page, then switch to Queries to see what it ranks for.

### Filters

Compare date ranges, filter by country or device, and search for queries containing a word such as your town.

## Finding quick wins

### 1. "Almost there" keywords

Filter for position 8 to 20. These are within reach of page one. Improve the page: better content, clearer title, more internal links.

### 2. Low click-through rate

High impressions but low CTR means your title and description aren't enticing. Rewrite them. See title tags and meta descriptions (/blog/title-tags-meta-descriptions/).

### 3. Content ideas

Queries you appear for without a dedicated page are topics to write about. See how to write a blog post that ranks (/blog/how-to-write-a-blog-post-that-ranks/).

## The Pages (indexing) report

Shows which pages Google has indexed and which it hasn't, with reasons.

| Status | Meaning | Action |
| --- | --- | --- |
| Not found (404) | Page doesn't exist | Redirect or fix the link |
| Excluded by noindex | You've told Google not to index it | Remove tag if unintended |
| Crawled, currently not indexed | Google saw it and wasn't convinced | Improve content, add internal links |
| Duplicate without canonical | Similar pages | Set canonical or merge |
| Redirect | Normal for redirected URLs | Usually fine |

Not every excluded URL is a problem. Focus on important pages that should be indexed and aren't.

## URL Inspection

Paste any URL to see whether it's indexed, when it was last crawled and how Google renders it. Use **Request indexing** after publishing or updating a page.

## Experience reports

- **Core Web Vitals:** speed and stability by page group (explained (/blog/core-web-vitals-explained/))
- **HTTPS:** confirms pages are served securely

## Enhancements

Shows structured data Google has found (FAQs, breadcrumbs, products, reviews) and any errors. See the schema markup guide (/blog/schema-markup-guide/).

## Links

- **External links:** who links to you and to which pages
- **Internal links:** which of your pages have the most links; important pages should be near the top (internal linking guide (/blog/internal-linking-guide/))

## Security and manual actions

Hopefully empty. If Google detects hacking or applies a penalty, it's reported here.

## A 15-minute monthly routine

1. **Performance:** compare the last 28 days with the previous period. Note rises and falls.
2. **Queries:** scan for new terms and "almost there" keywords.
3. **Pages report:** check for new errors.
4. **Core Web Vitals:** any pages slipping?
5. **Pick one action** for the month: improve a page, rewrite a title, fix an error.

## Bing Webmaster Tools

Set this up too. It's free, imports your Search Console settings, and Bing's index powers several AI assistants. See how to get mentioned in AI search (/blog/ai-search-optimization/).

## Frequently asked questions

### Is Search Console the same as Google Analytics?
No. Search Console shows how you appear in Google search. Analytics shows what visitors do once they're on your site. Use both.

### Why don't the numbers match my analytics?
They measure different things in different ways. Small discrepancies are normal.

### How far back does the data go?
Sixteen months. Export reports periodically if you want a longer history.

---

Code Bunny is a founder-led web design and development studio. Get a free website preview: https://web.codebunny.net/free-website-preview/
