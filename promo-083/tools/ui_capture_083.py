"""Mac, GUI: screenshot the real Render Finish sidebar at every step of every edit.

"/Applications/Blender 5.0.app/Contents/MacOS/Blender" --factory-startup <prepped.blend> \
    --python ui_capture_083.py -- <repo_with_render_finish> <out_dir>

Writes <out_dir>/<seq>/<step>.png (the sidebar region only, native Retina pixels) and
<out_dir>/log.json. Quits Blender when done. Takes about 10 minutes.
"""
import json
import os
import sys
import traceback

import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
REPO, OUT = argv[0], argv[1]
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_finish  # noqa: E402
render_finish.register()
from render_finish import graph, ui as rfui, ops as rfops  # noqa: E402
import timeline as T  # noqa: E402

os.makedirs(OUT, exist_ok=True)
pf = bpy.context.preferences
pf.view.ui_scale = 1.35
pf.view.show_splash = False
pf.view.show_tooltips = False
LOG = {"steps": [], "blender": bpy.app.version_string}
sc = bpy.context.scene
st = sc.render_finish
WAIT = 0.18  # seconds for a redraw after each change
STEP = 0.12  # seconds between the grabs that must agree


def win():
    return bpy.context.window_manager.windows[0]


def area():
    return max(win().screen.areas, key=lambda a: a.width * a.height)


def region(kind):
    return next(r for r in area().regions if r.type == kind)


_ORIG = [p for p in rfui._panels if "_image_editor_" in p.bl_idname]
_live = list(_ORIG)
_gen = [0]


def open_only(keys):
    """Re-register the Image Editor panels so only `keys` start open.
    Blender keeps a panel's open/closed state per bl_idname, so re-registering under the
    same idname did not close anything; each call registers copies under fresh idnames
    (same label, draw and order) so DEFAULT_CLOSED takes effect."""
    for p in reversed(_live):
        bpy.utils.unregister_class(p)
    _gen[0] += 1
    suf = f"_c{_gen[0]}"
    _live.clear()
    for p in _ORIG:
        key = p.bl_idname.rsplit("_", 1)[1].upper()
        ns = {"bl_idname": p.bl_idname + suf,
              "bl_options": set() if key in keys or key == "MAIN" else {"DEFAULT_CLOSED"}}
        if getattr(p, "bl_parent_id", ""):
            ns["bl_parent_id"] = p.bl_parent_id + suf
        c = type(p.__name__ + suf, (p,), ns)
        bpy.utils.register_class(c)
        _live.append(c)
    area().tag_redraw()


def scroll_top():
    with bpy.context.temp_override(window=win(), screen=win().screen, area=area(), region=region("UI")):
        for _ in range(30):
            bpy.ops.view2d.scroll_up(deltay=60)


import numpy as np  # noqa: E402


_n = [0]


def grab():
    """Screenshot the area once and return the sidebar crop (float RGBA, bottom-up) and its geometry."""
    # A new file name every time: re-loading the same path returned Blender's cached pixels,
    # so every grab (and every saved frame) was the very first screenshot.
    _n[0] += 1
    full = os.path.join(OUT, f"_grab_{_n[0]:05d}.png")
    a = area()
    with bpy.context.temp_override(window=win(), screen=win().screen, area=a):
        bpy.ops.screen.screenshot_area(filepath=full)
    u = region("UI")
    img = bpy.data.images.load(full)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    sx, sy = w / a.width, h / a.height  # screenshot pixels per region pixel
    x0, y0 = int((u.x - a.x) * sx), int((u.y - a.y) * sy)
    crop = px[y0:y0 + int(u.height * sy), x0:x0 + int(u.width * sx)].copy()
    bpy.data.images.remove(img)
    os.remove(full)
    geo = dict(ui=[u.x - a.x, u.y - a.y, u.width, u.height], area=[a.width, a.height], scale=[sx, sy])
    return crop, geo


PREV = {}


def shot(seq, i, extra=None):
    """Generator: redraw and grab until two grabs in a row are identical, then save that one.
    The first grab after a change can still show the previous state (or a panel mid-slide),
    which gave a one-frame lag, repeated frames and a layout jump in the first capture."""
    last = None
    for tries in range(1, 9):
        redraw()
        yield STEP
        # No redraw right here: a redraw immediately before screenshot_area made every
        # grab return the same stale frame on the Mac (the tick in between is needed).
        crop, geo = grab()
        if last is not None and crop.shape == last.shape and np.array_equal(crop, last):
            break
        last = crop
    d = os.path.join(OUT, seq)
    os.makedirs(d, exist_ok=True)
    out = bpy.data.images.new("crop", crop.shape[1], crop.shape[0], alpha=False)
    out.pixels.foreach_set(crop.ravel())
    out.filepath_raw = os.path.join(d, f"{i:03d}.png")
    out.file_format = "PNG"
    out.save()
    bpy.data.images.remove(out)
    same = seq in PREV and PREV[seq].shape == crop.shape and np.array_equal(PREV[seq], crop)
    PREV[seq] = crop
    LOG["steps"].append(dict(seq=seq, i=i, tries=tries, same_as_prev=bool(same), **geo, **(extra or {})))


def redraw():
    """Redraw the window now. Driven from a timer the window was not redrawn on its own,
    so screenshots repeated a stale frame. Tested on the Mac: only DRAW / DRAW_WIN refresh
    what screenshot_area reads; tag_redraw and DRAW_WIN_SWAP do not (SWAP right before a
    screenshot even gave a 1x1 image)."""
    with bpy.context.temp_override(window=win(), screen=win().screen, area=area()):
        bpy.ops.wm.redraw_timer(type="DRAW_WIN", iterations=1)


def settle():
    area().tag_redraw()
    redraw()
    return WAIT


def seq():
    yield 1.5
    with bpy.context.temp_override(window=win(), screen=win().screen, area=area()):
        area().type = "IMAGE_EDITOR"
    yield 0.5
    with bpy.context.temp_override(window=win(), screen=win().screen, area=area()):
        bpy.ops.screen.screen_full_area(use_hide_panels=False)
    redraw()
    yield 1.0
    sp = area().spaces.active
    sp.show_region_ui = True
    sp.show_region_toolbar = False
    v = bpy.data.images.get("Viewer Node")
    if v:
        sp.image = v
    yield 0.5
    region("UI").active_panel_category = "Finish"
    redraw()
    yield 1.0

    # 1. Overview: the main panel with Looks and LightMix open, raw capture values.
    st.active_look = 1
    T.reset(sc, graph)
    T.apply(sc, T.MOVES[0]["base"], graph)
    open_only({"LOOKS", "LIGHTMIX"})
    scroll_top()
    redraw()
    yield 1.0
    yield from shot("overview", 0)

    # 2. Every edit, one screenshot per video frame.
    panels = {}
    for m in T.MOVES:
        panels.setdefault(m["panel"], []).append(m)
    for m in T.MOVES:
        if m["path"].startswith("st."):
            continue
        open_only({m["panel"]})
        scroll_top()
        T.reset(sc, graph)
        T.apply(sc, m["base"], graph)
        graph.rebuild(sc)
        redraw()
        yield 1.5  # let the panels finish sliding open before the first frame
        for i in range(m["frames"]):
            T.apply(sc, T.state_at(m, i), graph)
            yield settle()
            yield from shot(m["id"], i, {"value": repr(T.state_at(m, i)[m["path"]])})

    # 3. Looks: pick each saved Look in turn (list only, then with LightMix open so the
    #    sliders visibly change with the Look).
    for name, keys in (("looks", {"LOOKS"}), ("looks_lm", {"LOOKS", "LIGHTMIX"})):
        open_only(keys)
        scroll_top()
        redraw()
        yield 1.5
        for k in range(len(st.looks)):
            st.active_look = k
            yield settle()
            yield from shot(name, k, {"look": st.looks[k].name})

    # 4. Presets: on the finished edit (Nightfall), pick each built-in preset and Apply it.
    #    Colour Grade stays open under Presets & Export so the new values show.
    for name, keys in (("presets", {"OUTPUT"}), ("presets_grade", {"GRADE", "OUTPUT"})):
        st.active_look = 1
        T.reset(sc, graph)
        T.apply(sc, T.DUSK, graph)
        graph.rebuild(sc)
        open_only(keys)
        scroll_top()
        redraw()
        yield 1.5
        yield from shot(name, 0, {"preset": "(Nightfall)"})
        for k, pname in enumerate(T.PRESETS):
            st.preset = "BUILTIN:" + pname
            yield settle()
            yield from shot(name, 1 + 2 * k, {"preset": pname, "stage": "picked"})
            with bpy.context.temp_override(window=win(), screen=win().screen, area=area()):
                bpy.ops.render_finish.preset_load()
            yield settle()
            yield from shot(name, 2 + 2 * k, {"preset": pname, "stage": "applied"})
    # Back to the saved Nightfall values for the Compare part.
    T.reset(sc, graph)
    T.apply(sc, T.DUSK, graph)
    graph.rebuild(sc)

    # 5. Snapshot of the raw capture, back to Dusk, Compare on, drag Wipe.
    #    Looks panel open again (the presets part left Colour Grade open and Looks closed,
    #    which hid the Compare button and the Wipe slider).
    open_only({"LOOKS"})
    scroll_top()
    st.active_look = 0
    redraw()
    yield 1.5
    yield from shot("compare", 0, {"stage": "capture selected"})
    bpy.ops.render_finish.snapshot()
    redraw()
    yield 0.6
    yield from shot("compare", 1, {"stage": "snapshot taken"})
    st.active_look = 1
    redraw()
    yield 0.6
    yield from shot("compare", 2, {"stage": "dusk selected"})
    m = next(x for x in T.MOVES if x["id"] == "wipe")
    st.compare_pos = m["a"]
    st.compare = True
    redraw()
    yield 0.6
    yield from shot("compare", 3, {"stage": "compare on"})
    for i in range(m["frames"]):
        st.compare_pos = T.state_at(m, i)["st.compare_pos"]
        yield settle()
        yield from shot("wipe", i, {"value": st.compare_pos})
    st.compare = False
    json.dump(LOG, open(os.path.join(OUT, "log.json"), "w"), indent=1)
    print("UI_CAPTURE_DONE", OUT, flush=True)
    yield 0.5
    bpy.ops.wm.quit_blender()


G = seq()


def tick():
    try:
        return next(G)
    except StopIteration:
        return None
    except Exception:  # noqa: BLE001
        traceback.print_exc()
        json.dump(LOG, open(os.path.join(OUT, "log.json"), "w"), indent=1)
        print("UI_CAPTURE_FAILED", flush=True)
        return None


bpy.app.timers.register(tick, first_interval=2.0)
