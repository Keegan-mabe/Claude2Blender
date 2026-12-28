"""film_render.py - resumable frame renderer for long headless renders (Blender 5.x, Cycles GPU).

Proven on a 697-frame 4K product film (about 1 minute a frame, 12 hours total): it can be stopped and restarted,
and finished frames are skipped.

  blender -b scene.blend --python film_render.py            (settings come from environment variables)

Environment variables (all optional):
  RANGE="0-96"      frame range, inclusive;  STEP=2 renders every second frame
  FRAMES="0,40,80"  explicit frames (overrides RANGE), good for storyboard stills
  RES=3840          output width in pixels (height from ASPECT, default 16:9)
  ASPECT="16:9"     "W:H"
  S=128             Cycles samples
  OUT=<folder>      where frames are written, as f0000.png, f0001.png, ... (default: <blend folder>/render_frames)
  MB=1              motion blur on (0 = off)
  SKIP=1            skip frames that already exist (0 = overwrite)
  EXPO=             view-transform exposure in EV, only applied when set (e.g. -2.7 for a very bright scene)
  ENGINE=           CYCLES (default) or BLENDER_EEVEE

Prints "FRAME n" after each frame and "RENDER DONE" at the end, so a launcher or a log tail can see progress.
Run it detached for long renders (PowerShell: Start-Process cmd -ArgumentList '/c', 'render.bat'); the PC must not sleep.
"""
import os
import bpy

sc = bpy.context.scene
env = os.environ

sc.render.engine = env.get("ENGINE", "CYCLES")
if sc.render.engine == "CYCLES":
    sc.cycles.samples = int(env.get("S", sc.cycles.samples))
    sc.cycles.use_denoising = True
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
                gpus = [d for d in prefs.devices if d.type == kind]
                if gpus:
                    for d in prefs.devices:
                        d.use = d.type == kind
                    sc.cycles.device = "GPU"
                    print("GPU", kind, [d.name for d in gpus], flush=True)
                    break
            except Exception:
                continue
    except Exception as exc:  # no Cycles add-on prefs: fall back to whatever the file says
        print("GPU setup skipped:", exc)

w = int(env.get("RES", sc.render.resolution_x))
aw, ah = (int(x) for x in env.get("ASPECT", "16:9").split(":"))
sc.render.resolution_x, sc.render.resolution_y = w, w * ah // aw
sc.render.resolution_percentage = 100
sc.render.use_motion_blur = env.get("MB", "1") == "1"
sc.render.use_persistent_data = False
sc.render.image_settings.file_format = "PNG"
if env.get("EXPO"):
    sc.view_settings.exposure = float(env["EXPO"])

out = env.get("OUT") or os.path.join(os.path.dirname(bpy.data.filepath) or ".", "render_frames")
os.makedirs(out, exist_ok=True)

if env.get("FRAMES"):
    frames = [int(x) for x in env["FRAMES"].split(",")]
else:
    a, b = env.get("RANGE", f"{sc.frame_start}-{sc.frame_end}").split("-")
    frames = list(range(int(a), int(b) + 1, int(env.get("STEP", "1"))))

for f in frames:
    path = os.path.join(out, f"f{f:04d}.png")
    if os.path.exists(path) and env.get("SKIP", "1") == "1":
        continue
    sc.frame_set(f)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("FRAME", f, flush=True)
print("RENDER DONE", flush=True)
