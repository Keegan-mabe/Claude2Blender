---
name: unirig
description: Automatic rigging of a 3D mesh with UniRig (VAST-AI, SIGGRAPH 2025): predicts a skeleton and skinning weights for humans, animals, creatures and other articulated models, then merges them onto the original mesh. Use when a character or creature model needs a rig and you do not want to place bones by hand. Not for rigid products with hinges, knobs and buttons, which are hand-keyed parts.
license: MIT (this skill). UniRig is MIT licensed.
metadata:
  sources: VAST-AI-Research/UniRig README and launch scripts, checked July 2026
  bucket: standalone (no bucket); sits between a mesh (hunyuan3d, sculpt, import) and animation in blender-craft
---

# UniRig

"One model to rig them all": a two-stage model. **Skeleton prediction** (an autoregressive transformer that outputs a valid bone tree) and **skinning prediction** (per-vertex weights).
Inputs `.obj`, `.fbx`, `.glb`, `.vrm`. Outputs FBX with the skeleton or skin, and a merged rigged file.

## When to use it

| Yes | No |
|---|---|
| characters, animals, creatures, dragons, VRoid-style figures, scanned or generated organic meshes (for example from `hunyuan3d`) | rigid products: a knob, lid, button or hinge is a part with a pivot, driven by keyframes or constraints (`blender-craft` `references/animation.md`); a rig adds nothing |
| you need a quick, plausible rig to pose or animate | a hero character that needs production control rigs and facial shapes (use Rigify and `references/character-rigging.md`, `references/facial-shapekeys.md`) |

Read the status line of the README before promising anything: the released checkpoint is a skeleton + skinning model trained on Articulation-XL2.0; **bone attribute prediction (for physics) is
listed as coming soon**; and the authors now point to a successor, **SkinTokens** (`github.com/VAST-AI-Research/SkinTokens`), which unifies both stages and claims better skinning. Check it
before investing in UniRig on a new project.

## Installing (ask first)

Python 3.11, PyTorch 2.3.1 or newer, `pip install -r requirements.txt`, plus `spconv` for your CUDA version, `torch_scatter` and `torch_cluster` from the PyG wheel index, and
`numpy==1.26.4`. The checkpoint downloads from Hugging Face on first run. That is a multi-GB download and a fussy GPU stack: tell the user the size, install into its own conda environment,
and keep notes. The launch scripts are `.sh` files, so on Windows use Git Bash or WSL. On an RTX 50-series GPU make sure the PyTorch build supports it (CUDA 12.8 or newer); the README
does not say, so test with the example before any real job. Optional: a modified VRM add-on zip ships in the repo for `.vrm` import and export.

## Run it

```
bash launch/inference/generate_skeleton.sh --input examples/giraffe.glb --output results/giraffe_skeleton.fbx [--seed 42]
bash launch/inference/generate_skin.sh     --input results/giraffe_skeleton.fbx --output results/giraffe_skin.fbx
bash launch/inference/merge.sh --source results/giraffe_skin.fbx --target examples/giraffe.glb --output results/giraffe_rigged.glb
```

- Folders work too: `--input_dir` and `--output_dir`. A different `--seed` gives a different skeleton, so try a few.
- **Look at the skeleton before skinning.** Missing tail, wing or ear bones make the skin pass degrade badly. Open the skeleton FBX in Blender, add or fix bones, save, then skin from the *edited* file.
- Merging a skeleton-only file gives a mesh with bones but no weights; merge the skin result.

## Then in Blender (this is where it becomes usable)

1. Import the rigged GLB/FBX. Check scale (`obj.dimensions`) and that the armature is at the origin with transforms applied.
2. Run `blender-craft` `scripts/rig_check.py` (single root at the origin, zero-length bones, left/right pairs, unweighted vertices, too many influences, non-normalised weights; `--fix` for the safe ones) and
   `scripts/stress_poses.py` (a QA action with extreme poses for elbows, knees, shoulders, hips, spine and neck; the character must face -Y with Z up, so reorient first).
3. Fix weights where it fails: smooth, limit to 4 influences per vertex for game engines, rename bones to the target convention (`references/character-rigging.md`).
4. Animate with `references/animation.md` (actions, NLA, retarget with `scripts/retarget.py`, loop check). Export with `references/export-pipelines.md`.

An automatic rig is a starting point. Say so, and show the stress-pose result rather than claiming it is production quality.
