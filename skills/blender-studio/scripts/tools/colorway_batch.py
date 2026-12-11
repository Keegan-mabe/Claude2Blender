"""Every camera x every colour, resumable. Same framing and light, only the shell colour changes.

    blender -b scene_copy.blend --python colorway_batch.py -- job.json

job.json:
{
  "out": "C:/path/out",
  "product_root": "DEVICE_CTRL",
  "shell_material": "AX_WhiteABS",
  "colours": {"white": null, "blue": "#3080E0", "marigold": "#F7C72E", "charcoal": "#38373E"},
  "cameras": ["A01_hero", "A02_front"],
  "long_side": 3840,
  "preset": "final",
  "dark_colours": ["charcoal"],
  "name": "{camera}_{colour}"
}
Cameras named *portrait* render 9:16, others 16:9, unless "sizes": {"camera": [w, h]} says otherwise.
Dark colours get the rim lamps x1.6 and +0.25 EV so the form still reads (lamps with "Rim" in the name).
Set the env var CHECK=1 for a fast 960 px preview pass into <out>/check.
"""
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from studio import product, render  # noqa: E402

job = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
check = os.environ.get("CHECK") == "1"
out = os.path.join(job["out"], "check") if check else job["out"]
long_side = 960 if check else job.get("long_side", 3840)
render.settings("preview" if check else job.get("preset", "final"))
sc = bpy.context.scene
root = bpy.data.objects[job["product_root"]]
base_exposure = sc.view_settings.exposure
rims = [o for o in bpy.data.objects if o.type == "LIGHT" and "Rim" in o.name]
rim_energy = {o: o.data.energy for o in rims}
for colour, hex_code in job["colours"].items():
    dark = colour in job.get("dark_colours", [])
    product.recolor(root, job["shell_material"], hex_code, colour)
    for o in rims:
        o.data.energy = rim_energy[o] * (1.6 if dark else 1.0)
    sc.view_settings.exposure = base_exposure + (0.25 if dark else 0.0)
    for name in job["cameras"]:
        w, h = job.get("sizes", {}).get(name) or ((9, 16) if "portrait" in name else (16, 9))
        scale = long_side / max(w, h)
        size = (round(w * scale), round(h * scale))
        render.still(os.path.join(out, job.get("name", "{camera}_{colour}").format(camera=name, colour=colour)),
                     camera=bpy.data.objects[name], size=size)
print("BATCH DONE", out)
