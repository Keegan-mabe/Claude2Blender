# Product shots

Merged from kevinbadi's product skills (studio setup, HDRI showcase, material swap, texture apply, scene builder, product polish,
image-to-3D, Three.js export) and the studio looks Claude2Blender already ships. kevinbadi's originals drive Blender through a
blender-mcp socket on port 9876 and hard-code Mac paths; everything here runs headless or live, with the same ideas.

## Pick a studio look

| Look | When | How |
|---|---|---|
| Dark studio | hero ads, black ABS, glass, lit edges | near-black world, one big soft key, a rim, a floor that fades to black; `c2b.studio_style("dark")` in the add-on, or `scripts/turntable.py --rig studio --backdrop` |
| High-key white | catalogue, packaging, white plastic | big white sweep, soft even light, `c2b.studio_style("highkey")` |
| Colour gradient | brand moments | glowing wall behind, product lit neutral, `c2b.studio_style("gradient")` |
| HDRI studio | reflective products, quick tests | an HDRI such as `studio_small_09` (clean white), `studio_small_08` (warm), `photo_studio_loft_hall`; strength 0.5-1.5, rotate so the brightest area is the key |
| Showroom | pedestal shots | HDRI + textured ground + cylinder pedestal |

Rule of thumb that held up in practice: **a film or ad wants one dominant, motivated key light** on a near-black world; the 3-point rig in
`lighting-lookdev.md` is for asset review, catalogue stills and look-dev. Both are right for their job; do not mix the two goals.

## Variants and comparisons (cheap, very persuasive)

- **HDRI showcase**: render the same still under 4-6 HDRIs at 1920 and 64 samples, tile them into one contact sheet, and choose with the user.
  A good material survives all of them (`pbr-materials.md` sanity checks).
- **Finish swap**: loop the same product through materials (matte black, glossy white, brushed metal) and render each. Use real PBR sets (Poly Haven, see
  `polyhaven.md`) or the add-on's presets, and name the variants in the file.
- **Texture apply**: set up a PBR material from a texture folder with `scripts/build_pbr_material.py` (Principled BSDF, correct colour spaces).

## Material and light cautions (where the originals mislead)

- kevinbadi's product-polish sets roughness 0.02, clear-coat 1.0 and a little transmission. That is a lacquer or glass look. It is **wrong for ABS, soft-touch,
  rubber or TPE**: take roughness, coat and sheen from `pbr-values.md`, or from the add-on's presets (white dry-blast ABS, soft-touch black, vulcanised black, TPE).
- Its habit of stripping normal and roughness maps is right for AI-generated meshes (they make dotty reflections) and wrong for real PBR scans.
- It renders in EEVEE for smooth viewport work. Final stills and film frames use Cycles with denoising (`rendering.md`).
- Per-face colour on one real part (logo zones, bands) is done with material slots and vertex groups, not whole-object materials: see `product-film-production.md`.

## Output

- **Transparent background** for compositing: `film_transparent`, PNG RGBA. For video with alpha: ProRes 4444 `.mov` (or WebM VP9 alpha for the web).
- **Web viewer**: export a compressed GLB and a Three.js page with orbit controls (`export-pipelines.md`, web section). Check scale, pivot and that
  materials survived; glTF carries PBR but not every Blender node.
- Photo-to-3D for background props: a local model (`hunyuan3d` skill) or a paid API such as Meshy (needs the user's key and credits, so only on request).
  AI meshes are for set dressing, never for the hero product, which comes from real CAD.

## Checks before sending a render to anyone

Exposure (highlights not clipped, blacks not lifted), no floating parts (`asset-qa.md`), logos and labels are the real files, edges catch light, a
second look at the dark areas on a phone-sized view, and a note of anything not verified.
