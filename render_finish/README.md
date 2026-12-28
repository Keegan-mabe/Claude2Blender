# Render Finish

Many finished looks from one Cycles render, without touching nodes. Blender 5.0+.

Render the scene once. Then relight, grade and finish it as many ways as you like.
Every Look is built by the compositor alone, so switching Looks and exporting them
never path-traces the scene again. A full stack at 480×270 composites in about 0.15 s.

## Install

Edit > Preferences > Get Extensions > ⌄ (top right) > **Install from Disk…** and pick
`dist/render_finish-0.1.1.zip`. The panels are in the **Finish** tab of the sidebar (press N)
in the 3D View, the Image Editor and the Compositor.

## Workflow

1. **Capture Render.** One Cycles render with every pass the add-on needs: light groups,
   AO, glossy, depth, normal, denoise guides and Cryptomatte. It is saved as a 32-bit
   multilayer EXR in `//finish/` next to the .blend (unsaved files go to the add-on's user
   folder). With *Light Groups* on, every light and the world get their own group first.
   *Size* renders the capture smaller for quick exploration. The folder icon loads any
   multilayer EXR you already have.
2. **Open Finish Viewer.** A window with the live result (the *Viewer Node* image) and the
   compositor. The Viewer updates as you drag sliders.
3. **Looks.** + saves a new Look from the current one. Each Look holds every setting below,
   including its curves. The export icon on a row ticks it for export.
4. **Snapshot / Compare.** Freezes the current finish and shows a vertical wipe against
   your changes. Drag *Wipe*.
5. **Presets & Export.** *Save Preset* writes the Look to your user folder for any project.
   Light groups are matched by name when you apply it. Five starters are built in:
   Clean Commercial, Warm Cinematic, Dark Moody, Bold Contrast, Neutral. *Export* writes each
   ticked Look to `<folder>/<Look name>/` as PNG 16-bit, JPEG, TIFF or linear EXR.

## What each section does

| Section | Controls |
|---|---|
| LightMix | Strength, tint, solo and mute per light group. Light outside any group is kept. |
| Enhance | Stack of layers: Reflections, Ambient Occlusion, Exposure or Saturation. Each applies to the whole image or to named objects/materials (Cryptomatte), with invert and feather. The eyedropper takes the selected objects or the active object's materials. |
| Denoise | Off / Fast / Accurate, guided by albedo and normal. Off by default. |
| Colour Grade | Exposure, warmth, tint, contrast, highlights, shadows, saturation, hue, lift/gamma/gain. |
| Curves | RGB curves, stored per Look. |
| Creative LUT | Five built-in LUTs or any 3D `.cube`, with strength. Light above 1.0 passes the LUT untouched, so AgX/Filmic keep their highlights. |
| Bloom, Glare & Prism | Bloom; glare streaks; prism (chromatic split of the highlights, with centre protection and optional image-based rays). |
| Lens Finishing | Distortion and dispersion, lens dirt (built-in texture or your own), vignette, film grain. |
| Depth of Field | Experimental. Post blur from the depth pass, with focus distance (or *From Camera*), six aperture shapes or your own aperture image. |

## Limits

- Stills. Each capture is one frame.
- Geometry, materials, camera and anything not captured need a new capture. Large
  lighting changes can show noise the capture did not resolve.
- LightMix needs Cycles light groups. Enhance masks need Cryptomatte in the capture.
- Depth of field is a post effect: edges, glass and overlapping objects can halo, and it
  cannot reveal what is hidden behind objects. Prism rays are image-based too.
- Render Finish takes over the scene's compositor tree (named *Render Finish*). Your
  own compositor setup is left in the file but is no longer the active tree.

## Test

```
blender -b --factory-startup --python tests/test_render_finish.py -- <out_dir>
```

Builds a scene, captures it, and checks LightMix, masks, grading, curves, Looks, LUTs
(an identity LUT round-trips exactly), every effect, presets, compare, export and capture
size. 49 checks.
