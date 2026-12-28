---
name: blender-craft
description: The Blender workbench for Claude. One bucket that routes to modeling, UV and bake, materials, lighting and atmosphere, camera moves, product shots, sets, animation and rigging, simulation, compositing, rendering, export, QA and long film renders, with tested headless scripts for Blender 5.x. Use for any Blender, bpy, .blend, render, product shot, turntable, lookdev, scene or asset task, and for a named art style (anime, noir, low-poly and more). Load the reference the task needs, not all of them.
license: MIT
compatibility: Blender 5.2 LTS or newer (verified on 5.3); most references also apply to 4.2+. Scripts run headless or in a live blender-mcp session.
metadata:
  sources: EL4CTEO/blender-skills (base, MIT), arjun988/blender-skills (MIT), kevinbadi/blender-skills, plus lessons from a real 4K product film
  bucket: blender-craft
---

# Blender craft

This is the merged bucket for Blender work. Only this file is always loaded; open `references/<name>.md` when the task needs it, and run scripts instead of reading them
(each documents its flags at the top and prints one JSON result).

## Rules of engagement

1. **Start with `references/core.md`** for how to run code (headless `scripts/run_in_blender.py` or live `execute_blender_code`), the 5.x API changes and the verify step.
   First call in a session: `scripts/env_report.py`.
2. **Plan before you build** (`references/director-workflow.md`). For an ad, launch film or any animation the user will see, the numbered storyboard in `saas-animation` comes
   first and the user's approval comes before any build or animation render. Check stills are fine.
3. **Never touch the user's source files.** Work on a copy (`name_v02.blend`) and keep a script that rebuilds it. Live sessions are the user's work: no factory reset, no deleting data you did not create.
4. **Real files for real things**: the product comes from its CAD, logos from the logo files. Generated or downloaded assets are for props and set dressing, with a licence checked.
5. **Verify with numbers and pictures** (`references/asset-qa.md`), say what you checked and what you did not, and never claim playback you did not watch.
6. Downloads, paid services (Meshy, fal.ai, ElevenLabs) and installs need the user's yes first, with the file list or cost in the question.

## Which reference

| You are doing | Open |
|---|---|
| Starting any job, brief, reference-photo match | `director-workflow`, `core`, `studio-rules` |
| Units, collections, naming, linking, audit | `scene-setup`, `studio-rules` (script: `scene_audit.py`) |
| Hard-surface, props, bevels, booleans | `hardsurface-modeling` (`apply_stack.py`), `specialist-disciplines` |
| Organic shapes | `sculpting`, `retopology-uv` (`sculpt_ops.py`, `auto_retopo.py`) |
| Procedural, scatter, geometry nodes | `geometry-nodes`, `recipes` (`gn_builder.py`, `scatter.py`) |
| UVs, texel density | `retopology-uv` (`uv_pack.py`, `texel_density.py`) |
| Materials, PBR values, texture sets | `pbr-materials`, `pbr-values` (`build_pbr_material.py`) |
| Wear, grime, decals, trims | `texturing`, `trims-tiling-painting` (`smart_material.py`, `decal.py`) |
| Baking maps | `texture-baking`, `forms-and-bake-sources` (`bake_maps.py`) |
| Lights, HDRI, look-dev | `lighting-lookdev`, `light-values`, `product-shots` (`turntable.py`) |
| Fog, haze, time of day, night, mood | `time-of-day`, `fog-volumetrics`, `night-and-moods` (`scene_mood.py`) |
| Camera, lenses, moves, turntables | `camera-and-moves` |
| Product stills, finishes, HDRI comparisons, web viewer | `product-shots` |
| Real assets (CC0 materials, HDRIs, models from Poly Haven and ambientCG) | `polyhaven` (`free_assets.py`: search, get, apply) |
| Sets, interiors, lab and desk scenes, isometric | `sets-and-interiors`, `environment-kits` |
| Animation, loops, bake, retarget | `animation` (`bake_action.py`, `loop_check.py`, `retarget.py`) |
| Rigging, skinning (a rig from `unirig` goes here next) | `character-rigging`, `facial-shapekeys` (`rig_check.py`, `stress_poses.py`) |
| Clothes, hair | `clothing`, `hair-grooming` |
| Physics, cloth, fluids | `simulation` (`sim_setup.py`) |
| Weather, rain, wet surfaces | `weather-fx`, `weather-values` |
| Render settings, batch, GPU | `rendering` (`render_batch.py`) |
| Compositor, grade, bloom, passes | `compositing` |
| Video edit, captions, MP4 | `video-editing` (`vse_edit.py`, `film_assemble.py`) |
| A long render, a film | `product-film-production` (`film_render.py`, `film_assemble.py`) |
| Export (glTF, FBX, USD, game engines, web), budgets, LODs | `export-pipelines`, `game-optimization`, `unity`, `unreal`, `godot-web`, `roblox` |
| Batch and headless automation | `pipeline-automation` (`batch_process.py`) |
| Writing a Blender add-on | `addon-development` (`assets/addon_template`) |
| Checking a mesh before delivery (always) | `asset-qa` (`qa_check.py`, `review_shots.py`) |
| A named style, mood, world or genre | `style-and-world-packs` |
| End-to-end playbooks | `workflow-recipes` |
| An old tutorial fails with AttributeError | `api-changes-5x`, `bpy-patterns` |

## Where this fits in the whole toolbox

`claude4blender` lists the order of use: `saas-animation` (ads, storyboard gate) and the generators (`hunyuan3d`, `unirig`) feed this bucket, and `dream-loop`
is the last, optional polish loop on top of a render this bucket produced. The Claude2Blender add-on covers the in-viewport material, environment and composition matching;
its helper names (`C2B Key`, `C2B Match L07`) are looked up by name, so do not rename them.

## Merge notes

Where the three source skill sets overlapped, the tested EL4CTEO version was kept and the others were folded in as additions (naming, director workflow, camera moves, product shots,
Poly Haven, compositing, specialist disciplines, style packs). `skills/MERGE_LOG.md` lists every decision and every contradiction and how it was resolved.
