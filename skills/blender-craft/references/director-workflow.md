# Director workflow: plan, brief, build, validate

Merged from arjun988's `blender-director` + `reference-image-match` + visual-match checklist, tied to the tested scripts in
`scripts/` and the approval rules of `saas-animation`. Use it at the start of any non-trivial Blender job.

## The seven steps

1. **Analyse** the request: asset or scene, hero or background, still or animation, where it will be seen, style, what must stay true to
   the real object (CAD, logo, dimensions).
2. **Plan**: choose references from the table below, set budgets (triangles, texture size, render time) and the output formats.
3. **Brief**: write the plan in a few lines *before touching Blender*. For ads and films this is the numbered storyboard in
   `saas-animation`, and **the user's approval of it comes before any build or animation render**. Check stills are fine.
4. **Execute** in small steps through `scripts/run_in_blender.py` (headless) or a live blender-mcp session (`core.md`). Prefer the data API
   over operators. Save numbered versions (`name_v02.blend`) and never edit the user's source file.
5. **Validate** with numbers and pictures: `asset-qa.md` (qa_check.py + review_shots.py), then look at renders.
6. **Compare** to a reference when one exists (below), at most three passes, then ask the user.
7. **Deliver**: export (`export-pipelines.md`) or the final render, plus a short report of what was checked and what was not.

## Which reference for which phase

| Phase | Load |
|---|---|
| Units, collections, naming, linking | scene-setup, studio-rules |
| Blockout and detail | hardsurface-modeling, sculpting, geometry-nodes, specialist-disciplines |
| UV, retopo, bake | retopology-uv, texture-baking |
| Materials and surface wear | pbr-materials, texturing |
| Light, atmosphere, camera | lighting-lookdev, time-of-day, camera-and-moves, product-shots |
| Sets, props, interiors | sets-and-interiors, polyhaven |
| Motion | animation, character-rigging, simulation, video-editing |
| Render and finish | rendering, compositing, product-film-production |
| Checks and delivery | asset-qa, game-optimization, export-pipelines |
| A style is named ("anime", "noir", "Frutiger Aero") | style-and-world-packs |

## Reference-image match (when the user attaches a photo, concept or render)

Goal: a result that reads as the reference in silhouette, proportions, materials, lighting, camera and mood. Pixel-exact is not
realistic, so converge by looking.

1. **Write a Reference Analysis first**: subject and forward axis, silhouette and proportions, camera (angle, lens feel, how much of the frame
   the subject fills), light (key direction, fill, rim, ambient colour), materials (metal, paint, glass; matt, satin, gloss; wear), a palette of
   5-8 hex values, unique features (decals, ports, volumetrics), mood.
2. **Match the camera first.** A wrong frame makes every later pass look wrong. Put a `CAM_` and its target empty in place.
3. **Depth before micro-detail**: silhouette tiers, panel breaks and recesses before tiny greebles.
4. **Upgrade in place** when a `.blend` already exists. Do not rebuild from scratch unless asked.
5. **Keep emissive lights separate from hull materials.** Never animate a material that many parts share.
6. **Render, put it beside the reference, rate each category Match / Close / Miss, list one concrete fix per Miss, repeat.**
   Stop at three passes or when 8 of 10 categories are Match or Close, then say honestly what is still off.

Visual-match categories: camera and composition, silhouette and proportions, depth and surface breakup, materials and colour, lighting,
render and grade, and the asset's hero features. Claude2Blender's panel does a measured version of this for lighting and materials; for a
full automated target-and-critic loop see the `dream-loop` skill, which comes last.

## Rules that save time

- Greybox and check scale (a 1.8 m figure, or the real object's dimensions) before detail.
- Change one major variable per iteration (material, or light, or camera), then look.
- Keep the rig, naming and collections tidy from the start: it makes batch scripts and re-renders trivial.
- Say what you checked and what you did not. A still is not playback, and a preview is not the final.
