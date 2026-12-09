# Core Web Vitals Explained for Business Owners

Source: https://web.codebunny.net/blog/core-web-vitals-explained/
Author: Bhavansh Arora, founder of Code Bunny (https://web.codebunny.net/about/)
Published: 2026-11-16 · Updated: 2026-11-16 · Topic: SEO & AI Search · 3 min read

> What Core Web Vitals are, why they matter for rankings and conversions, how to check yours and the most common fixes, explained without jargon.

## Key takeaways
- Core Web Vitals measure loading speed, responsiveness and visual stability
- They affect rankings a little and conversions a lot
- Check them free with PageSpeed Insights and Search Console
- Images, fonts and third-party scripts cause most problems

Core Web Vitals are Google's way of measuring whether a page is pleasant to use. They're three numbers. You don't need to be technical to understand them, and knowing what they mean will help you have a much better conversation with whoever looks after your website.

## The three metrics

### Largest Contentful Paint (LCP): how fast it loads

The time until the biggest thing on screen (usually the main image or headline) appears.

- **Good:** under 2.5 seconds
- **Poor:** over 4 seconds

### Interaction to Next Paint (INP): how fast it responds

How quickly the page reacts when someone taps or clicks.

- **Good:** under 200 milliseconds
- **Poor:** over 500 milliseconds

### Cumulative Layout Shift (CLS): how stable it is

Whether things jump around as the page loads. You've felt this when you go to tap a button and an advert pushes it away.

- **Good:** under 0.1
- **Poor:** over 0.25

## Why they matter

**Rankings.** Core Web Vitals are part of Google's page experience signals. They won't lift a weak page above a great one, but between similar pages, the better experience tends to win.

**Conversions.** This is the bigger effect. Slow, jumpy pages lose visitors. A site that loads in two seconds instead of five keeps far more of the people you've worked hard to attract.

**Mobile.** Google measures the mobile experience, where connections and processors are slower.

## How to check yours

1. Go to PageSpeed Insights (https://pagespeed.web.dev/)
2. Enter your URL
3. Look at the mobile tab first

You'll see two kinds of data:

- **Field data:** real experiences of your visitors over the last 28 days. This is what Google uses.
- **Lab data:** a simulated test, useful for diagnosing.

For the whole site, open **Search Console** and look at the Core Web Vitals report, which groups pages into good, needs improvement and poor. See our Search Console guide (/blog/google-search-console-guide/).

## Common causes and fixes

### Slow LCP

| Cause | Fix |
| --- | --- |
| Huge hero image | Compress, resize, use WebP |
| Image loads late | Prioritise it; don't lazy-load the hero |
| Slow server | Better hosting or a CDN |
| Render-blocking CSS and fonts | Preload fonts, trim unused CSS |

### Poor INP

| Cause | Fix |
| --- | --- |
| Heavy JavaScript | Remove unused scripts, defer the rest |
| Too many third-party tools | Audit chat widgets, trackers and embeds |
| Bloated page builders | Simplify or rebuild |

### High CLS

| Cause | Fix |
| --- | --- |
| Images without dimensions | Set width and height |
| Late-loading fonts | Use `font-display: swap` and preload |
| Banners and embeds injected late | Reserve space for them |

More on images in our image SEO guide (/blog/image-seo/).

## The usual suspects

In our audits, three things account for most failing sites:

1. **Unoptimised images**
2. **Too many plugins and third-party scripts**
3. **Heavy themes or page builders**

Fixing images alone often moves a site from red to green.

## Can animations and good scores coexist?

Yes. Animation only hurts when it's implemented carelessly. This site uses scroll effects, a WebGL background and page transitions while keeping its first load light, because scripts are deferred and images are optimised. See website animations and performance (/blog/website-animations-performance/).

## What score should I aim for?

Aim for all three metrics in the "good" range on mobile. Don't obsess over a perfect 100 lab score; real-user data matters more.

## When to rebuild

If your site is built on a platform or theme that makes good scores impossible, patching costs more than starting fresh. See 12 signs you need a new website (/blog/signs-you-need-a-new-website/).

## Frequently asked questions

### Do Core Web Vitals affect rankings a lot?
They're one factor among many. Content relevance matters more, but speed can be the tiebreaker and strongly affects conversions.

### Why is my desktop score good and mobile poor?
Phones have slower processors and connections. Google assesses mobile, so that's the score to fix.

### How long until improvements show?
Lab scores change immediately. Field data in Search Console updates over about 28 days.

---

Code Bunny is a founder-led web design and development studio. Get a free website preview: https://web.codebunny.net/free-website-preview/
