"""Render Finish frames for the promo, from ONE capture, compositor only.
python3 rf_frames.py -- <blend with capture> <out_dir> <job> [pct]
jobs: looks | moves[:id,...] | compare | presets
"""
import bpy, sys, os, json, time
sys.path.insert(0, '/root/rf083'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0]); OUT = argv[1]; JOB = argv[2]
pct = int(argv[3]) if len(argv) > 3 else 100
import render_finish; render_finish.register()
from render_finish import graph, ops
import timeline as T
sc = bpy.context.scene; st = sc.render_finish
if sc.render_finish.capture_path and not st.looks:
    pass
ops.load_capture(sc, st.capture_path)
os.makedirs(OUT, exist_ok=True)
if pct != 100:
    _cs = ops.capture_size
    ops.capture_size = lambda scene: tuple(max(1, v * pct // 100) for v in _cs(scene))

def ensure_layer():
    s = graph.settings(sc)
    if not len(s.enhance):
        lay = s.enhance.add()
        for k, v in T.ENHANCE_LAYER.items(): setattr(lay, k, v)
        graph.rebuild(sc)

def look(vals):
    T.reset(sc, graph); ensure_layer(); T.apply(sc, vals, graph); graph.rebuild(sc)

def shot(path):
    t = time.time(); ops.finish_render(sc, path, "PNG"); print("F", os.path.basename(path), round(time.time() - t, 2), flush=True)

ensure_layer()
if JOB == "looks":
    for name, vals in T.LOOKS:
        look(vals); shot(os.path.join(OUT, "look_" + name.replace(" ", "_")))
elif JOB.startswith("moves"):
    ids = JOB.split(":")[1].split(",") if ":" in JOB else None
    every = int(os.environ.get("EVERY", "1"))
    for m in T.MOVES:
        if ids and m["id"] not in ids or m["path"].startswith("st."): continue
        look(m["base"])
        for i in range(0, m["frames"], every):
            T.apply(sc, T.state_at(m, i), graph)
            if m["path"].endswith(("enabled", "lut", "denoise")): graph.rebuild(sc)
            shot(os.path.join(OUT, m["id"], f"{i:03d}"))
elif JOB == "presets":
    from render_finish import presets as P
    for k, pname in enumerate(T.PRESETS):
        look(T.DUSK)
        P.apply_dict_to_look(graph.ensure_look(sc), P.load_preset("BUILTIN:" + pname))
        graph.rebuild(sc)
        shot(os.path.join(OUT, "presets", pname.replace(" ", "_")))
elif JOB == "compare":
    every = int(os.environ.get("EVERY", "1"))
    look(T.CAPTURE)
    ops.take_snapshot(sc)                 # Snapshot of the raw capture
    look(T.DUSK)
    st.compare = True
    m = next(x for x in T.MOVES if x["id"] == "wipe")
    graph.rebuild(sc)
    for i in range(0, m["frames"], every):
        st.compare_pos = T.state_at(m, i)["st.compare_pos"]
        graph.set_values(sc)
        shot(os.path.join(OUT, "wipe", f"{i:03d}"))
