# Artwork provenance

All raster artwork here is original and licence-clean.

## Hero (AI-generated, this repository)

`hero/hero-16x9-*.{avif,webp}` and `hero/hero-9x16-*.{avif,webp}` are responsive
ladders derived from two generated masters. To regenerate the masters, use these
prompts, save the results as `hero/hero-art.png` and `hero/hero-art-portrait.png`,
then run `python3 scripts/build_images.py`:

**16:9 master**
> Ultra-wide cinematic abstract background artwork, 16:9 landscape, high-end
> editorial luxury technology aesthetic. A near-black obsidian void (#06080d)
> with vast calm negative space across the left two thirds for headline text.
> From the lower-right corner sweep elegant translucent ribbons of liquid gold
> and warm amber silk, layered like fine calligraphy strokes, ultra-detailed 3D
> render with soft volumetric rim light, delicate hairline filament lines,
> sparse floating gold dust particles, and a very faint cool cyan-blue atmospheric
> glow tucked behind the gold. Deep cinematic vignette, rich shadows, subtle film
> grain, sophisticated, expensive, minimal. No text, no letters, no logos, no people.

**9:16 master**
> Vertical portrait cinematic abstract background artwork, 9:16 smartphone
> composition, top half near-black obsidian negative space, lower third with
> translucent liquid-gold silk ribbons, volumetric rim light, gold dust, faint
> cyan atmospheric glow. Same finish: cinematic vignette, fine grain, minimal.
> No text, no letters, no logos, no people.

The masters are intentionally not committed (≈1.9 MB each); only the optimised
AVIF/WebP ladders are served.

## Case studies

`work/case-*.{avif,webp}` and the friendly `sa-avatar-*` crops are sourced from the
companion [Alomato repository](https://github.com/swaidathimannil/alomato) so both
sites share one visual canon. `og/og-home.jpg` is composited here by
`scripts/build_images.py` from the hero art and the self-hosted fonts.

## Logo

`sa-avatar-*` is a circular crop of the original `photo.jpg` sky-blue "sa" logo,
kept unmodified at the repository root. `favicon.svg` and the PNG icon family are
tracings of that same mark re-inked on a gold tile by `scripts/generate_icons.py`.
