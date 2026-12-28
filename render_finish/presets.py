"""Copying settings to and from plain dicts, and preset files on disk."""
import json
import os
import re

import bpy

SKIP = {"rna_type", "name"}


def to_dict(pg):
    out = {}
    for p in pg.bl_rna.properties:
        k = p.identifier
        if k in SKIP or p.is_readonly and p.type != "COLLECTION" and p.type != "POINTER":
            continue
        v = getattr(pg, k)
        if p.type == "COLLECTION":
            out[k] = [dict(to_dict(i), name=i.name) for i in v]
        elif p.type == "POINTER":
            out[k] = to_dict(v)
        elif getattr(p, "is_array", False) or p.type in {"FLOAT", "INT", "BOOLEAN"} and getattr(p, "array_length", 0):
            out[k] = list(v)
        else:
            out[k] = v
    return out


def from_dict(pg, d):
    for p in pg.bl_rna.properties:
        k = p.identifier
        if k in SKIP or k not in d:
            continue
        v = d[k]
        try:
            if p.type == "COLLECTION":
                coll = getattr(pg, k)
                coll.clear()
                for item in v:
                    new = coll.add()
                    new.name = item.get("name", "")
                    from_dict(new, item)
            elif p.type == "POINTER":
                from_dict(getattr(pg, k), v)
            elif not p.is_readonly:
                setattr(pg, k, v)
        except (TypeError, ValueError, AttributeError) as e:
            print(f"[Render Finish] skipped {k}: {e}")


def merge_lightmix(settings, saved):
    """Presets carry lights by name; keep the scene's groups, take matching values."""
    by_name = {i["name"]: i for i in saved}
    for item in settings.lightmix:
        if item.name in by_name:
            s = by_name[item.name]
            item.strength = s.get("strength", 1.0)
            item.tint = s.get("tint", (1, 1, 1))
            item.mute = s.get("mute", False)
            item.solo = s.get("solo", False)


def look_to_dict(look):
    return {"settings": to_dict(look.settings), "curve_json": look.curve_json}


def apply_dict_to_look(look, d, keep_lights=True):
    from .props import suspended
    with suspended():
        saved_lm = d["settings"].get("lightmix", [])
        names = [i.name for i in look.settings.lightmix]
        s = dict(d["settings"])
        s.pop("lightmix", None)
        from_dict(look.settings, s)
        if keep_lights:
            merge_lightmix(look.settings, saved_lm)
        else:
            from_dict(look.settings, {"lightmix": saved_lm})
        look.curve_json = d.get("curve_json", "")
        _ = names


# ---------------------------------------------------------------- files

def user_dir(sub):
    try:
        base = bpy.utils.extension_path_user(__package__, path=sub, create=True)
    except (ValueError, AttributeError):
        base = os.path.join(bpy.utils.user_resource("CONFIG"), "render_finish", sub)
        os.makedirs(base, exist_ok=True)
    return base


def _safe(name):
    return re.sub(r"[^\w\- ]+", "_", name).strip() or "preset"


def preset_path(name):
    return os.path.join(user_dir("presets"), _safe(name) + ".json")


def save_preset(name, look):
    with open(preset_path(name), "w", encoding="utf-8") as f:
        json.dump({"name": name, **look_to_dict(look)}, f, indent=1)


def load_preset(key):
    if key.startswith("BUILTIN:"):
        return builtin(key[8:])
    with open(key, encoding="utf-8") as f:
        return json.load(f)


def delete_preset(key):
    if not key.startswith("BUILTIN:") and os.path.isfile(key):
        os.remove(key)


_items_cache = []


def enum_items():
    items = [(f"BUILTIN:{k}", k, "Built-in starter") for k in BUILTINS]
    d = user_dir("presets")
    for fn in sorted(os.listdir(d)):
        if fn.endswith(".json"):
            items.append((os.path.join(d, fn), fn[:-5], "Saved preset"))
    _items_cache[:] = items  # keep strings alive for Blender
    return _items_cache


# Starter finishes. Only the keys that differ from defaults are listed.
# The approved clean studio grade (blender-studio skill, studio/grade.py): gentle S-curve with a slightly
# lifted black, a very soft vignette, product colour untouched. "Studio Still" has no bloom (stills);
# "Studio Glow" adds the soft bloom used for LED and silhouette shots.
# Curve order is R, G, B, then C (combined): the S-curve goes on C, as in the scene grade.
STUDIO_CURVE = '[[[0, 0], [1, 1]], [[0, 0], [1, 1]], [[0, 0], [1, 1]], [[0, 0.012], [0.25, 0.215], [0.75, 0.785], [1, 1]]]'
_STUDIO = dict(vignette_enabled=True, vignette_amount=0.16, vignette_inner=0.55, vignette_outer=1.45)
BUILTIN_CURVES = {"Studio Still": STUDIO_CURVE, "Studio Glow": STUDIO_CURVE}

BUILTINS = {
    "Studio Still": dict(_STUDIO),
    "Studio Glow": dict(_STUDIO, bloom_enabled=True, bloom_threshold=1.0, bloom_size=0.5, bloom_strength=0.25),
    "Clean Commercial": dict(exposure=0.1, contrast=1.08, saturation=1.05, warmth=-0.08,
                             highlights=1.0, lut="CLEAN", lut_strength=0.6, bloom_enabled=True,
                             bloom_threshold=1.5, bloom_strength=0.12),
    "Warm Cinematic": dict(exposure=-0.1, contrast=1.12, warmth=0.35, saturation=0.95,
                           lut="WARM_FILM", lut_strength=0.8, bloom_enabled=True, bloom_strength=0.25,
                           vignette_enabled=True, vignette_amount=0.3, grain_enabled=True,
                           grain_amount=0.03),
    "Dark Moody": dict(exposure=-0.6, contrast=1.2, saturation=0.8, warmth=-0.15, shadows=0.85,
                       lut="MATTE", lut_strength=0.7, vignette_enabled=True, vignette_amount=0.5,
                       grain_enabled=True, grain_amount=0.05),
    "Bold Contrast": dict(contrast=1.35, saturation=1.2, highlights=1.1, shadows=0.9,
                          lut="TEAL_ORANGE", lut_strength=0.5, streaks_enabled=True,
                          streaks_strength=0.15),
    "Neutral": dict(),
}


def builtin(name):
    base = {"settings": {}, "curve_json": ""}
    base["settings"].update(_defaults())
    base["settings"].update(BUILTINS[name])
    base["curve_json"] = BUILTIN_CURVES.get(name, "")
    return base


def _defaults():
    out = {}
    from .props import RF_LookSettings
    for p in RF_LookSettings.bl_rna.properties:
        if p.identifier in SKIP or p.type in {"COLLECTION", "POINTER"}:
            continue
        if getattr(p, "is_array", False):
            out[p.identifier] = list(p.default_array)
        else:
            out[p.identifier] = p.default
    return out
