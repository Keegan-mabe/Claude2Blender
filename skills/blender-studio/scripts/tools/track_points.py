"""Follow 3D points through the animation so callouts.py can pin leader lines to real parts.

    blender -b film_copy.blend --python track_points.py -- callouts.json
Reads callouts.json (see animation/callouts-and-type/callouts.md), writes <same name>.tracks.json beside it.
"""
import json
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

spec_path = sys.argv[sys.argv.index("--") + 1]
spec = json.load(open(spec_path, encoding="utf-8"))
sc = bpy.context.scene
end = spec.get("end", sc.frame_end)
tracks = [[] for _ in spec["callouts"]]
objects = [bpy.data.objects[c["object"]] for c in spec["callouts"]]
for f in range(0, end + 1):
    sc.frame_set(f)
    for k, (c, o) in enumerate(zip(spec["callouts"], objects)):
        v = world_to_camera_view(sc, sc.camera, o.matrix_world @ Vector(c.get("offset", (0, 0, 0))))
        tracks[k].append([round(v.x, 5), round(v.y, 5)] if v.z > 0 else None)
out = os.path.splitext(spec_path)[0] + ".tracks.json"
json.dump({"end": end, "fps": sc.render.fps, "tracks": tracks}, open(out, "w", encoding="utf-8"))
for k, c in enumerate(spec["callouts"]):
    window = [p for p in tracks[k][c["start"]:c["end"] + 1] if p]
    off = [p for p in window if not (0 <= p[0] <= 1 and 0 <= p[1] <= 1)]
    print("TRACK", c["title"], "frames", len(window), "off screen", len(off))
print("WROTE", out)
