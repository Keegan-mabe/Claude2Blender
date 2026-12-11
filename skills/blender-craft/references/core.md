<!-- Source: EL4CTEO/blender-skills (MIT), skill "blender-core". Merged into blender-craft; links rewritten. -->
> **When to load this:** Foundation for any Blender 5.2+ task an agent drives - running bpy via MCP (live) or headless CLI, context overrides, locale-safe node lookup, enum discovery, 5.x API changes, verification. Use first for any Blender, bpy, .blend or 3D-asset request; routes to the specialized blender-* skills.

# Blender Core (5.2 LTS+, 5.3)

## Route to the specialized skill
| Task | Skill |
|---|---|
| Units, collections, naming, linking, asset libraries | `references/scene-setup.md` |
| Hard-surface modeling, bevels, booleans, normals | `references/hardsurface-modeling.md` |
| Sculpting, multires, remesh | `references/sculpting.md` |
| Retopology, UV unwrap, texel density | `references/retopology-uv.md` |
| PBR materials, color spaces, texture sets | `references/pbr-materials.md` |
| Wear, grime, dust, decals, trim sheets, texture painting | `references/texturing.md` |
| Baking high→low maps (normal, AO, curvature, ...) | `references/texture-baking.md` |
| Geometry Nodes, procedural modeling | `references/geometry-nodes.md` |
| Body rigging, Rigify, weight painting | `references/character-rigging.md` |
| Face rig, shape keys, ARKit, visemes | `references/facial-shapekeys.md` |
| Keyframes, actions, NLA, mocap retarget, loops, root motion | `references/animation.md` |
| Garments, layered clothing, body poke-through | `references/clothing.md` |
| Hair, fur, grooming, hair cards | `references/hair-grooming.md` |
| Poly budgets, LODs, draw calls, cleanup | `references/game-optimization.md` |
| Export: glTF/FBX/USD to Roblox, Unity, Unreal, Godot, web | `references/export-pipelines.md` |
| Cycles/EEVEE settings, compositor, batch render | `references/rendering.md` |
| Lighting, HDRI, camera, turntable | `references/lighting-lookdev.md` |
| Toon/cel/anime shading, outlines, Line Art, Grease Pencil | `references/stylized-npr.md` |
| Terrain, biome scatter, modular kits | `references/environment-kits.md` |
| Video editing (VSE), motion tracking, camera solve | `references/video-editing.md` |
| Time of day, night, sunset, fog, mood (cyberpunk, horror...) | `references/time-of-day.md` |
| Rain, snow, wet surfaces, puddles, lightning, dust/embers | `references/weather-fx.md` |
| Cloth, rigid body, fluids, hair, GN physics | `references/simulation.md` |
| Writing add-ons / extensions | `references/addon-development.md` |
| Batch/headless pipelines, file conversion | `references/pipeline-automation.md` |
| Checking a mesh/asset before delivery (always) | `references/asset-qa.md` |
| End-to-end playbooks (prop, character, Roblox, product shot) | `references/workflow-recipes.md` |

## Execute
**Live (blender-mcp `execute_blender_code`)**: work in small steps and print only what you need. To call a skill script, import it:
```python
import sys, importlib; sys.path.insert(0, r"<craft_dir>/scripts")
import qa_check; importlib.reload(qa_check); print(qa_check.run(objects=["Chair"]))
```
Each MCP call runs in a **fresh namespace**: re-`import` in every call. That's cheap because modules stay cached in `sys.modules`. `reload` only after editing a script.
**Headless (any agent with a shell)**: this prints only the script's JSON (`@@JSON@@` lines):
```
python <craft_dir>/scripts/run_in_blender.py --blend in.blend <script.py> -- --objects Chair --save out.blend
python <craft_dir>/scripts/run_in_blender.py --expr "import bpy; print(len(bpy.data.objects))"
```
**Windows + Git Bash**: MSYS rewrites `//out.png` to `/out.png` (→ `C:\out.png`). Prefix with `MSYS_NO_PATHCONV=1` and pass skill paths as `$(cygpath -m ~/.claude/skills/blender-craft)/...` (or use PowerShell).
Raw form: `blender -b in.blend --factory-startup --python-exit-code 1 -P x.py -- args`. Every script here exposes `run(**kw) -> dict` and the same flags after `--`.
**First call in a session**: `scripts/env_report.py`, which returns the version, engines, GPU, add-ons, units, color management and scene counts.

## Rules
- **Data API over operators**: use `bpy.data`, `bmesh`, `mesh.attributes`, and `foreach_get/set` with numpy. Operators depend on context and selection, and many need a 3D View, which background mode doesn't have.
- If an operator is unavoidable: `with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob], selected_editable_objects=[ob]): bpy.ops...`. Check that the result is `{'FINISHED'}`.
- **Edit mode isolation**: `ob.data` isn't updated while in Edit Mode. Use `bmesh.from_edit_mesh` + `bmesh.update_edit_mesh`, or switch to OBJECT mode before reading.
- **Nodes**: find them by `type` (`n.type == "BSDF_PRINCIPLED"`), never by `name`, because names are localized. Sockets by English name or `identifier` are fine.
- **Enums**: read the valid values with `[i.identifier for i in T.bl_rna.properties[p].enum_items]`. Dynamic enums (`render.engine`, `view_transform`, `look`) under-report, so assign them inside `try/except TypeError` (the message lists the valid values).
- **Engines**: `BLENDER_EEVEE`, `CYCLES`, `BLENDER_WORKBENCH`. Cycles device: `scene.cycles.device = "GPU"` + preferences `compute_device_type`.
- **Evaluated data**: use `ob.evaluated_get(depsgraph)`, then `.to_mesh()`, then always `.to_mesh_clear()`. Call `view_layer.update()` before reading `matrix_world` after a change.
- **Freed data**: applying or removing a modifier, or removing an object or ID, frees it. Collect names first (`[m.name for m in ob.modifiers]`) and never touch the old Python reference afterward, because it returns garbage or crashes.
- **Never trust default names** ("Cube.001"). Keep object references, rename explicitly, and look objects up via `bpy.data.objects[name]`.
- **Scale**: 1 unit = 1 m. Apply rotation/scale (`transform_apply`) before bevels, modifiers with distances, rigging, physics, baking and export.
- **Paths**: `bpy.path.abspath("//textures/x.png")` resolves relative to the .blend. Save explicitly; use `save_as_mainfile(filepath=..., copy=True)` for backups.
- **Live sessions are the user's work**: never `read_factory_settings`, never delete data you didn't create, and save a backup copy before destructive batch edits.
- **GPU module in background**: call `gpu.init()` first (5.2+). `bgl` no longer exists.
- **Big meshes**: no per-vertex `bpy.ops`. Use numpy `foreach_get` (see references/bpy-patterns.md).

## 5.x API changes that break old tutorials/LLM memory
`action.fcurves` → channelbags · `scene.node_tree` → `scene.compositing_node_group` · `material.use_nodes` is deprecated (new materials already have nodes) · `mod["Socket_2"]` → `mod.properties.inputs.Socket_2.value` (5.2) · `BLENDER_EEVEE_NEXT` → `BLENDER_EEVEE` · Boolean `FAST` → `FLOAT` · bone layers → bone collections · `bl_info` add-ons → extensions (`blender_manifest.toml`) · `bpy.props` values are no longer dict-accessible (`scene["cycles"]`) · 5.3: compositor effects stack, glTF WebP options → compressed-image options, VSE `EXPAND` → `RIPPLE`. Full table: [references/api-changes-5x.md](references/api-changes-5x.md).

## Verify (required before saying "done")
1. Numbers, not adjectives: report tris, objects, materials, dimensions (`ob.dimensions`) and the output files written.
2. Geometry changed → run `references/asset-qa.md` `qa_check.py` (z-fighting, detached parts, non-manifold, flipped normals, scale).
3. Look at it: MCP `look` (`mode="angles"`, shading `material`/`wireframe`). Headless: `scripts/review_shots.py` renders contact sheets.
4. Re-read your own output: confirm that exported files exist and that their size is non-zero.

## References
- [references/api-changes-5x.md](references/api-changes-5x.md): 4.x→5.3 migration table. Load it when code fails with AttributeError/KeyError.
- [references/bpy-patterns.md](references/bpy-patterns.md): verified snippets for bmesh, attributes, numpy, temp_override, depsgraph, drivers, append/link, handlers and timers.
