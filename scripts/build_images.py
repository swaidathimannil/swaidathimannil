"""Build responsive, high-resolution (<4K) image sets for the site.

Run from the repository root after installing scripts/requirements-images.txt:

    python3 scripts/build_images.py

Inputs (source PNGs are not committed; see assets/img/ART.md for the exact
generation prompts that recreate them):
  assets/img/hero/hero-art.png          16:9 cinematic master (gold ribbons)
  assets/img/hero/hero-art-portrait.png  9:16 portrait master
  assets/img/work/case-*-{640..4096}.webp  Alomato case-study masters (4K, CC0-style stock)
  photo.jpg                             original sky-blue "sa" logo (unmodified source)

Outputs: AVIF + WebP ladders written beside each group, plus the social
preview card. Every output is a static file served by GitHub Pages, so no
image CDN or server transform is required.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "assets" / "img"

# --- Brand palette (must match the CSS custom properties) -------------------
INK = (6, 8, 13)
GOLD = (212, 166, 98)
GOLD_LIGHT = (240, 203, 140)
IVORY = (247, 243, 235)
SKY = (72, 195, 239)


def rgb(hex_value: str) -> tuple[int, int, int]:
    value = hex_value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def grain(image: Image.Image, amount: float = 2.2) -> Image.Image:
    """Add a whisper of luminance grain so gradient art does not band."""
    array = np.asarray(image).astype(np.int16)
    rng = np.random.default_rng(7)
    noise = rng.normal(0.0, amount, array.shape[:2])[..., None]
    array = np.clip(array + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(array)


def upscale_clean(source: Image.Image, size: tuple[int, int]) -> Image.Image:
    """Lanczos upscale with a gentle sharpen and grain for smooth art masters."""
    scaled = source.convert("RGB").resize(size, Image.Resampling.LANCZOS)
    scaled = scaled.filter(ImageFilter.UnsharpMask(radius=2.6, percent=42, threshold=2))
    return grain(scaled)


def save_ladder(
    image: Image.Image,
    folder: Path,
    stem: str,
    widths: tuple[int, ...],
    *,
    avif_quality: int = 58,
    webp_quality: int = 78,
) -> list[Path]:
    """Write one AVIF and one WebP per width. Height follows the 16:9 ratio."""
    folder.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    ratio = image.height / image.width
    for width in widths:
        height = round(width * ratio)
        resized = image
        if width != image.width:
            resized = image.resize((width, height), Image.Resampling.LANCZOS)
        for suffix, quality in ((".avif", avif_quality), (".webp", webp_quality)):
            target = folder / f"{stem}-{width}{suffix}"
            # AVIF/WebP accept a quality hint through Pillow's encoder options.
            if suffix == ".avif":
                resized.save(target, "AVIF", quality=quality, speed=4)
            else:
                resized.save(target, "WEBP", quality=quality, method=6)
            written.append(target)
    return written


def hero() -> None:
    landscape = Image.open(IMG / "hero" / "hero-art.png")
    master = upscale_clean(landscape, (4096, round(4096 * landscape.height / landscape.width)))
    save_ladder(master, IMG / "hero", "hero-16x9", (1280, 1920, 2560, 4096), webp_quality=82)

    portrait = Image.open(IMG / "hero" / "hero-art-portrait.png")
    phone = upscale_clean(portrait, (1920, round(1920 * portrait.height / portrait.width)))
    save_ladder(phone, IMG / "hero", "hero-9x16", (720, 1080, 1920), webp_quality=82)

    # Case-study masters are already 4K (4096x6144). Derive AVIF siblings and
    # the 1200x630 social cards; the original WebP ladder stays untouched.
    for name in ("case-interior", "case-estate", "case-dental"):
        master = Image.open(IMG / "work" / f"{name}-4096.webp").convert("RGB")
        for width in (640, 1280, 2560, 4096):
            height = round(width * master.height / master.width)
            resized = master.resize((width, height), Image.Resampling.LANCZOS)
            resized.save(
                IMG / "work" / f"{name}-{width}.avif", "AVIF", quality=52, speed=4
            )
        card = master.resize((1200, 630), Image.Resampling.LANCZOS)
        card.save(IMG / "og" / f"{name}-og.jpg", "JPEG", quality=84, optimize=True)


def portrait_assets() -> None:
    """Crop the logo source into a circular avatar with the sky-blue backdrop."""
    source = Image.open(ROOT / "photo.jpg").convert("RGB")
    size = 256
    avatar = source.resize((size, size), Image.Resampling.LANCZOS)
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    mask = mask.resize((size, size), Image.Resampling.LANCZOS)
    avatar = avatar.convert("RGBA")
    avatar.putalpha(mask)
    avatar.save(IMG / "sa-avatar-256.webp", "WEBP", quality=88, method=6)
    avatar.save(IMG / "sa-avatar-256.png", "PNG", optimize=True)


def social_card() -> None:
    """Compose the 1200x630 Open Graph card with the hero art and wordmark."""
    canvas = Image.new("RGB", (1200, 630), INK)
    art = Image.open(IMG / "hero" / "hero-16x9-2560.webp").convert("RGB")
    art = art.resize((1200, 675), Image.Resampling.LANCZOS).crop((0, 0, 1200, 630))
    veil = Image.new("L", canvas.size, 0)
    veil_draw = ImageDraw.Draw(veil)
    for x in range(1200):
        # Stronger fade on the left so the wordmark stays legible.
        veil_draw.line((x, 0, x, 630), fill=round(228 - 168 * (x / 1200)))
    canvas.paste(Image.composite(Image.new("RGB", canvas.size, INK), art, veil), (0, 0))

    serif = ImageFont.truetype(
        str(ROOT / "assets" / "fonts" / "instrument-serif-400.ttf"), 92
    )
    sans = ImageFont.truetype(
        str(ROOT / "assets" / "fonts" / "plus-jakarta-sans-800.ttf"), 26
    )
    sans_small = ImageFont.truetype(
        str(ROOT / "assets" / "fonts" / "plus-jakarta-sans-500.ttf"), 21
    )

    draw = ImageDraw.Draw(canvas)
    draw.text((84, 64), "SWAID ATHIMANNIL", font=sans, fill=GOLD_LIGHT, spacing=6)
    draw.line((84, 118, 244, 118), fill=GOLD, width=2)
    draw.text((80, 168), "Building with faith,", font=serif, fill=IVORY)
    draw.text((80, 272), "systems & patience.", font=serif, fill=GOLD_LIGHT)
    draw.text(
        (84, 448),
        "Muslim entrepreneur · AI automation builder",
        font=sans_small,
        fill=(196, 187, 173),
    )
    draw.text(
        (84, 486),
        "Designing AI systems for real businesses — building in public.",
        font=sans_small,
        fill=(150, 142, 130),
    )
    draw.text((84, 566), "swaidathimannil.github.io", font=sans_small, fill=SKY)

    # Monogram chip in the top-right, drawn from the same vector logo family.
    chip = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    chip_draw = ImageDraw.Draw(chip)
    chip_draw.rounded_rectangle((0, 0, 127, 127), radius=34, fill=GOLD)
    glyph = ImageFont.truetype(
        str(ROOT / "assets" / "fonts" / "instrument-serif-400.ttf"), 74
    )
    chip_draw.text((40, 20), "s", font=glyph, fill=INK)
    canvas.paste(chip, (1000, 70), chip)
    canvas.save(IMG / "og" / "og-home.jpg", "JPEG", quality=86, optimize=True)


if __name__ == "__main__":
    hero()
    portrait_assets()
    social_card()
    for path in sorted(IMG.rglob("*")):
        if path.is_file():
            print(f"{path.relative_to(ROOT)}  {path.stat().st_size / 1024:.0f} KB")
