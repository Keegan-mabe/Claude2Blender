# Free CC0 assets: Poly Haven and ambientCG

Both libraries are CC0 (public domain): free for any use, commercial included, no credit needed. That is why they are the default source for real
materials, HDRIs and props. Between them: about 2,500 Poly Haven assets (HDRIs, textures, hand-made models) and about 2,900 ambientCG assets
(materials, HDRIs, decals; it has almost no models, so models come from Poly Haven).

## For Claude: `scripts/free_assets.py` (headless, both libraries, one cache)

```
blender -b -P scripts/free_assets.py -- search "brushed metal"                   # both libraries, metadata only
blender -b -P scripts/free_assets.py -- search studio --type hdri --source polyhaven
blender -b -P scripts/free_assets.py -- get ambientcg:Metal009 polyhaven:studio_small_09 --res 2k --dry-run   # list and size first
blender -b f.blend -P scripts/free_assets.py -- apply ambientcg:Metal009 --objects Body --tile 2 --save f.blend   # material onto objects
blender -b f.blend -P scripts/free_assets.py -- apply polyhaven:studio_small_09 --strength 0.6 --rotation 90     # HDRI into the world
blender -b f.blend -P scripts/free_assets.py -- apply polyhaven:wall_clock --height 0.3 --location 0 0.5 0       # model at real size, on the floor
```

- Ids are `source:asset_id`, as `search` prints them. `--type material|hdri|model`, `--source both|polyhaven|ambientcg`, `--res 1k|2k|4k|8k`.
- One shared cache for every project: `~/Documents/Blender/FreeAssets/<source>/<type>/<id>/` (override with `$FREE_ASSETS_DIR`), with
  `MANIFEST.json` recording each asset's page and licence. A cached asset is never downloaded twice.
- `apply` builds materials through `build_pbr_material.py` (colour spaces, OpenGL normals, displacement), wires HDRIs through a Mapping node, and
  imports models under one `ASSET_<id>` empty, scaled to `--height` with the lowest point on the floor. It prints the real size: check it.
- Tested on Blender 5.3: ambientCG Metal009 on a sphere, Poly Haven studio_small_09 HDRI, Poly Haven wall_clock at 0.3 m.
- **Ask the user before downloading**, with the `--dry-run` list and total MB. 1k-2k is enough for anything not filling the frame; 4k for heroes.
- Product finishes: a real ambientCG or Poly Haven metal, plastic or fabric is a better start than a flat preset; tune it with
  `pbr-values.md` and `product-shots.md`, and keep the product's own CAD and logo files as the source of shape.

## For the user: the add-ons in the Blender window

"Poly Haven Lite" and "ambientCG Lite" (free, official, from extensions.blender.org, need Blender 5.3+) are installed in Blender 5.3. They appear as
asset libraries in the **Asset Browser**: drag and drop HDRIs, materials and models into the scene. They are for browsing by hand; Claude uses the
script above, which works headless. The full Poly Haven Asset Browser add-on (more assets in the browser) is paid ($5 on Patreon or Superhive).
Reinstall on another machine: `blender --command extension install -s --enable poly_haven` and the same with `ambientCG`.

## Poly Haven only: `scripts/polyhaven_fetch.js` (older, Node)

```
node scripts/polyhaven_fetch.js --search lab --type models              # find ids (metadata only)
node scripts/polyhaven_fetch.js --out assets/polyhaven --models industrial_microscope,wall_clock \
       --hdris hospital_room_2 --textures painted_plaster_wall --res 2k --dry-run      # list files and total size first
node scripts/polyhaven_fetch.js --out assets/polyhaven --models ... (same, without --dry-run)
```

**Ask the user before downloading**, and tell them the file list and size (the `--dry-run` output). Keep `MANIFEST.json` (every file with its URL) next to the assets.

## Bring it into Blender

- Models: `bpy.ops.import_scene.gltf(filepath=".../<id>/<id>.gltf")`. Put them under one parent empty, set the real height (measure, then scale the parent), and drop
  the lowest point on the floor. Size them from their bounds, not from guesses: the scale in a glTF is not always metres.
- HDRI: Environment Texture into the world, a Mapping node for rotation, strength 0.3-1.5. Use a weak HDRI for *ambience and reflections* behind your own lights.
- Textures: `scripts/build_pbr_material.py`, or Diffuse into Base Color, Rough as Non-Color into Roughness, `nor_gl` through a Normal Map node. Box projection with Object
  coordinates avoids UV work on big walls.

## What it is good for, and not

Good: plants, clocks, lamps, clipboards, chairs, plaster, concrete, wood, metal, many HDRIs, studios. Weak: modern lab and medical equipment (there was no
modern microscope or scanner; an older industrial one worked only in soft focus). For missing props, model them, or generate secondary ones with `hunyuan3d`.

Lessons from a lab set: a "notepads" set was a metre wide and covered the desk; a coloured arm chair pulled the eye; both were removed. Read each asset's real
size and colour before placing it, and keep props out of the focal plane unless they earn their place.

## Licences elsewhere

Anything not CC0 (Fab, Sketchfab, Unreal Marketplace content) has its own terms, and some are limited to a specific engine. Read the licence for each asset, prefer
listings that ship FBX, glTF or Blend files, and record the licence in the manifest. Unreal-only formats cannot be opened in Blender directly.
