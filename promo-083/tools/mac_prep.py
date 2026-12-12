"""Mac, background: capture the hero scene with Render Finish and set up the four Looks.

blender -b --factory-startup <hero.blend> --python mac_prep.py -- <repo_with_render_finish> <out.blend> [samples]
"""
import os
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
REPO, OUT = argv[0], argv[1]
SPP = int(argv[2]) if len(argv) > 2 else 64
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_finish  # noqa: E402
render_finish.register()
from render_finish import graph  # noqa: E402
import timeline as T  # noqa: E402

sc = bpy.context.scene
sc.cycles.samples = SPP
try:  # GPU when there is one (Metal on Apple Silicon)
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    sc.cycles.device = "GPU"
except Exception as e:  # noqa: BLE001
    print("GPU setup skipped:", e)

bpy.ops.wm.save_as_mainfile(filepath=OUT)  # capture goes to //finish/ next to OUT
bpy.ops.render_finish.capture()
st = sc.render_finish
print("CAPTURE", st.capture_path, st.capture_res, st.lightgroups)


def layer():
    s = graph.settings(sc)
    if not len(s.enhance):
        lay = s.enhance.add()
        for k, v in T.ENHANCE_LAYER.items():
            setattr(lay, k, v)


st.looks[0].name = "Capture"
layer()
graph.rebuild(sc)
for name, vals in T.LOOKS[1:]:
    bpy.ops.render_finish.look_add()
    graph.active_look(sc).name = name
    T.reset(sc, graph)
    layer()
    T.apply(sc, vals, graph)
    graph.rebuild(sc)
st.active_look = 1
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("PREP_DONE", OUT, [lk.name for lk in st.looks])
