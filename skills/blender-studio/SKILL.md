---
name: blender-studio
description: Ben's product rendering studio for Blender. His approved taste (with the reasons), render settings, camera, depth of field, lighting, sets, materials, packaging, colourways, stills, social crops, animation, callouts, sound and post (including Render Finish: Looks and LightMix on a finished shot without re-rendering), in separate folders with tested scripts. Use this for ANY product render, product animation, launch film, exploded view, turntable, packaging or product still in Blender, for any note on a render or request for looks or a regrade of a shot ("finish A01", "too blurry", "too bright", "looks fake", "make it smoother"), and for any follow-up on the AXIOM project, even if the request is short or vague. Prefer it over general Blender advice, whose defaults (denoise on, AgX, shallow depth of field, long lens) were rejected here.
---

# Blender studio

This is one skill split by concern. Read this page, then open **only** the files your job needs.

## Always true

1. **Cycles on the GPU only**, 812 samples, noise threshold 0.003, **denoise off**, Filmic Medium High Contrast. Motion blur for animation. Do not change these on your own: say what you would change and why, and wait. → [render/settings.md](render/settings.md)
2. **55 mm** lens (matches the user's real camera). 80 mm for straight-on, orthographic-style views. → [camera/focal-length.md](camera/focal-length.md)
3. **The product is sharp.** Soft backgrounds are fine, a soft product or feature is not. → [camera/depth-of-field.md](camera/depth-of-field.md)
4. **The product receives real light**, whole in frame, centred, with margin. → [lighting/principles.md](lighting/principles.md)
5. **The user's model is theirs.** Work on copies, never save over a source, adjust instead of rebuilding. → [modeling/respect-the-model.md](modeling/respect-the-model.md)
6. **Samples before finals.** Show previews, and a storyboard before any animation. Stop and wait there. → [workflow/previews-and-finals.md](workflow/previews-and-finals.md)
7. **No invented things:** no random cables or props, no claims in on-screen text, no colourways that are not the brand's.
8. **Time one frame and say the total** before starting anything long.
9. **Look before you say it is done**, at full size. Say what you did not check. → [workflow/verify.md](workflow/verify.md)

## Find your folder

| The job | Open |
|---|---|
| A new or vague request | [workflow/brief.md](workflow/brief.md), then [taste/approved.md](taste/approved.md) and [taste/rejected.md](taste/rejected.md) |
| The user gave a note on a render | [taste/taking-notes.md](taste/taking-notes.md), [troubleshooting/symptoms.md](troubleshooting/symptoms.md) |
| Starting or opening a scene | [scene/setup.md](scene/setup.md) |
| Choosing a set or composition | [scene/sets/README.md](scene/sets/README.md) |
| Finding references, textures, HDRIs, props | [scene/references-and-assets.md](scene/references-and-assets.md) |
| Camera | [camera/focal-length.md](camera/focal-length.md), [camera/depth-of-field.md](camera/depth-of-field.md), [camera/framing.md](camera/framing.md) |
| Lighting | [lighting/principles.md](lighting/principles.md), [lighting/rigs.md](lighting/rigs.md) |
| Plastics, grain, "looks CG" | [materials/plastics.md](materials/plastics.md), [materials/imperfections.md](materials/imperfections.md) |
| LEDs, clear parts, logos, labels | [materials/leds-glass-labels.md](materials/leds-glass-labels.md) |
| Soft goods, cords, glass caustics, water | [materials/special-cases.md](materials/special-cases.md) |
| Colour variants | [materials/colorways.md](materials/colorways.md) |
| Boxes and packaging | [modeling/packaging.md](modeling/packaging.md), [materials/packaging-board.md](materials/packaging-board.md) |
| A set of stills | [stills/shot-list.md](stills/shot-list.md) |
| Instagram or other aspect ratios | [stills/social-formats.md](stills/social-formats.md) |
| **Any animation** | [animation/README.md](animation/README.md) first, it routes further |
| Render settings, speed, long batches | [render/settings.md](render/settings.md), [render/speed.md](render/speed.md), [render/long-renders.md](render/long-renders.md) |
| **Looks, LightMix, regrade a finished shot without re-rendering** ("finish A01", "a few looks", "more rim") | [post/finish.md](post/finish.md) |
| Grade, edit, sound, vertical cut | [post/grade.md](post/grade.md), [post/assembly.md](post/assembly.md), [post/sound.md](post/sound.md), [post/vertical-cut.md](post/vertical-cut.md) |
| The AXIOM project | [projects/axiom/README.md](projects/axiom/README.md) |
| Something broke | [troubleshooting/symptoms.md](troubleshooting/symptoms.md) |

## Scripts

The approved recipes are code, so use them instead of retyping numbers. Inside a Blender script:

```python
import sys; sys.path.insert(0, r"<this skill>/scripts")
from studio import render, camera, lights, sets, product, materials, grade, anim

render.settings("final")                      # or "preview", "speed", "social"
root = bpy.data.objects["MY_PRODUCT"]          # one root object; origin on the floor, front toward +Y
shot = sets.windowsill(root)
```

| Module | Holds |
|---|---|
| `studio/render.py` | presets, GPU-only, crash-safe still render |
| `studio/camera.py` | 55 mm camera, framing to fill, aspect recrop, blur measured in pixels |
| `studio/lights.py` | approved dark studio, lamps, light linking |
| `studio/sets.py` | the five approved compositions |
| `studio/materials.py` | brand hex to linear, white set paper, chipboard, LED ring, less gloss |
| `studio/product.py` | copies and colour variants without touching the original |
| `studio/grade.py` | clean studio compositor grade |
| `studio/anim.py` | smooth baked camera, whip removal, levelling, motion check |
| `studio/finish.py` | Render Finish: capture once, Look recipes, export |

| Tool (`scripts/tools/`) | Run with | Does |
|---|---|---|
| `finish_shot.py` | Blender | one shot: copy, capture, Looks, export (or open for hand play) |
| `render_frames.py` | Blender | resumable animation frames |
| `colorway_batch.py` | Blender | every camera in every colour |
| `track_points.py`, `callouts.py` | Blender | the approved callout style over frames |
| `callout_stills.py` | Python + Pillow | the same callout style on finished stills, any aspect |
| `contact_sheet.py` | Python + Pillow | approval sheet |
| `free_assets.py` | Python | CC0 textures, HDRIs, models |
| `live_bridge.py` | visible Blender | run scripts in the window the user is watching |

The scripts were tested on Blender 5.3 with a stand-in product. On a new real product, render previews and look before trusting framing or lamp power.

## When this skill and another disagree

This one wins for product work: it records what this user approved. For modelling, UV, baking, rigging, simulation, game assets or art styles use `blender-craft`; for web 3D use `blender-to-web`; for building a complex object with agent teams use `blender-by-parts`.

## Keep it growing

When the user approves or rejects something, add one line with the reason to `taste/`. If it changes how to make something, change the recipe file or script too. One fact lives in one place: verdicts in `taste/`, methods in their folder, project facts in `projects/`.
