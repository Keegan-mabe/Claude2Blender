---
name: claude4blender
description: Router for the Claude4Blender toolbox and the order its skills are used in. Use whenever Blender and Claude work together and you must decide which skill applies: making an ad or launch film, generating a 3D model from a picture, rigging, any bpy or render task, or pushing a finished render toward a very high-fidelity target. Read this first, then open only the skill you need.
license: MIT
---

# Claude4Blender: which skill, in what order

| Order | Skill | Use it for | Bucket |
|---|---|---|---|
| 1 | `saas-animation` | any ad, launch film or animation someone will watch: numbered storyboard, **approval gate**, build, render, sound | film |
| 2 | `hunyuan3d` | a prop or set piece from one or a few images (local, licence-checked). Never the hero product | generators |
| 3 | `unirig` | a skeleton and skin weights for an organic or articulated mesh. Never for rigid parts | standalone |
| 4 | `blender-studio` | **any product render, still, product film or note on one**: the user's approved taste, settings and recipes. Includes Render Finish (Looks and LightMix on a finished shot without re-rendering: `post/finish.md`) | product (wins over craft for product work) |
| 4 | `blender-craft` | all Blender work: modeling, UV, materials, light, camera, sets, animation, render, compositing, export, QA, long film renders | craft (the merged bucket) |
| 5 | `dream-loop` | **last and optional**: target-and-critic polish loop on a render that already works | standalone |

Two add-ons live in this repo. **Render Finish** (`render_finish/`) is the post step for finished shots; `blender-studio` drives it (`scripts/tools/finish_shot.py`). The Claude2Blender add-on is separate: it does material, environment and composition matching inside the Blender viewport, and its prompt carries the same Blender 5.x rules.

## Routing

- "Make a launch video / promo / product ad": `saas-animation` (storyboard first), with `blender-craft` for the 3D, and `hunyuan3d` only for secondary props.
- "Turn this picture into a 3D model": `hunyuan3d`, then `blender-craft` (scale, clean, UV, materials, `asset-qa`).
- "Rig this character / creature": `unirig`, then `blender-craft` (`rig_check.py`, `stress_poses.py`, animation).
- Any product still, product film, AXIOM shot, or a note on one: `blender-studio` (taste first).
- "Finish this shot / a few looks / more rim / moodier" on a rendered shot: `blender-studio` `post/finish.md` (Render Finish, no re-render).
- Everything else Blender: `blender-craft`, starting with `references/core.md` and `director-workflow.md`.
- "Make it look as good as this picture / push the fidelity": finish the scene with `blender-craft` first, then `dream-loop`.

## Rules that apply everywhere

1. **Approval first** for anything the user will watch: storyboard, then build.
2. **Real files for real things**: CAD for the product, logo files for logos. Generated assets only for props and set dressing.
3. **Ask before** downloading, installing, paying, or sending anything outside the computer. Say the files, size or cost.
4. **Licences**: Poly Haven and ambientCG are CC0 (`blender-craft` `free_assets.py` fetches and applies both); Hunyuan3D has a territory limit (not EU, UK, South Korea) and a 1M-user clause; Fab, Sketchfab and others vary per asset. Record them.
5. **Never touch the source `.blend`**; save numbered copies. Report what was verified and what was not.
6. **Where they disagree**: `skills/MERGE_LOG.md` records each conflict and how it was settled. The short version: the storyboard gate wins, AI generators are allowed for auxiliary
   assets and internal reference only, one dominant key light for films and three-point for asset review.
