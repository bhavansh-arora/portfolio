# Image SEO: How to Optimise Images for Speed and Search

Source: https://web.codebunny.net/blog/image-seo/
Author: Bhavansh Arora, founder of Code Bunny (https://web.codebunny.net/about/)
Published: 2026-11-16 · Updated: 2026-11-16 · Topic: SEO & AI Search · 3 min read

> A practical image SEO guide: file formats, sizing, compression, file names, alt text, lazy loading and structured data, for faster pages and better rankings.

## Key takeaways
- Images are usually the heaviest part of a page, so optimising them is the fastest speed win
- Use WebP or AVIF, sized to how they're displayed
- Descriptive file names and alt text help search engines and screen-reader users
- Lazy-load everything below the first screen and always set dimensions

Images make a website feel alive. They're also the main reason most websites are slow. Image SEO is about getting both: pictures that look great, load fast and help you get found in search.

## 1. Choose the right format

| Format | Best for |
| --- | --- |
| WebP | Almost everything; small files, wide support |
| AVIF | Even smaller; excellent for photos |
| JPEG | Fallback for photos |
| PNG | Graphics needing transparency, when WebP isn't an option |
| SVG | Logos, icons and simple illustrations |

For most sites, converting JPEGs and PNGs to WebP cuts image weight by a quarter to a third with no visible difference.

## 2. Resize before you upload

Don't upload a 6,000-pixel photo to display at 800 pixels. Export at the largest size it will actually appear, typically:

- Full-width hero: 1,800 to 2,400 px
- Content image: 1,200 to 1,600 px
- Thumbnail: 400 to 800 px

## 3. Compress

Aim for quality settings of roughly 75 to 82 for WebP. Tools: Squoosh, TinyPNG, ImageOptim, ShortPixel, or your platform's built-in optimiser.

Targets: under 200 to 300 KB for large images, under 100 KB for smaller ones.

## 4. Serve responsive images

Use `srcset` so phones get a smaller file than desktops. Modern platforms and well-built custom sites do this automatically.

## 5. Lazy-load

Images below the first screen should load only as the visitor scrolls. Add `loading="lazy"`. Don't lazy-load the main hero image; prioritise it so it appears immediately.

## 6. Set width and height

Declaring dimensions lets the browser reserve space, preventing content from jumping as images load. This improves your layout shift score. See Core Web Vitals explained (/blog/core-web-vitals-explained/).

## 7. Name files descriptively

Before uploading, rename:

- `IMG_4821.jpg` → `kitchen-renovation-leeds-oak-worktop.webp`

Use lowercase words separated by hyphens. Describe what's in the image.

## 8. Write good alt text

Alt text describes an image for people using screen readers and for search engines.

- Describe what's in the picture, concisely
- Include a keyword only if it fits naturally
- Skip "image of" or "picture of"
- Leave decorative images with empty alt (`alt=""`)

Good: "Bride and groom walking through vineyard at sunset"

Bad: "wedding photographer chicago best wedding photographer illinois"

## 9. Add context

Search engines use the text around an image to understand it. Place images near relevant headings and paragraphs, and use captions where they help.

## 10. Use original images

Real photos of your work, team and premises outperform stock images for trust, and can rank in image search. Stock photos appear on thousands of sites.

## 11. Consider image search

For visual businesses (photographers (/industries/photographers/), designers, salons (/industries/salons-spas/), restaurants, manufacturers) Google Images and Google Lens can send real traffic. Descriptive names, alt text and surrounding content all help.

## 12. Add structured data

Product, Recipe and Article schema can include images, making them eligible for rich results. See our schema markup guide (/blog/schema-markup-guide/).

## 13. Social sharing images

Set an Open Graph image (1200 × 630 px) for each key page so links look good when shared on Facebook, LinkedIn and WhatsApp (/blog/whatsapp-for-business-website/).

## How to audit your images

1. Run PageSpeed Insights (https://pagespeed.web.dev/) on your main pages
2. Look for "Properly size images", "Serve images in next-gen formats" and "Defer offscreen images"
3. Check total page weight; images are usually the bulk
4. Fix the largest files first

## A quick workflow

1. Export at display size
2. Rename descriptively
3. Convert to WebP and compress
4. Upload with width and height set
5. Write alt text
6. Lazy-load if below the fold

## Image-heavy sites

Portfolios and galleries need extra care. We cover the specifics in how to make your photography website load fast (/blog/photography-website-speed/).

## Frequently asked questions

### Does alt text help rankings?
It helps search engines understand images and can improve image search visibility. Its main purpose is accessibility (/blog/website-accessibility-basics/).

### Is WebP supported everywhere?
Yes, by all modern browsers.

### How many images are too many?
There's no limit if they're optimised and lazy-loaded. Unoptimised, even a few can slow a page badly.

---

Code Bunny is a founder-led web design and development studio. Get a free website preview: https://web.codebunny.net/free-website-preview/
