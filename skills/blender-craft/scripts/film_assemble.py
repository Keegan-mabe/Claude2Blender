"""film_assemble.py - frames -> MP4 (H.264) with optional captions and a fade, using Blender's own sequencer.
No ffmpeg install needed. Blender 5.x (uses sequence_editor.strips, falls back to .sequences on 4.x).

  blender -b --factory-startup --python film_assemble.py

Environment variables:
  SRC=<folder>       frames named f0000.png ... (any digits after the leading "f"; gaps are not allowed)
  OUTFILE=<mp4>      output file (default: <SRC>/../film.mp4)
  RES=3840           output width (height 16:9);  FPS=24
  STEP=1             use 2 to assemble a quick preview from every second frame (frames are then halved in time)
  CRF=HIGH           constant-rate-factor preset: LOSSLESS, PERC_LOSSLESS, HIGH, MEDIUM, LOW
  CAPTIONS=<json>    optional list of captions: [{"text":"Six degrees of freedom.","start":284,"end":336,
                     "y":0.14,"x":0.5,"size":0.06,"fade_in":10,"fade_out":10,"opacity":1.0}]
                     start/end are frame numbers at FPS; y and x are 0-1 screen fractions; size is a fraction of height
  FONT=<ttf>         caption font (default: Segoe UI Semibold on Windows, Arial Bold on macOS, DejaVu Sans Bold on Linux)
  FADE_OUT=0         frames of fade to black at the end (0 = none)
  IMAGE=<png>        optional overlay (e.g. a white wordmark) with IMAGE_START, IMAGE_END, IMAGE_SCALE (fraction of
                     width, default 0.44) and IMAGE_Y (fraction of height from the centre, default 0.26)
Prints "ASSEMBLED <file>" at the end. Captions are text strips, so the picture frames stay clean for other uses.
"""
import json
import os
import bpy

env = os.environ
SRC = env["SRC"]
OUTFILE = env.get("OUTFILE") or os.path.join(os.path.dirname(SRC.rstrip("\\/")), "film.mp4")
W = int(env.get("RES", "1920")); H = W * 9 // 16
FPS = int(env.get("FPS", "24")); STEP = int(env.get("STEP", "1"))
q = lambda f: f // STEP

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS // STEP
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"   # frames are already display-referred
se = sc.sequence_editor_create()
strips = se.strips if hasattr(se, "strips") else se.sequences

files = sorted(f for f in os.listdir(SRC) if f.startswith("f") and f.lower().endswith(".png"))
first = q(int(os.path.splitext(files[0])[0][1:]))
img = strips.new_image("film", os.path.join(SRC, files[0]), channel=1, frame_start=first)
for f in files[1:]:
    img.elements.append(f)
sc.frame_start = first; sc.frame_end = first + len(files) - 1

_FONTS = (r"C:\Windows\Fonts\seguisb.ttf",                                  # Windows
          "/System/Library/Fonts/Supplemental/Arial Bold.ttf",              # macOS
          "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")           # Linux
font_path = env.get("FONT") or next((f for f in _FONTS if os.path.exists(f)), "")
font = bpy.data.fonts.load(font_path) if os.path.exists(font_path) else None


def fade(strip, a, b, fin, fout, top):
    for f, v in ((a, 0.0), (a + max(1, fin // STEP), top), (b - max(1, fout // STEP), top), (b, 0.0)):
        strip.blend_alpha = v
        strip.keyframe_insert("blend_alpha", frame=f)


def new_effect(name, kind, channel, a, b):
    if "length" in strips.new_effect.__doc__:
        return strips.new_effect(name, kind, channel=channel, frame_start=a, length=b - a)
    return strips.new_effect(name, kind, channel=channel, frame_start=a, frame_end=b)


for i, c in enumerate(json.load(open(env["CAPTIONS"], encoding="utf8")) if env.get("CAPTIONS") else []):
    a, b = q(c["start"]), q(c["end"])
    t = new_effect(f"cap{i}", "TEXT", 3 + (i % 3), a, b)
    t.text = c["text"]; t.font_size = c.get("size", 0.06) * H
    if font:
        t.font = font
    t.location = (c.get("x", 0.5), c.get("y", 0.14)); t.color = (1, 1, 1, 1)
    t.use_shadow = True; t.shadow_color = (0, 0, 0, 0.55)
    for attr in ("anchor_x", "align_x", "anchor_y", "align_y"):
        try:
            setattr(t, attr, "CENTER")
        except Exception:
            pass
    t.blend_type = "ALPHA_OVER"
    fade(t, a, b, c.get("fade_in", 10), c.get("fade_out", 10), c.get("opacity", 1.0))

if env.get("IMAGE"):
    a, b = q(int(env["IMAGE_START"])), q(int(env["IMAGE_END"]))
    wm = strips.new_image("overlay", env["IMAGE"], channel=8, frame_start=a)
    wm.frame_final_duration = b - a; wm.blend_type = "ALPHA_OVER"
    el = wm.elements[0]; iw = el.orig_width or 2000
    wm.transform.scale_x = wm.transform.scale_y = (W * float(env.get("IMAGE_SCALE", "0.44"))) / iw
    wm.transform.offset_y = H * float(env.get("IMAGE_Y", "0.26"))
    fade(wm, a, b, 16, 6, 1.0)

fo = int(env.get("FADE_OUT", "0"))
if fo:
    end = sc.frame_end
    blk = new_effect("fadeout", "COLOR", 9, end - q(fo), end + 1)
    blk.color = (0, 0, 0); blk.blend_type = "ALPHA_OVER"
    for f, v in ((end - q(fo), 0.0), (end, 1.0)):
        blk.blend_alpha = v
        blk.keyframe_insert("blend_alpha", frame=f)

r = sc.render
try:
    r.image_settings.media_type = "VIDEO"   # Blender 5.x
except Exception:
    pass
r.image_settings.file_format = "FFMPEG"; r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"
r.ffmpeg.constant_rate_factor = env.get("CRF", "HIGH"); r.ffmpeg.ffmpeg_preset = "GOOD"; r.ffmpeg.audio_codec = "NONE"
r.filepath = OUTFILE; r.use_file_extension = False
bpy.ops.render.render(animation=True)
print("ASSEMBLED", OUTFILE)
