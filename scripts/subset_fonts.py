"""Subset the self-hosted fonts to the glyphs this site actually uses.

    python3 scripts/subset_fonts.py

Keeps the variable weight axis on Plus Jakarta Sans, converts both fonts to
WOFF2, and leaves the full OFL licence files untouched. Requires `fonttools`
with `brotli` (see scripts/requirements-icons.txt for the icon toolchain).
"""
from __future__ import annotations

from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "assets" / "fonts"

# Print text, UI labels, punctuation, typographic marks and symbols in the page.
TEXT = (
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    "0123456789 .,:;!?'\"()[]{}&%+=-–—_/\\|@#*•·…→←↑↓↗✓✔✦✧☾★☆◦"
    "₹$€£©®™°"
    "éèêëáàâäíìîïóòôöúùûüñç"
    "Kerala Kochi Malayalam Islam Quran Muslim Muslims entrepreneur founders"
    "Alomato n8n WhatsApp CRM AI"
)
UNICODES = ",".join(f"U+{ord(char):04X}" for char in sorted(set(TEXT)) if char.strip())


def subset_font(source: str, target: str) -> None:
    options = subset.Options()
    options.layout_features = ["*"]
    options.name_IDs = ["*"]
    options.notdef_outline = True
    options.recalc_bounds = True
    options.drop_tables += ["DSIG"]
    font = subset.load_font(str(FONTS / source), options)
    subsetter = subset.Subsetter(options=options)
    subsetter.populate(unicodes=[int(item[2:], 16) for item in UNICODES.split(",")])
    subsetter.subset(font)
    font.flavor = "woff2"
    subset.save_font(font, str(FONTS / target), options)
    before = (FONTS / source).stat().st_size
    after = (FONTS / target).stat().st_size
    print(f"{target}: {before / 1024:.1f} KB -> {after / 1024:.1f} KB")


if __name__ == "__main__":
    subset_font("plus-jakarta-sans-variable.woff2", "plus-jakarta-sans-subset.woff2")
    subset_font("instrument-serif-400.woff2", "instrument-serif-subset.woff2")
