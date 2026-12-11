"""Generate the gold "sa" favicon family from the traced logo geometry.

    python3 scripts/generate_icons.py

The award-winning detail here is the geometry: the pale-blue logo in photo.jpg
was traced once (see git history for the cv2 pass), and the resulting SVG path
now lives in favicon.svg. This script re-renders that exact geometry onto a
hand-painted gold tile so the favicon matches the site identity.

Outputs: favicon.svg, favicon-16/32/48.png, favicon.ico, apple-touch-icon.png,
android-chrome-{192,512}.png, android-chrome-maskable-512x512.png.
Requires Pillow (scripts/requirements-images.txt).
"""
from __future__ import annotations

from pathlib import Path
import re

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SVG = (ROOT / "favicon.svg").read_text()
PATH_DATA = re.search(r'<path fill="[^"]+" d="([^"]+)"', SVG).group(1)
SUBPATHS = re.findall(r"(M[^M]+)", PATH_DATA)


def render(size: int, mark_size: int, rounded: bool) -> Image.Image:
    scale = size * 4
    gradient = Image.new("RGB", (1, scale))
    pen = ImageDraw.Draw(gradient)
    for y in range(scale):
        t = y / max(1, scale - 1)
        pen.point((0, y), tuple(round(a + (b - a) * t)
                                for a, b in zip((234, 196, 136), (185, 138, 68))))
    image = gradient.resize((scale, scale))
    draw = ImageDraw.Draw(image)
    for sub in SUBPATHS:
        polygon = []
        for x, y in re.findall(r"(-?\d+\.?\d*),(-?\d+\.?\d*)", sub):
            nx = (float(x) - 50) * mark_size / 80 + 50
            ny = (float(y) - 50) * mark_size / 80 + 50
            polygon.append((nx * scale / 100, ny * scale / 100))
        draw.polygon(polygon, fill=(11, 13, 18))
    if rounded:
        mask = Image.new("L", (scale, scale), 0)
        ImageDraw.Draw(mask).rounded_rectangle(
            (0, 0, scale - 1, scale - 1), radius=scale * 0.2, fill=255)
        image = image.convert("RGBA")
        image.putalpha(mask)
    return image.resize((size, size), Image.Resampling.LANCZOS)


for size in (16, 32, 48):
    render(size, 78, True).save(ROOT / f"favicon-{size}x{size}.png", optimize=True)
render(48, 78, True).save(
    ROOT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)],
    append_images=[render(32, 78, True), render(16, 78, True)])
for name, size in (("apple-touch-icon.png", 180),
                   ("android-chrome-192x192.png", 192),
                   ("android-chrome-512x512.png", 512)):
    render(size, 74, False).save(ROOT / name, optimize=True)
render(512, 52, False).save(ROOT / "android-chrome-maskable-512x512.png", optimize=True)
print("Rebuilt the gold favicon family from favicon.svg geometry.")
