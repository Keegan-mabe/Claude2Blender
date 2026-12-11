"""Resumable animation render: one PNG per frame, keeps the scene's own look and settings.

    blender -b film_copy.blend --python render_frames.py
env: OUT (required), RES (width; height follows the scene's aspect), RANGE="0-1866", FRAMES="10,200,900",
     STEP, SKIP=1 (keep finished frames), SLICE="i/n" (for several machines), S (samples; unset keeps the scene's)
GPU only: stops with an error when there is no GPU. Frame times print as "FRAME <n> <seconds>".
"""
import os
import sys
import time

import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from studio import render  # noqa: E402

env = os.environ
sc = bpy.context.scene
out = env.get("OUT")
if not out:
    raise SystemExit("Set OUT to the frames folder")
os.makedirs(out, exist_ok=True)
width = int(env.get("RES", sc.render.resolution_x))
height = int(round(width * sc.render.resolution_y / sc.render.resolution_x / 2)) * 2
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = width, height, 100
if env.get("S"):
    sc.cycles.samples = int(env["S"])
print("DEVICE", render.gpu_only(), flush=True)
if env.get("FRAMES"):
    frames = [int(x) for x in env["FRAMES"].split(",")]
else:
    a, b = env.get("RANGE", f"{sc.frame_start}-{sc.frame_end}").split("-")
    frames = list(range(int(a), int(b) + 1, int(env.get("STEP", "1"))))
if env.get("SLICE"):
    i, n = (int(x) for x in env["SLICE"].split("/"))
    frames = [f for k, f in enumerate(frames) if k % n == i]
print("FRAMES TOTAL", len(frames), "at", width, "x", height, "samples", sc.cycles.samples, flush=True)
for f in frames:
    path = os.path.join(out, f"f{f:04d}.png")
    if os.path.exists(path) and env.get("SKIP", "1") == "1":
        continue
    sc.frame_set(f)
    seconds = render.still(path, skip=False)
    print("FRAME", f, seconds, flush=True)
print("RENDER DONE")
