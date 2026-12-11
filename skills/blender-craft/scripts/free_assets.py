"""Search, download and apply free CC0 assets from Poly Haven and ambientCG (materials, HDRIs, models).

One shared cache for every project (default ~/Documents/Blender/FreeAssets, or $FREE_ASSETS_DIR), with
MANIFEST.json recording each asset's source URL and licence. Both libraries are CC0: any use, no credit needed.
Search and get need no scene; apply builds the material / world / model in the open .blend.

Search (metadata only, downloads nothing):
  blender -b -P free_assets.py -- search "brushed metal" [--type material|hdri|model] [--source both|polyhaven|ambientcg] [--limit 15]
Download into the cache (always --dry-run first and tell the user the list and size):
  blender -b -P free_assets.py -- get ambientcg:Metal009 polyhaven:studio_small_09 [--res 2k] [--dry-run]
Apply in a scene (downloads if not cached):
  blender -b f.blend -P free_assets.py -- apply ambientcg:Metal009 --objects Body --tile 2 --save f.blend
  blender -b f.blend -P free_assets.py -- apply polyhaven:studio_small_09 --strength 0.6 --rotation 90
  blender -b f.blend -P free_assets.py -- apply polyhaven:wall_clock --height 0.3 --location 0 0.5 0
  MCP: import free_assets as fa; print(fa.run(action="apply", ids=["ambientcg:Metal009"], objects=["Body"]))
Ids are source:asset_id as printed by search. Materials go through build_pbr_material.py.
Plain stdlib for search/get: also runs under Blender's bundled python.exe without bpy.
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
import zipfile

try:
    import bpy  # noqa: F401
    IN_BLENDER = True
except ImportError:
    IN_BLENDER = False

MARK = "@@JSON@@"
UA = {"User-Agent": "blender-craft-free-assets/1.0"}
PH = "https://api.polyhaven.com"
ACG = "https://ambientcg.com/api/v2/full_json"
PH_TYPE = {"material": "textures", "hdri": "hdris", "model": "models"}
ACG_TYPE = {"material": "Material", "hdri": "HDRI", "model": "3DModel"}
PH_MAPS = ["Diffuse", "Rough", "nor_gl", "Displacement", "AO", "Metal"]
IMG = (".jpg", ".jpeg", ".png", ".exr", ".hdr", ".tif", ".tiff")


def cache_dir():
    d = os.environ.get("FREE_ASSETS_DIR") or os.path.join(os.path.expanduser("~"), "Documents", "Blender", "FreeAssets")
    os.makedirs(d, exist_ok=True)
    return d


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()


def jget(url):
    return json.loads(fetch(url))


def _manifest():
    p = os.path.join(cache_dir(), "MANIFEST.json")
    return p, (json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {})


def _record(key, entry):
    p, m = _manifest()
    m[key] = entry
    json.dump(m, open(p, "w", encoding="utf-8"), indent=1)


# ---------- search ----------
def search(query, type_=None, source="both", limit=15):
    words = query.lower().split()
    hits = []
    if source in ("both", "polyhaven"):
        types = [PH_TYPE[type_]] if type_ else list(PH_TYPE.values())
        for t in types:
            for aid, a in jget(f"{PH}/assets?t={t}").items():
                text = " ".join([aid, a.get("name", "")] + a.get("tags", []) + a.get("categories", [])).lower()
                if all(w in text for w in words):
                    kind = {v: k for k, v in PH_TYPE.items()}[t]
                    hits.append({"id": f"polyhaven:{aid}", "name": a.get("name"), "type": kind,
                                 "page": f"https://polyhaven.com/a/{aid}", "popularity": a.get("download_count", 0)})
    if source in ("both", "ambientcg"):
        types = [ACG_TYPE[type_]] if type_ else list(ACG_TYPE.values())
        for t in types:
            q = urllib.parse.urlencode({"type": t, "q": query, "limit": limit, "sort": "Popular"})
            for a in jget(f"{ACG}?{q}").get("foundAssets", []):
                if a["dataType"] != t or any(h["id"] == f"ambientcg:{a['assetId']}" for h in hits):
                    continue  # the API's type filter is loose; keep one entry per asset
                kind = {v: k for k, v in ACG_TYPE.items()}[t]
                hits.append({"id": f"ambientcg:{a['assetId']}", "name": a.get("displayName"), "type": kind,
                             "page": a.get("shortLink"), "popularity": a.get("downloadCount", 0)})
    hits.sort(key=lambda h: -(h["popularity"] or 0))
    return {"ok": True, "query": query, "count": len(hits), "hits": hits[:limit * 2]}


# ---------- download ----------
def _ph_files(aid, res):
    d = jget(f"{PH}/files/{aid}")
    out = []
    if "hdri" in d:
        r = d["hdri"].get(res) or d["hdri"]["2k"]
        out.append((r["hdr"]["url"], f"{aid}_{res}.hdr", r["hdr"]["size"]))
        return "hdri", out
    if "gltf" in d:
        g = (d["gltf"].get(res) or d["gltf"]["1k"])["gltf"]
        out.append((g["url"], f"{aid}.gltf", g["size"]))
        for k, v in g.get("include", {}).items():
            out.append((v["url"], k, v["size"]))
        return "model", out
    for m in PH_MAPS:
        if m in d and res in d[m]:
            e = d[m][res].get("jpg") or d[m][res].get("png")
            out.append((e["url"], f"{aid}_{m}_{res}.{e['url'].rsplit('.', 1)[-1]}", e["size"]))
    return "material", out


def _acg_files(aid, res):
    q = urllib.parse.urlencode({"id": aid, "include": "downloadData"})
    found = jget(f"{ACG}?{q}").get("foundAssets", [])
    if not found:
        raise ValueError(f"ambientCG asset not found: {aid}")
    a = found[0]
    kind = {v: k for k, v in ACG_TYPE.items()}.get(a["dataType"], a["dataType"])
    dls = [d for c in a["downloadFolders"]["default"]["downloadFiletypeCategories"].values() for d in c["downloads"]]
    R = res.upper()
    pick = (next((d for d in dls if d["attribute"] == f"{R}-JPG"), None)
            or next((d for d in dls if d["attribute"].startswith(R)), None) or dls[0])
    return kind, [(pick["downloadLink"], f"{aid}_{pick['attribute']}.zip", pick["size"])]


def _unzip(zpath, dest):
    with zipfile.ZipFile(zpath) as z:
        for n in z.namelist():
            base = os.path.basename(n)  # flatten: no path traversal
            low = base.lower()
            keep = low.endswith(IMG + (".gltf", ".glb", ".bin", ".fbx", ".obj", ".mtl", ".blend"))
            if not base or not keep or "normaldx" in low or "preview" in low or low.endswith("tonemapped.jpg"):
                continue
            with z.open(n) as src, open(os.path.join(dest, base), "wb") as dst:
                dst.write(src.read())
    os.remove(zpath)


def get(asset, res="2k", dry_run=False):
    source, aid = asset.split(":", 1)
    kind, files = (_ph_files if source == "polyhaven" else _acg_files)(aid, res)
    folder = os.path.join(cache_dir(), source, kind, aid)
    size = sum(f[2] or 0 for f in files)
    info = {"id": asset, "type": kind, "folder": folder, "mb": round(size / 1e6, 1), "files": [f[1] for f in files]}
    if dry_run:
        return info
    os.makedirs(folder, exist_ok=True)
    for url, name, _ in files:
        target = os.path.join(folder, name)
        if name.endswith(".zip"):
            if not any(fn.lower().endswith(IMG + (".gltf", ".glb", ".fbx", ".obj", ".blend")) for fn in os.listdir(folder)):
                open(target, "wb").write(fetch(url))
                _unzip(target, folder)
        elif not os.path.exists(target):
            os.makedirs(os.path.dirname(target), exist_ok=True)
            open(target, "wb").write(fetch(url))
    info["files"] = sorted(os.listdir(folder))
    page = f"https://polyhaven.com/a/{aid}" if source == "polyhaven" else f"https://ambientcg.com/a/{aid}"
    _record(asset, {"type": kind, "folder": folder, "res": res, "page": page, "license": "CC0"})
    return info


# ---------- apply (needs bpy) ----------
def _apply_material(info, objects, tile, name):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import build_pbr_material as b
    return b.run(name=name or "M_" + info["id"].split(":")[1], textures=[info["folder"]], objects=objects, tile=tile)


def _apply_hdri(info, strength, rotation):
    import math
    sc = bpy.context.scene
    world = sc.world or bpy.data.worlds.new("World")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    f = next(os.path.join(info["folder"], n) for n in info["files"] if n.lower().endswith((".hdr", ".exr")))
    tc, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    env, bg, out = nt.nodes.new("ShaderNodeTexEnvironment"), nt.nodes.new("ShaderNodeBackground"), nt.nodes.new("ShaderNodeOutputWorld")
    env.image = bpy.data.images.load(f, check_existing=True)
    mp.inputs["Rotation"].default_value[2] = math.radians(rotation)
    bg.inputs["Strength"].default_value = strength
    for i, n in enumerate((tc, mp, env, bg, out)):
        n.location = (i * 250 - 600, 0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return {"world": world.name, "image": os.path.basename(f), "strength": strength, "rotation": rotation}


def _apply_model(info, height, location):
    from mathutils import Vector
    files = [os.path.join(info["folder"], n) for n in info["files"]]
    f = next((p for p in files if p.lower().endswith((".gltf", ".glb"))), None) or \
        next((p for p in files if p.lower().endswith((".fbx", ".obj"))), None)
    if not f:
        raise ValueError("no importable model file in " + info["folder"])
    before = set(bpy.data.objects)
    ext = f.lower().rsplit(".", 1)[-1]
    if ext in ("gltf", "glb"):
        bpy.ops.import_scene.gltf(filepath=f)
    elif ext == "fbx":
        bpy.ops.import_scene.fbx(filepath=f)
    else:
        bpy.ops.wm.obj_import(filepath=f)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new("ASSET_" + info["id"].split(":")[1], None)
    (new[0].users_collection[0] if new else bpy.context.collection).objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    s = (height / (hi.z - lo.z)) if height and hi.z > lo.z else 1.0
    root.scale = (s, s, s)
    centre = (lo + hi) / 2
    root.location = Vector(location or (0, 0, 0)) - Vector((centre.x * s, centre.y * s, lo.z * s))
    dims = [round((hi[i] - lo[i]) * s, 4) for i in range(3)]
    return {"root": root.name, "objects": len(new), "size_m": dims, "scale": round(s, 4)}


def run(action="search", query=None, ids=None, type=None, source="both", limit=15, res="2k", dry_run=False,
        objects=None, tile=1.0, name=None, strength=1.0, rotation=0.0, height=None, location=None, **_):
    if action == "search":
        return search(query or " ".join(ids or []), type, source, limit)
    infos = [get(a, res, dry_run) for a in ids or []]
    if action == "get" or dry_run:
        return {"ok": True, "assets": infos, "total_mb": round(sum(i["mb"] for i in infos), 1), "cache": cache_dir()}
    if not IN_BLENDER:
        raise RuntimeError("apply needs Blender: blender -b f.blend -P free_assets.py -- apply ...")
    done = []
    for info in infos:
        if info["type"] == "material":
            r = _apply_material(info, objects, tile, name)
        elif info["type"] == "hdri":
            r = _apply_hdri(info, strength, rotation)
        elif info["type"] == "model":
            r = _apply_model(info, height, location)
        else:
            raise ValueError(f"cannot apply type {info['type']}")
        done.append({"id": info["id"], **r})
    return {"ok": True, "applied": done}


def _emit(d):
    print(MARK + json.dumps(d, separators=(",", ":"), default=str), flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    p.add_argument("action", choices=["search", "get", "apply"])
    p.add_argument("terms", nargs="+", help="search words, or source:id ids")
    p.add_argument("--type", choices=list(PH_TYPE), default=None)
    p.add_argument("--source", choices=["both", "polyhaven", "ambientcg"], default="both")
    p.add_argument("--limit", type=int, default=15)
    p.add_argument("--res", default="2k", help="1k 2k 4k 8k")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--objects", nargs="*", default=None)
    p.add_argument("--tile", type=float, default=1.0)
    p.add_argument("--name", default=None, help="material name")
    p.add_argument("--strength", type=float, default=1.0, help="HDRI strength")
    p.add_argument("--rotation", type=float, default=0.0, help="HDRI rotation, degrees")
    p.add_argument("--height", type=float, default=None, help="scale a model to this height in metres")
    p.add_argument("--location", nargs=3, type=float, default=None)
    p.add_argument("--save", default=None)
    a = p.parse_args(argv)
    kw = vars(a)
    terms = kw.pop("terms")
    kw["query"], kw["ids"] = (" ".join(terms), None) if a.action == "search" else (None, terms)
    try:
        out = run(**kw)
        if a.save and IN_BLENDER:
            bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(a.save))
            out["saved"] = a.save
        _emit(out)
    except Exception as e:
        _emit({"ok": False, "error": f"{type(e).__name__}: {e}"})
        sys.exit(1)
