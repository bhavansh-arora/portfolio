# How to Make Your Photography Website Load Fast (Without Losing Quality)

Source: https://web.codebunny.net/blog/photography-website-speed/
Author: Bhavansh Arora, founder of Code Bunny (https://web.codebunny.net/about/)
Published: 2026-11-16 · Updated: 2026-11-16 · Topic: Photographers & Filmmakers · 3 min read

> Practical steps to speed up an image-heavy photography website: formats, sizing, lazy loading, galleries and video, with no visible loss in quality.

## Key takeaways
- Export at the size the image is displayed, not full resolution
- WebP or AVIF cut file sizes dramatically with no visible difference
- Lazy-load everything below the first screen
- Load video players only when someone clicks play

Photographers (/industries/photographers/) face a real tension: the work has to look incredible, and incredible images are heavy. A slow site loses couples before they've seen a single frame, and Google ranks slow pages lower. The good news is that you can have both speed and quality. It comes down to how images are prepared and delivered.

## Why speed matters more for photographers

- Most couples arrive on a phone, often on mobile data
- Portfolio pages carry dozens of images
- Visitors compare several photographers in one sitting; the slow tab gets closed
- Google's Core Web Vitals reward fast-loading pages (explained here (/blog/core-web-vitals-explained/))

## Step 1: export at display size

A camera file might be 8,000 pixels wide. Your website shows it at 1,600 at most. Uploading the original forces every visitor to download four or five times more than they can see.

**Guidelines:**

| Use | Width to export |
| --- | --- |
| Full-width hero | 2,000 to 2,400 px |
| Gallery image | 1,400 to 1,800 px |
| Grid thumbnail | 600 to 800 px |

## Step 2: use modern formats

**WebP** is supported by every modern browser and is typically 25 to 35% smaller than JPEG at the same visual quality. **AVIF** is smaller still. Export JPEGs from Lightroom at around 80 quality, then convert to WebP at 75 to 82 with a tool like Squoosh, ShortPixel or your site's built-in optimiser.

At normal viewing sizes, nobody can tell the difference. You'll see it in your load times.

## Step 3: serve the right size to each device

A phone doesn't need the desktop version. Responsive images (`srcset`) let the browser choose the smallest file that still looks sharp on that screen. A good custom build or a quality platform handles this automatically; if yours doesn't, it's worth fixing.

## Step 4: lazy-load below the fold

Only the first image or two should load immediately. Everything else should load as the visitor scrolls towards it. This single change can turn a ten-second page into a two-second one.

## Step 5: reserve space for images

If images pop in and shove the text around, the page feels janky and Google counts it against you (it's called layout shift). Setting width and height on every image reserves the space before it loads.

## Step 6: tame your galleries

- **Paginate or "load more"** for galleries beyond 40 to 60 images
- **Avoid heavy slider plugins** that load every slide up front
- **Use a lightbox** that loads the large version only on click

## Step 7: handle video carefully

- Compress background loops hard and keep them short
- Always set a poster image
- For Vimeo and YouTube, show a thumbnail and load the player on click

More in wedding videographer websites (/blog/wedding-videographer-website/).

## Step 8: trim everything else

- **Fonts:** two families at most, self-hosted or preloaded
- **Plugins and widgets:** each one adds weight; remove those you don't need
- **Third-party scripts:** chat widgets, pixels and Instagram feeds are common culprits
- **Hosting:** a good host with a CDN delivers images from a server near the visitor

## How to test

1. Open PageSpeed Insights (https://pagespeed.web.dev/) and test your homepage (/blog/homepage-design-best-practices/) and a gallery page on mobile.
2. Look at **Largest Contentful Paint**; aim for under 2.5 seconds.
3. Check the "properly size images" and "next-gen formats" suggestions.
4. Test on a real phone on mobile data, not only on office Wi-Fi.

## What we do on photography builds

On sites like the ones below, every image is exported in multiple sizes as WebP, lazy-loaded with reserved space, and the hero is prioritised so it appears first. That's how a gallery-rich homepage still loads quickly.

## Frequently asked questions

### Will compressing images make them look worse?
Not at sensible settings. At WebP quality 75 to 82 and display size, the difference is invisible to visitors.

### What file size should I aim for?
Under 300 KB for large images and under 100 KB for thumbnails is a good target.

### Is my platform the problem?
Sometimes. If you've optimised images and the site is still slow, the template or plugins may be the bottleneck. We're happy to take a look.

---

Code Bunny is a founder-led web design and development studio. Get a free website preview: https://web.codebunny.net/free-website-preview/
