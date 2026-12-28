# Merge log: what was combined, dropped and settled

Date: 2026-11-16. Sources were read from shallow clones of the seven repositories (kept outside the project). Nothing was installed or run from them except the scripts that are
now in `blender-craft/` and `dream-loop/`, which were syntax-checked in Blender 5.3 and smoke-tested (see "Checked" at the end).

## 1. The three `blender-skills` repositories, combined into `blender-craft`

| Repo | Size | Character | Verdict |
|---|---|---|---|
| EL4CTEO/blender-skills | 28 skills, 43 scripts, Blender 5.2 LTS+, every script tested in a real Blender | deep, executable, 5.x API aware | **Base.** All 28 became `references/*.md`; all scripts in `scripts/`; one shared `_bpyx.py` (27 identical copies reduced to 1) |
| arjun988/blender-skills | 94 skills, mostly 500-900 byte text packs, MCP-driven | broad and shallow; game-art oriented | **Mined.** Unique parts folded in; 27 duplicates dropped; style packs condensed |
| kevinbadi/blender-skills | 16 skills, JS scripts over blender-mcp port 9876, Mac paths, Meshy API | product-shot recipes | **Mined.** Parameters and ideas kept; scripts replaced |

### Folded in from arjun988
- `blender-director` + `reference-image-match` + `visual-match-checklist` + `asset-pipeline` + `validation-checklist` -> `references/director-workflow.md`
- naming conventions and all MUST DO / MUST NOT DO lists, de-duplicated -> `references/studio-rules.md`
- `camera-cinematography` (+ move library, lens guide) -> `references/camera-and-moves.md`
- `compositing` (+ pass stack, grade presets) -> `references/compositing.md` (and its API corrected: it used old patterns; the snippet was tested in 5.3)
- `lookdev` iteration rule (change one variable per pass) -> `director-workflow.md`
- `archviz`, `set-dressing`, `isometric-style` -> `references/sets-and-interiors.md`
- `prop-artist`, `vehicle-artist`, `character-artist`, `character-archetypes`, `creature-artist`, `vegetation-artist`, `collision-proxy`, `vfx-fx`, `procedural-modeling`
  -> `references/specialist-disciplines.md` (EL4CTEO has no equivalent)
- 55 style, mood, world and genre packs -> `references/style-and-world-packs.md` (boilerplate removed; the tiny sub-reference files were not copied)

### Dropped from arjun988 as duplicates of tested EL4CTEO skills
animation, asset-optimization, blender-modeler, cloth-sim, export-pipeline, godot-export, unity-export, unreal-export, geometry-nodes, hair-groom, hard-surface, lighting, lod-pipeline,
materials, physics-sim, qa-review, rendering, retopology, rigging, scene-assembly, sculpting, texture-workflow, uv-workflow. Their rule lists were merged into `studio-rules.md` first, so nothing unique was lost.
Not carried over by design: the Cursor, Kiro and Codex install material, the website, the `.cursor` copies of every skill, and the `blender-director` routing table's game-engine rows (the router in `SKILL.md` replaces it).

### Folded in from kevinbadi
- turntable, slow-zoom, dolly-rotate, crane-shot, dynamic-full-loop, perfect-loop -> table in `camera-and-moves.md` (their values, plus the loop-frame trick)
- polyhaven-studio-setup, -hdri-showcase, -material-swap, -texture-apply, -scene-builder, product-polish, threejs-export, image-to-3d, multi-image-to-3d -> `references/product-shots.md` and `references/polyhaven.md`,
  with `scripts/polyhaven_fetch.js` replacing their five JS scripts (no blender-mcp socket needed)
- `blender-toolkit` (a WebSocket server add-on for Mixamo retargeting, from a third repository) was **not** carried over: it needs its own add-on and config, and `retarget.py` + `blender-core` already cover running
  and retargeting. `image-to-3d` / `multi-image-to-3d` use the paid Meshy API: kept as one line in `product-shots.md`, to be used only with the user's key and consent.

## 2. The other repositories
- **Hunyuan3D-2 and 2.1** -> one skill `hunyuan3d`: a choice guide, VRAM figures from both READMEs, the local API, the licence terms (territory excludes EU, UK, South Korea; 1M-user clause), and the import-and-clean steps. Nothing bundled.
- **UniRig** -> `unirig` (standalone): usage, install notes, the status of the released models and the SkinTokens successor, and how to validate the result with `rig_check.py` and `stress_poses.py`. Nothing bundled.
- **dream-loop** -> `dream-loop` (standalone, last): the target-and-critic loop, rubric and exit criteria adapted for Claude and Blender; the fal.ai helper, its tests and `fal.md` kept unchanged.

## 3. Contradictions with files already in this project, and how each was settled

| # | Existing statement | New material | Resolution |
|---|---|---|---|
| 1 | `saas-animation`: "nothing here needs an AI video or image model" | dream-loop needs an image generator for its target; Hunyuan3D and UniRig are AI models | **Scoped, not removed.** No AI video or image in the *final picture*. AI is allowed around it: `hunyuan3d` for background props, an image generator for an internal target. The hero product and logos always come from real CAD and logo files; assets are licence-checked and flagged. Edited in `saas-animation/SKILL.md`. *This is a judgment call; change it if you disagree.* |
| 2 | `saas-animation`: "storyboard first, wait for approval, every time" | dream-loop: "do not ask questions, just go"; arjun988: brief before work | **Storyboard approval wins.** dream-loop works inside an approved target and never changes the story, claims, logo or geometry. Stated in `dream-loop/SKILL.md` and `claude4blender`. |
| 3 | `saas-animation/references/blender.md`: one light source on a near-black world | EL4CTEO and arjun988: three-point rig as the default | **Both, by job.** One dominant motivated key for ads and films; three-point for asset review and catalogue stills. Added to `blender.md` and `product-shots.md`. |
| 4 | `blender.md`: render at 1920 and upscale to 4K (about 8 s a frame on an M2 Pro) | the real film rendered native 4K, 128 samples, 55-70 s a frame on an RTX 5070 | **Time one frame, then choose.** Both routes documented in `blender.md`; the film route has scripts. |
| 5 | `blender.md`: run Blender headless with its own `kit.py` | EL4CTEO: `run_in_blender.py`, `_bpyx` helpers | **Compatible.** Kept `kit.py` for the ad template; `blender-craft` is for everything else. Cross-linked. |
| 6 | dream-loop Plus mode: "do not use Blender for modeling, too slow" and "very large models should not run this" | this project models the product in real CAD and Blender | **Dropped the Blender line** (it targets web apps). Kept the cost-saving variant with subagents doing the building. |
| 7 | kevinbadi product-polish: roughness 0.02, clear-coat 1.0, glass-like finish | the project's ABS, soft-touch and TPE presets | **Presets and `pbr-values.md` win** for plastics and rubber. The polish look is only for lacquer or glass. Noted in `product-shots.md`. |
| 8 | arjun988 lens guide: story/product 35-50 mm; EL4CTEO: product and portrait 85-135 mm | | **Hero close-ups 85-135; context shots 35-50.** In `camera-and-moves.md`. |
| 9 | arjun988 naming (`LGT_`, `CAM_`...) | the add-on looks things up by `C2B ...` names | **Both.** Use the prefixes for your own objects; never rename `C2B` objects. In `studio-rules.md`. |
| 10 | kevinbadi and arjun988 drive Blender through blender-mcp; the add-on starts Claude with `--strict-mcp-config --disallowedTools mcp__*` | | **Inside the add-on there is no MCP**: generated code runs through the Apply step. The skills run headless, in a live blender-mcp session, or as read-only guidance; `core.md` explains the modes. |
| 11 | Hunyuan3D licence excludes EU, UK, South Korea; the repo spec (`ASTRA_PROMPT.md`) says "never commit anything licensed" | | Nothing from Hunyuan3D, UniRig or the other repositories' model files is bundled. MIT-licensed scripts are bundled with their licence in `CREDITS.md`; the kevinbadi repository has no licence file, so only ideas were used, rewritten. |
| 12 | `ASTRA_PROMPT.md` "Blender 5.x or newer only"; add-on manifest says 4.2+ | EL4CTEO targets 5.2 LTS+ | Skills say 5.2+ (most guidance also works on 4.2+); the add-on prompt additions are written to be version-safe. |

## 4. Not done, or not verified
- Hunyuan3D and UniRig were **not installed or run**: the skills describe them from their READMEs and licences. VRAM and RTX 50-series notes are reasoning, not tests; the skills say so.
- The 55 style packs and the EL4CTEO references were not re-tested; only their scripts were, and only the ones named under "Checked".
- Poly Haven was queried for metadata only (search and a dry run), not downloaded.
- The `claude4blender`, `blender-craft`, `hunyuan3d`, `unirig` and `dream-loop` skills are in this repository; they are installed into Claude only if you run the installer.

## 5. Checked
Syntax of all 43 EL4CTEO scripts (the 2 new film scripts were run for real) in Blender 5.3; `env_report.py` and `qa_check.py` run on a default cube; `film_assemble.py` encoded six real frames with a caption and fade; `polyhaven_fetch.js --search` and `--dry-run`;
the compositor snippet built in 5.3 (after fixing `glare_type`, which no longer exists); `dream-loop` helper tests, 9 of 9 passed. The add-on tests are listed in the repository README.
