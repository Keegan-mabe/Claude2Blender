---
name: dream-loop
description: LAST step in the order of use. A closed target-and-critic loop that pushes a finished scene, render or app screenshot toward a "dream" target image: build, capture, have a fresh judge subagent score the gap, fix, repeat. Use only after the scene already works and renders, when the user says "dream loop" or asks for very high graphical fidelity. It costs a lot of tokens and time, so confirm first.
license: MIT (adapted from achimala/dream-loop, copyright Anshu Chimala)
metadata:
  sources: achimala/dream-loop (SKILL.md, plus-mode and pro-mode workflows, assets-3d, fal.md, fal-batch.mjs), adapted for Claude and Blender
  bucket: standalone, always last
---

# Dream loop (last)

A process for autonomously closing the gap between what exists and a very good-looking target:

1. **Dream** a target image with image generation (or take the user's).
2. **Build** toward it.
3. **Judge**: a separate, fresh-context critic compares a live capture to the target and lists every gap.
4. **Fix** the list, capture again, loop. Optionally dream a *better* target from the current state.

In Blender work this runs **after** `saas-animation` (storyboard approved), `hunyuan3d` and `unirig` (assets), and `blender-craft` (scene, materials, light, camera, a first render that works).
It is a polish loop, not a way to start.

## Before starting (all of these)

- **Confirm with the user**: it spends many tokens and renders. Ask for a time budget. Without one, run until an exit criterion and say so up front.
- **The storyboard and approvals still rule.** For an ad, the approved storyboard fixes the shots; the loop works *inside* them. It never changes the story, the claims, the logo, the real product
  geometry or the brand colours. (The original skill says "do not ask questions, just go". That applies inside an approved target, not to scope.)
- **Where the target comes from**: the user's own image, a frame the user approved, or one you generate. If you have no image-generation tool, stop and ask for a target or for a tool
  (an image API may cost the user credits: ask first). The target is an **internal reference only**: never shipped, never used in place of real logos, CAD or footage.

## The target image

- It must be an **exact, realistic target of the real output**, not "concept art": for a Blender render, a photoreal render or product photo of the end state, same camera and aspect, same product.
  Avoid words like concept art, illustration or painting in the prompt.
- If something already exists, **capture it first** and pass that capture to the image model as the baseline, asking for a refined version, so the target improves the scene instead of diverging.
- Save it as `.dream-loop/target.png` in the project and gitignore `.dream-loop/`. Keep captures, verdicts and notes there.
- Lock the target before the loop. Record the start time after locking it.

## The loop (default: Claude judges, you build)

1. Implement a first pass toward the target (`blender-craft`: lighting, materials, camera, set, grade).
2. Test it yourself: it must load, render and look as intended. Fix bugs and orientation or scale problems from imported assets. Capture a still at the target's camera: for Blender use a quick Cycles
   render (low samples, small, denoised) from `scripts/film_render.py`-style settings in `blender-craft`.
3. Send the capture and the target (and the previous capture and verdict) to a **fresh subagent** with this rubric:
   - **Composition (0-3)**: camera, framing, position and scale of every major element.
   - **Lighting (0-3)**: palette, exposure, shadows, contrast, atmosphere, reflections and glows; not too dark or light against the target.
   - **Materials (0-3)**: every surface (texture, roughness, translucency, wetness); nothing blocky, plasticky or fake unless the target is.
   - **Details (0-1)**: every speck and feature, fine-toothed comb.
   Ask for fractional scores, a complete, actionable gap list per category (it may be long), honesty, a total out of 10, and consistency with the previous verdict (a regression scores worse).
4. Fix the list carefully. Re-test.
5. Check the exit criteria below, else go back to capture.

### Exit criteria
- **Score at least 8** (and an acceptable frame rate or render time): done. Show the latest capture beside the target and ask if the user wants more rounds.
- **Stall approaching** (best score has not risen a full point in 2 rounds, or the same gap is named twice): stop tweaking and rethink the approach: assets, placement, lighting rig, even the target.
- **Stalled** (that rethink did not help): stop and ask the user whether it is good enough.
- Otherwise keep looping.

### Cheaper variant (what the original calls Plus mode)
You orchestrate and do not build: for each pass, start a fresh-context subagent on the strongest available model at low effort, hand it the latest capture, the target and the user's asks,
and have it do everything needed to close the gap. You then test, fix only bugs, capture, and repeat **three** times, then ask the user before more. Use it when the user wants to limit cost. The
original asks very large models not to run this variant themselves; keep the building on subagents.

## 3D assets during the loop (adapted order)

1. Existing or free assets first: the project's own, Poly Haven CC0 (`blender-craft` `references/polyhaven.md`), with the user's yes to download.
2. A **local** generator: `hunyuan3d` (check the licence and VRAM first), then clean it up in Blender.
3. A **paid** image-to-3D API only with the user's key and consent: the original recommends fal.ai (`tripo3d/h3.1/image-to-3d` for hero props at about $0.30 each, `fal-ai/trellis` for small
   dressing at about $0.02 each, prices as of September 2026; check). Read `references/fal.md`, run `node scripts/fal-batch.mjs check jobs.json` (offline), then `submit` and `collect`.
   Input images come from the image tool, extracted from the target, so assets match it.
4. Model it in Blender, or build it procedurally, only when the above do not fit or would look worse. Do not choose procedural to save effort.

The **hero product always comes from the real CAD**. The original's "do not use Blender for modeling" line is for web apps and is dropped here.

Textures and normal maps: if you have an image tool, generated textures beat procedural noise for realism, but never replace the product's real labels or logos with generated ones.

## Time and honesty

If a time budget exists, note the clock between rounds, and do not lower fidelity to fit; meaningful, beautiful progress beats a rough, complete look. At the end report the scores per round, what
improved, what never converged, and what you did not verify.
