# Building with faith, systems &amp; patience.

**Swaid Athimannil** — young Muslim entrepreneur, AI automation builder, and founder of [Alomato](https://swaidathimannil.github.io/alomato/) in Kerala, India. Building in public: the wins, the failures, and the lessons.

Live site: https://swaidathimannil.github.io/swaidathimannil/

## About the site

A dependency-free, single-page personal site for Swaid Athimannil, designed as a premium sibling to the Alomato studio site. The theme is "Obsidian & Gold": near-black navy, warm gold, ivory type, and a single sky-blue note borrowed from the original *sa* logo.

- No build step, no frameworks, no third-party requests. Everything is relative-path HTML, CSS, JS, and self-hosted fonts.
- Content is fully readable without JavaScript; motion, the mobile drawer, and scroll reveals are progressive enhancements.
- Every interactive control is a real link or button, focus-visible styles are explicit, and `prefers-reduced-motion` is respected.

## Preview

```bash
python3 -m http.server 4173 --bind 0.0.0.0
```

Open `http://localhost:4173/`.

## Structure

```
index.html                     single page, inline SVG icon sprite + JSON-LD
assets/css/site.css            complete design system
assets/js/site.js              nav, drawer, scroll reveal, active-section state
assets/fonts/                  subset WOFF2: Plus Jakarta Sans (variable),
                               Instrument Serif (roman + italic) + OFL licences
assets/img/hero/               AI-generated 4K art (16:9 + 9:16) in AVIF/WebP
assets/img/work/               4K Alomato case-study art in AVIF/WebP (640–4096)
assets/img/og/                 1200×630 social cards
scripts/build_images.py        reproducible image pipeline (Pillow + numpy)
scripts/subset_fonts.py        reproducible font subsetting (fontTools)
scripts/generate_icons.py      legacy icon generator (kept for reference)
scripts/check_site.py          offline link / markup / SEO validation
llms.txt                       condensed, factual site guide for answer engines
robots.txt                     crawl rules incl. explicit AI-bot allows
sitemap.xml                    canonical URL + image sitemap entries
feed.xml                       lightweight RSS for journey updates
site.webmanifest               installable app metadata and shortcuts
```

## Images — 4K with speed optimisation

All raster artwork ships as **AVIF + WebP ladders**, so a phone downloads ~17–70 KB while a Retina desktop can receive the 4096 px master:

| Asset | Variants | Master |
| --- | --- | --- |
| Hero cinematic art | 1280 / 1920 / 2560 / 4096 px (16:9) | 4096 px |
| Hero portrait art | 720 / 1080 / 1920 px (9:16) | 1920 px |
| Case-study interiors | 640 / 1280 / 2560 / 4096 px | 4096×6144 |
| Social cards | 1200×630 JPEG | — |

Speed choices: `fetchpriority="high"` + `preload` with `imagesrcset` for the LCP art only, lazy loading + `decoding="async"` for everything below the fold, intrinsic `width`/`height` on every image to prevent layout shift, and art-directed `<picture>` breakpoints (portrait crop on phones).

Rebuild with:

```bash
python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements-images.txt fonttools brotli
.venv/bin/python scripts/build_images.py
.venv/bin/python scripts/subset_fonts.py
```

## SEO and AI discoverability

- Unique title/description, canonical URL, Open Graph (`profile` type), Twitter card, and `max-image-preview:large`.
- One `@graph` JSON-LD block covers `Person`, `WebSite`, `WebPage`, `ProfilePage`, and `FAQPage`; entity links point at Alomato with a stable `@id`.
- The visible FAQ text is mirrored 1:1 in structured data (checked by `scripts/check_site.py`).
- `llms.txt` gives answer engines a plain-language, citation-friendly summary with explicit caveats; `robots.txt` allows named AI crawlers; `feed.xml` provides an update signal; `sitemap.xml` includes image entries.
- Copy is written in extractable answer form (short factual sentences, dated freshness, direct "who / what / how to contact" answers).

## Validate

```bash
python3 scripts/check_site.py
```

Checks local links, anchors, duplicate IDs, alt text, intrinsic dimensions, 4K masters, metadata ranges, JSON-LD coverage, FAQ parity, font files, and licence files. Exits non-zero on failure.

## Notes

- `photo.jpg` (the original sky-blue *sa* logo) is preserved unmodified; the site uses circular crops of it.
- Case-study imagery and the Alomato mark come from the companion Alomato repository; financial figures on the cards are labelled worked examples, not guarantees.
- If the published domain changes, update canonicals, Open Graph URLs, `sitemap.xml`, `robots.txt`, `llms.txt`, and `feed.xml` together.
