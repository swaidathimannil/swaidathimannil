"""Offline validation for the personal site: links, assets, markup, SEO.

    python3 scripts/check_site.py

Fails loudly on missing local files, broken anchors, duplicate IDs, missing
alt text, missing meta/structured data, and unoptimised image references.
Requires Pillow (scripts/requirements-icons.txt).
"""
from __future__ import annotations

import base64
import json
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "index.html").read_text()
ERRORS: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        ERRORS.append(message)


class Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: set[str] = set()
        self.duplicates: set[str] = set()
        self.refs: list[tuple[str, str]] = []  # (attr, value)
        self.imgs: list[dict[str, str]] = []
        self.stack: list[str] = []
        self.head_depth = 0
        self.scripts: list[str] = []
        self._in_script = False
        self._in_head = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_d = {k: (v or "") for k, v in attrs}
        if tag == "head":
            self._in_head = True
        if tag == "script" and attrs_d.get("type") == "application/ld+json":
            self._in_script = True
        if "id" in attrs_d:
            if attrs_d["id"] in self.ids:
                self.duplicates.add(attrs_d["id"])
            self.ids.add(attrs_d["id"])
        if tag == "img":
            self.imgs.append(attrs_d)
        for key in ("src", "href", "imagesrcset"):
            if attrs_d.get(key):
                value = attrs_d[key]
                # parse simple srcset lists into individual urls
                for candidate in value.split(","):
                    url = candidate.strip().split(" ")[0]
                    if url:
                        self.refs.append((key, url))

    def handle_endtag(self, tag: str) -> None:
        if tag == "head":
            self._in_head = False
        if tag == "script":
            self._in_script = False

    def handle_data(self, data: str) -> None:
        if self._in_script:
            self.scripts.append(data)


page = Page()
page.feed(HTML)
page.close()

# ── Local file + anchor integrity ──────────────────────────────────────
for attr, ref in page.refs:
    if ref.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:")):
        if ref.startswith("data:") and ";base64," in ref:
            base64.b64decode(ref.split(",", 1)[1], validate=True)
        if ref.startswith("#") and len(ref) > 1:
            check(ref[1:] in page.ids, f"Missing in-page anchor: {ref}")
        continue
    url = urlsplit(ref)
    if url.path:
        check((ROOT / unquote(url.path)).is_file(), f"Missing local asset: {ref}")
    if url.fragment:
        check(unquote(url.fragment) in page.ids, f"Missing fragment: {ref}")

check(not page.duplicates, f"Duplicate IDs: {sorted(page.duplicates)}")

# ── Images: alt, dimensions, lazy loading, 4K masters ─────────────────
for img in page.imgs:
    if "alt" not in img:
        ERRORS.append(f"Image missing alt attribute: {img.get('src')}")
    if not (img.get("loading") == "eager" or "fetchpriority" in img or img.get("loading") == "lazy"):
        ERRORS.append(f"Image missing loading strategy: {img.get('src')}")
    if "width" not in img or "height" not in img:
        ERRORS.append(f"Image missing intrinsic dimensions: {img.get('src')}")

work = sorted((ROOT / "assets/img/work").glob("*-4096.webp"))
check(len(work) == 3, "Expected three 4K case-study masters in assets/img/work")
for path in work:
    with Image.open(path) as image:
        check(image.width >= 4000, f"{path.name} is not 4K ({image.width}px)")

hero = sorted((ROOT / "assets/img/hero").glob("hero-16x9-4096.*"))
check(len(hero) == 2, "Hero art should ship 4K AVIF and WebP variants")

# ── SEO / metadata ────────────────────────────────────────────────────
def head(pattern: str) -> str | None:
    return re.search(pattern, HTML, re.S)


check(bool(head(r"<title>([^<]{20,70})</title>")), "Title missing or out of length range")
check(bool(head(r'<meta name="description" content="([^"]{120,160})"')), "Meta description missing or out of range")
check(bool(head(r'<link rel="canonical" href="https://')), "Canonical URL missing")
check(bool(head(r'<meta property="og:image" content="https://')), "Open Graph image missing")
check(bool(head(r'<meta name="twitter:card" content="summary_large_image"')), "Twitter card missing")
check(bool(head(r'<link rel="alternate" type="text/plain" href="llms.txt"')), "llms.txt alternate missing")

for name in ("robots.txt", "sitemap.xml", "llms.txt", "feed.xml", "site.webmanifest"):
    check((ROOT / name).is_file(), f"Missing {name}")

try:
    sitemap = ET.parse(ROOT / "sitemap.xml").getroot()
    check(len(list(sitemap)) >= 1, "Sitemap has no URLs")
except ET.ParseError as exc:  # pragma: no cover
    ERRORS.append(f"sitemap.xml invalid: {exc}")

try:
    ET.parse(ROOT / "feed.xml")
except ET.ParseError as exc:  # pragma: no cover
    ERRORS.append(f"feed.xml invalid: {exc}")

try:
    json.loads((ROOT / "site.webmanifest").read_text())
except json.JSONDecodeError as exc:  # pragma: no cover
    ERRORS.append(f"site.webmanifest invalid: {exc}")

# ── Structured data ──────────────────────────────────────────────────
check(len(page.scripts) == 1, "Expected exactly one JSON-LD block")
if page.scripts:
    data = json.loads(page.scripts[0])
    graph = data.get("@graph", [])
    types = {node.get("@type") for node in graph}
    for expected in ("Person", "WebSite", "WebPage", "FAQPage", "ProfilePage"):
        check(expected in types, f"JSON-LD missing {expected}")
    faq = next((node for node in graph if node.get("@type") == "FAQPage"), None)
    if faq:
        check(len(faq["mainEntity"]) >= 5, "FAQ structured data needs at least 5 questions")
    person = next((node for node in graph if node.get("@type") == "Person"), None)
    if person:
        check(bool(person.get("sameAs")), "Person block missing sameAs links")

# ── Content / accessibility contracts ────────────────────────────────
for anchor in ("about", "work", "systems", "company", "journey", "now", "answers", "follow"):
    check(anchor in page.ids, f"Missing section #{anchor}")

check('class="skip-link"' in HTML, "Skip link missing")

symbols = set(re.findall(r'<symbol id="([^"]+)"', HTML))
uses = set(re.findall(r'<use href="#([^"]+)"', HTML))
check(uses <= symbols, f"Icon <use> targets missing symbols: {sorted(uses - symbols)}")
check(len(symbols) - len(uses) == 0, f"Unused icon symbols: {sorted(symbols - uses)}")
check(HTML.count("<h1") == 1, "Page should have exactly one h1")
for bad in ("😀", "🎯", "🔁", "⚙️", "🏗️", "📚", "📣", "▶️", "✉️", "📸", "💬", "🤖"):
    check(bad not in HTML, f"Decorative emoji still present: {bad}")

# FAQ questions visible in HTML must match the JSON-LD FAQPage.
if page.scripts:
    raw = page.scripts[0]
    check("Are the case-study" not in raw, "FAQ copy drifted: remove stale questions")
    for question in re.findall(r'<summary><span>\d+</span>([^<]+)<i', HTML):
        check(question.replace("&amp;", "&") in raw or question.replace("&#8217;", "'") in raw,
              f"Visible FAQ not mirrored in JSON-LD: {question[:40]}")

# ── Fonts & CSS ──────────────────────────────────────────────────────
css = (ROOT / "assets/css/site.css").read_text()
for font in re.findall(r'url\("\.\./fonts/([^"]+)"\)', css):
    check((ROOT / "assets/fonts" / font).is_file(), f"Missing font: {font}")
check((ROOT / "assets/fonts/OFL-InstrumentSerif.txt").is_file(), "Instrument Serif licence missing")

# ── CSS structural health (guards layout regressions) ────────────────
check(css.count("{") == css.count("}"), "Unbalanced CSS braces")
for line in css.splitlines():
    if "@media" in line and "{" not in line:
        ERRORS.append(f"Media query without an opening brace: {line.strip()[:80]}")
# A bare element selector that stretches <picture> breaks flex rows (nav/footer brand).
check(
    not re.search(r"(^|\n)picture\s*\{[^}]*width\s*:\s*100%", css),
    "Global <picture> width rule would squeeze flex-row brand text",
)
# Brand rows must pin the logo box (no <picture> wrappers since v3) and stop wrapping.
for selector in (".nav__brand img", ".footer__brand img", ".story__figure img"):
    check(selector in css, f"Missing logo sizing rule: {selector}")
check(not re.search(r"\.(nav__brand|footer__brand|story__figure)\s*img\s*\{[^}]*width\s*:\s*100%", css),
      "Brand logos must never stretch to 100% width")
check("<picture>" in HTML or "assets/img/sa-avatar" not in HTML or ".nav__brand img" in css,
      "Brand logo sizing must be explicit when <picture> wrappers are removed")
# Cache busting: stylesheet/script URLs must carry a version token.
check(re.search(r'assets/css/site\.css\?v=', HTML) is not None,
      "Stylesheet URL needs a cache-busting ?v= token")
check(re.search(r'assets/js/site\.js\?v=', HTML) is not None,
      "Script URL needs a cache-busting ?v= token")
check("white-space: nowrap" in css.split(".nav__brand-text b")[1].split("}")[0],
      "Nav wordmark could wrap and overflow the pill")
# The nav wordmark is a single non-shrinking flex item: `width: max-content`
# keeps it at natural width so flex compression can never split the name.
check(re.search(r"\.nav__brand\s*\{[^}]*width\s*:\s*max-content", css),
      ".nav__brand needs width:max-content so the wordmark cannot be squeezed")
check(re.search(r"\.nav__brand-text\s*\{[^}]*flex\s*:\s*none", css),
      ".nav__brand-text must not shrink inside the nav flex row")
# The footer brand stacks (icon above text) so the mark is centred in the page,
# not left-aligned at the start of a flex row.
footer_brand = re.search(r"\.footer__brand\s*\{([^}]*)\}", css)
check(footer_brand is not None and "display: grid" in footer_brand.group(1),
      ".footer__brand must stack icon over text so the mark is centred")
check(footer_brand is not None and "justify-items: center" in footer_brand.group(1),
      ".footer__brand must centre its items horizontally")

check((ROOT / "assets/fonts/OFL-PlusJakartaSans.txt").is_file(), "Plus Jakarta Sans licence missing")

if ERRORS:
    print("FAIL")
    for error in ERRORS:
        print(f" - {error}")
    raise SystemExit(1)
print(f"PASS — {len(page.refs)} references, {len(page.imgs)} images, "
      f"{len(page.ids)} unique IDs, {len(work)} 4K masters.")
