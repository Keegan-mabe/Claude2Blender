---
name: hunyuan3d
description: Make a 3D model from one or a few images with Tencent's Hunyuan3D 2.0 and 2.1 (open weights, run locally), then bring it into Blender cleaned up and to scale. One skill for both versions, with a choice guide, hardware and licence checks, the local API, and the import-and-clean steps. Use for props, set dressing, background objects, concept blockouts and "make this picture 3D" requests. Not for the hero product, logos or anything that must match real CAD.
license: MIT (this skill). Hunyuan3D itself is under the Tencent Hunyuan 3D Community License, not MIT: read the licence section.
metadata:
  sources: Tencent-Hunyuan/Hunyuan3D-2 and Tencent-Hunyuan/Hunyuan3D-2.1 (READMEs, api_server.py, blender_addon.py), checked July 2026
  bucket: generators (feeds blender-craft; unirig comes after it for rigs)
---

# Hunyuan3D (2.0 and 2.1 together)

Image to 3D in two stages: a **shape** model (Hunyuan3D-DiT) makes a mesh from a picture, then a **paint** model textures it. Both versions are open weights
and run on your own GPU through a Python API, a Gradio page or a small HTTP server. Output is a trimesh object saved as GLB or OBJ.

## Use it, or not

| Good for | Not for |
|---|---|
| props and set dressing (lab equipment, plants, furniture), background objects, concept blockouts, quick scale and silhouette tests | the **hero product** (it comes from real CAD), logos and text, anything dimension-critical, crisp hard-surface edges, parts that must fit together |

AI meshes have unknown real-world size, dense or uneven topology, textures with baked-in shading and soft detail. Plan on cleanup (below). A human check of every result is required.

## 2.0 or 2.1

| | Hunyuan3D-2.0 (Jan 2025) | Hunyuan3D-2.1 (Jun 2025) |
|---|---|---|
| Strength | many variants: **Turbo** and **Fast** (quicker), **mini** (0.6B shape), **2mv** multiview (front, back, left, right), Paint-Turbo, a Delight model | **PBR** materials (albedo, metallic, roughness) from the 2B paint model; all training code released |
| VRAM, as stated by the READMEs | about 6 GB for shape; 16 GB for shape + texture | about 10 GB for shape; 21 GB for texture; 29 GB for both |
| Setup | Python deps plus two compiled CUDA extensions for texture (`custom_rasterizer`, `differentiable_renderer`) | Python 3.10, PyTorch 2.5.1 + CUDA 12.4 pinned in the README; Gradio app has `--low_vram_mode` |
| Pick it when | VRAM is limited, you want speed, or you have several views of the object | you want the best textured, PBR-ready result and have the VRAM |

Default advice: **shape only first** (either version), look at it, and texture in Blender with real PBR values (`blender-craft`: `pbr-materials`, `texturing`) unless the AI texture is good enough
for a background prop. Use 2mv when you have clean multi-view images, since it gives the model real information about the back.

### This machine (check again before relying on it)
The user's PC has an NVIDIA RTX 5070 with 12 GB. That fits shape generation for both versions. Textured output is over what the READMEs list (16 or 21 GB), so expect to need
low-VRAM modes, offloading or shape-only. That is untested here. RTX 50-series (Blackwell) GPUs generally need a PyTorch build with CUDA 12.8 or newer, while the 2.1 README pins
CUDA 12.4: expect to install a newer PyTorch and rebuild the CUDA extensions, and verify with a tiny run before promising results. Never install anything without asking (below).

## Licence (read it with the user before using anything generated)

- The **Tencent Hunyuan 3D Community License** applies, with a defined **Territory that excludes the European Union, the United Kingdom and South Korea**: it does not grant rights there.
- Licensees with more than **1 million monthly active users** must request a licence from Tencent.
- An **Acceptable Use Policy** is part of the agreement. Outputs on their own are not "Model Derivatives", but the rules on using the models still apply.
- This is a plain-language pointer, not legal advice. Record the version, the date and where the user lives in the project notes, and have the user confirm before publishing work
  that contains generated assets. Never present an AI asset as a real product or a real person.

## Installing (ask first)

Everything below is a large download (model weights from Hugging Face are several GB) and a GPU setup. Ask the user, state the size and the licence, use a separate folder and a Python
virtual environment, and keep the install notes. `git clone https://github.com/Tencent-Hunyuan/Hunyuan3D-2` (or `-2.1`), `pip install -r requirements.txt`, `pip install -e .`; for texture,
build the extensions (on Windows that needs a C++ build toolchain). Weights download on first use.

## Run it

Python (2.0 names; 2.1 uses `hy3dshape` and `textureGenPipeline`, see its README):

```python
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline
pipe = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained('tencent/Hunyuan3D-2')
mesh = pipe(image='prop.png')[0]            # trimesh object
mesh.export('prop.glb')
# texture (needs the paint pipeline and the VRAM): Hunyuan3DPaintPipeline.from_pretrained('tencent/Hunyuan3D-2')(mesh, image='prop.png')
```

Local HTTP server (both versions ship `api_server.py`):

```
python api_server.py --host 127.0.0.1 --port 8080
curl -X POST http://localhost:8080/generate -H "Content-Type: application/json" -d '{"image": "<base64>"}' -o prop.glb
```

2.1's server exposes `/generate` (blocking) and `/send` (asynchronous, returns a task id; poll the status endpoint) with options: `remove_background` (true), `texture` (false),
`seed` (1234), `octree_resolution` (256), `num_inference_steps` (5), `guidance_scale` (5.0), `num_chunks` (8000), `face_count` (40000), `type` (`glb`). Bind to 127.0.0.1 unless asked otherwise.
2.0 also ships `blender_addon.py`, a Blender add-on that talks to this server.

### Good input images
One object, centred, plain or removable background, soft even light (a "delighted" look gives cleaner textures), a three-quarter view that shows the form, high resolution, no text.
Several views of the same object: use the multiview model.

## Into Blender, cleaned and to scale

1. **Import**: `bpy.ops.import_scene.gltf(filepath="prop.glb")`. The importer converts Y-up to Z-up. Parent everything under one empty.
2. **Real size**: AI output has arbitrary units. Measure `obj.dimensions`, compare to the real object, scale the parent, apply scale, put the origin at the base, drop it on the floor.
3. **Clean**: remove loose geometry and doubles, recalculate normals, check for holes, then reduce or rebuild: `blender-craft` `scripts/auto_retopo.py` and `references/retopology-uv.md`; `scripts/uv_pack.py` for UVs
   and `scripts/texel_density.py`.
4. **Materials**: AI textures carry baked light and shadow. For hero-adjacent props rebuild with real PBR values and your own textures; for backgrounds use the texture but kill the shine if it looks dotty
   (disconnect the noisy normal or roughness map).
5. **Check**: `scripts/qa_check.py` and `scripts/review_shots.py` (see `references/asset-qa.md`), then a test render in the real scene at the shot's distance. Soft detail is fine out of focus.
6. **Rig only if it must deform**: `unirig` for creatures and characters. Rigid props are just parented parts.

Keep the source image, the seed, the model version and the licence note next to the `.glb` so the asset can be regenerated and audited.

## Alternatives when this does not fit
Poly Haven (CC0, real scans: `blender-craft` `references/polyhaven.md`), modelling it in Blender, or a paid image-to-3D API (fal.ai Tripo or Trellis, Meshy) with the user's key and consent: see `dream-loop/references/fal.md`.
