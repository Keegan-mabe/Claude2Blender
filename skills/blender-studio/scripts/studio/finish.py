"""Render Finish recipes: capture a shot once, then make and export Looks without re-rendering.

Needs the Render Finish add-on (repo folder `render_finish/`). `load_addon()` uses the installed
extension when it is enabled, otherwise imports the source from the Claude4Blender repo.
"""
import os, sys, json
import bpy

# The recipes. Each Look starts from a Render Finish built-in preset, then changes a few things.
# Light groups are matched by words in their names, so any rig with "key", "rim" etc. works.
LOOKS = {
    "Studio": dict(preset="Studio Still"),                    # the approved still grade, no bloom
    "Glow": dict(preset="Studio Glow"),                       # same, soft bloom for LED shots
    "Rim Drama": dict(preset="Studio Still", exposure=0.25, contrast=1.1,
                      lights={"key": 0.45, "fill": 0.3, "bounce": 0.3, "world": 0.5, "rim": 2.2}),
    "Product Pop": dict(preset="Studio Glow", lights={"led": 3.0},
                        enhance=[dict(kind="REFLECT", intensity=0.6), dict(kind="AO", intensity=0.35)]),
    "Clean Cool": dict(preset="Studio Still", warmth=-0.12, lut="CLEAN", lut_strength=0.5, highlights=1.04),
    "Moody": dict(preset="Studio Still", exposure=-0.35, contrast=1.15, shadows=0.9,
                  lights={"key": 0.7, "fill": 0.4, "bounce": 0.4, "world": 0.4, "rim": 1.4}),
}
DEFAULT = ["Studio", "Rim Drama", "Product Pop", "Clean Cool"]
REPO = os.environ.get("RENDER_FINISH_SRC") or os.path.normpath(
    os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))  # <repo>/skills/blender-studio/scripts/studio


def load_addon():
    """Make bpy.ops.render_finish available. Returns where it came from."""
    if hasattr(bpy.types.Scene, "render_finish"):
        return "already loaded"
    import addon_utils
    for mod in addon_utils.modules():
        if mod.__name__.endswith("render_finish"):
            addon_utils.enable(mod.__name__, default_set=False)
            if hasattr(bpy.types.Scene, "render_finish"):
                return mod.__name__
    for root in (REPO,):
        if os.path.isdir(os.path.join(root, "render_finish")):
            sys.path.insert(0, root)
            import render_finish
            render_finish.register()
            return root
    raise RuntimeError("Render Finish not found: install dist/render_finish-*.zip or set RENDER_FINISH_SRC")


def _rf(sub):
    """A submodule of the loaded add-on, whether it came in as an extension (bl_ext.*) or from source."""
    import importlib
    for name in list(sys.modules):
        if name == "render_finish" or name.endswith(".render_finish"):
            return importlib.import_module(f"{name}.{sub}")
    load_addon()
    return _rf(sub)


def capture(scene=None, camera=None, percentage=100):
    """Render the passes once (the slow step). Returns the EXR path."""
    scene = scene or bpy.context.scene
    if camera:
        scene.camera = bpy.data.objects[camera]
    scene.render_finish.capture_percentage = percentage
    bpy.ops.render_finish.capture()
    return scene.render_finish.capture_path


def _match(group, word):
    g = group.lower()
    return word in g or (word == "fill" and "bounce" in g)


def make_looks(names=None, scene=None, replace=True):
    """Build the named Looks from LOOKS on the current capture."""
    graph, presets = _rf("graph"), _rf("presets")
    suspended = _rf("props").suspended
    scene = scene or bpy.context.scene
    st = scene.render_finish
    if replace:
        with suspended():
            st.looks.clear()
    for name in names or DEFAULT:
        r = dict(LOOKS[name])
        with suspended():
            lk = st.looks.add(); lk.name = name
        graph.sync_lightmix(scene)
        presets.apply_dict_to_look(lk, presets.builtin(r.pop("preset", "Neutral")))
        with suspended():
            s = lk.settings
            for word, k in r.pop("lights", {}).items():
                for item in s.lightmix:
                    if _match(item.name, word):
                        item.strength = k
            for e in r.pop("enhance", []):
                layer = s.enhance.add()
                for key, val in e.items():
                    setattr(layer, key, val)
            for key, val in r.items():
                setattr(s, key, val)
    st.last_look = -1
    st.active_look = 0
    graph.rebuild(scene)
    return [l.name for l in st.looks]


def export(folder, fmt="PNG", scene=None):
    """Write every ticked Look to folder/<Look>/. Compositor only, seconds per Look."""
    scene = scene or bpy.context.scene
    scene.render_finish.export_dir = folder
    scene.render_finish.export_format = fmt
    bpy.ops.render_finish.export()
    return folder
