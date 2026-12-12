# Schema Markup for Small Businesses: A Plain-English Guide

Source: https://web.codebunny.net/blog/schema-markup-guide/
Author: Bhavansh Arora, founder of Code Bunny (https://web.codebunny.net/about/)
Published: 2026-11-16 · Updated: 2026-11-16 · Topic: SEO & AI Search · 3 min read

> What schema markup is, which types matter for small businesses, how to add it and how it helps you earn rich results and AI visibility.

## Key takeaways
- Schema is a label that tells search engines exactly what your content means
- LocalBusiness, Service, FAQ, Review and Article are the types most small businesses need
- It can earn rich results such as stars, FAQs and business details in search
- JSON-LD is the recommended format and can be added without changing how your page looks

Search engines are good at reading text, but they still have to guess what it means. Is "Dan Reynolds" a person, a business or a place? Is "5.0" a rating or a version number? Schema markup removes the guessing. It's a standard vocabulary that labels your content so machines understand it precisely.

## What it looks like

Schema is usually added as a block of JSON-LD code in your page's HTML. Visitors never see it. A simple example for a local business (/industries/local-business/):

`{"@type": "LocalBusiness", "name": "Harbour Dental", "telephone": "+44 1904 000000", "address": {...}, "openingHours": "Mo-Fr 09:00-17:30"}`

That tells Google, Bing and AI assistants: this is a business, here's its name, phone, address and hours.

## Why it matters

- **Rich results.** Stars, prices, FAQs, breadcrumbs and event details can appear in your search listing, making it bigger and more clickable.
- **Clarity.** Search engines are more confident about what you offer and where.
- **Knowledge panels and maps.** Consistent business data supports your local presence.
- **AI answers.** Assistants rely on structured, unambiguous information. See how to get mentioned in AI search (/blog/ai-search-optimization/).

Schema doesn't guarantee rich results or rankings. It makes you eligible and removes ambiguity.

## The types small businesses need

### Organization / LocalBusiness

Your name, logo, contact details, address, hours, areas served and social profiles. Use the most specific subtype available: `Dentist`, `HairSalon`, `Plumber`, `Restaurant`, `LegalService`.

### Service

Describes each service you offer, who provides it and where.

### Product and Offer

For anything with a price: products, packages, templates (/templates/). Enables price and availability in results.

### FAQPage

Marks up question-and-answer sections so machines can read them cleanly.

### Review and AggregateRating

Shows ratings for products and services. Follow Google's rules: reviews must be genuine and visible on the page, and self-serving reviews of your own business aren't eligible for star snippets.

### Article / BlogPosting

For articles: headline, author, dates and image. Supports author credibility.

### BreadcrumbList

Shows the page's position in your site, often displayed in search results.

### Person

For founders, practitioners and authors: name, role and credentials.

### Event, Course, Recipe, JobPosting

Use when relevant; each can unlock its own rich result.

## How to add schema

1. **If you have a developer or a custom site:** have JSON-LD added to each page template. It should be generated from your real content so it never goes out of date.
2. **On WordPress:** plugins like Rank Math or Yoast add basic schema; check the output.
3. **On builders:** Wix and Squarespace (/blog/custom-website-vs-wix-squarespace/) add some automatically; extra types can often be added through a code block.
4. **By hand:** use Google's Structured Data Markup Helper or a generator, then paste the code into the page head.

## Test it

- **Rich Results Test** (search.google.com/test/rich-results) shows which rich results a page is eligible for
- **Schema Markup Validator** (validator.schema.org) checks syntax
- **Search Console** reports errors under Enhancements

## Rules to follow

- Mark up only content that's visible on the page
- Keep it accurate and current
- Don't mark up fake reviews or misleading information
- Use the most specific type that fits

Breaking the rules can lead to a manual action that removes rich results.

## A sensible starting set

| Page | Schema |
| --- | --- |
| Homepage | Organization or LocalBusiness, WebSite |
| Service pages | Service, FAQPage, BreadcrumbList |
| Location pages | LocalBusiness with areaServed, FAQPage |
| Product pages | Product, Offer |
| Blog posts | BlogPosting, BreadcrumbList, FAQPage |
| About page | Person, AboutPage |

Every page on this site uses that structure. It's part of every Code Bunny build.

## Frequently asked questions

### Does schema improve rankings directly?
Not directly, but richer listings earn more clicks and clearer data helps search engines match you to the right searches.

### Is schema hard to maintain?
Not when it's generated automatically from your page content. Hand-written schema needs updating whenever details change.

### Will schema make stars appear next to my site?
Only for eligible types and genuine reviews. Google no longer shows stars for a business's own reviews of itself on its own site.

---

Code Bunny is a founder-led web design and development studio. Get a free website preview: https://web.codebunny.net/free-website-preview/
