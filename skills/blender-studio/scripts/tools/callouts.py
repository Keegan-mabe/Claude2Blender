"""Composite the approved callout style over rendered frames and encode.

Style: underlined key phrase, the line continues to the part and ends in a round dot, small line under it.

    blender -b --factory-startup --python callouts.py -- callouts.json <frames_dir> <out.mp4> [width] [still_frame]
Frames are f0000.png, f0001.png ... Needs callouts.tracks.json from track_points.py.
With still_frame, writes one PNG at <out> instead of a video: check that first.
"""
import json
import math
import os
import sys

import bpy

args = sys.argv[sys.argv.index("--") + 1:]
spec_path, src, outfile = args[0], os.path.abspath(args[1]), os.path.abspath(args[2])
W = int(args[3]) if len(args) > 3 else 1280
still = int(args[4]) if len(args) > 4 else None
H = W * 9 // 16
spec = json.load(open(spec_path, encoding="utf-8"))
data = json.load(open(os.path.splitext(spec_path)[0] + ".tracks.json", encoding="utf-8"))
END, TRACKS = data["end"], data["tracks"]
U = H / 720.0  # all sizes are written for a 720p frame

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = data.get("fps", 24)
sc.frame_start, sc.frame_end = 0, END
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
editor = sc.sequence_editor_create()
strips = editor.strips

files = sorted(f for f in os.listdir(src) if f.startswith("f") and f.endswith(".png") and f[1:5].isdigit())
if still is not None:
    film = strips.new_image("film", os.path.join(src, f"f{still:04d}.png"), channel=1, frame_start=0)
    film.frame_final_duration = END + 1
else:
    film = strips.new_image("film", os.path.join(src, files[0]), channel=1, frame_start=int(files[0][1:5]))
    for f in files[1:]:
        film.elements.append(f)
first = bpy.data.images.load(os.path.join(src, files[0] if still is None else f"f{still:04d}.png"))
film.transform.scale_x = film.transform.scale_y = W / (first.size[0] or W)

font_paths = {k: spec.get(k) for k in ("font_title", "font_body")}
fonts = {k: bpy.data.fonts.load(v) if v else None for k, v in font_paths.items()}


def text_width(s, size, key):
    if font_paths[key]:
        import blf
        fid = blf.load(font_paths[key])
        blf.size(fid, size)
        return blf.dimensions(fid, s)[0]
    return 0.6 * size * len(s)  # Blender's fallback text font is monospaced


channel = [10]


def effect(name, kind, a, b):
    channel[0] += 1
    return strips.new_effect(name, kind, channel=channel[0], frame_start=a, length=max(1, b - a))


def fade(strip, a, b, fade_in=10, fade_out=10, top=1.0):
    for f, v in ((a, 0.0), (a + fade_in, top), (b - fade_out, top), (b, 0.0)):
        strip.blend_alpha = v
        strip.keyframe_insert("blend_alpha", frame=f)


def text(s, a, b, x, y, size, key="font_body", top=1.0):
    t = effect(s[:20] or "text", "TEXT", a, b)
    t.text = s
    t.font_size = size
    if fonts[key]:
        t.font = fonts[key]
    t.location = (x / W, y / H)
    t.color = (1, 1, 1, 1)
    t.use_shadow = True
    t.shadow_color = (0, 0, 0, 0.6)
    t.anchor_x, t.anchor_y, t.alignment_x = "LEFT", "CENTER", "LEFT"
    t.blend_type = "ALPHA_OVER"
    fade(t, a, b, top=top)


def line(a, b, points, thick):
    s = effect("line", "COLOR", a, b)
    s.color = (1, 1, 1)
    s.blend_type = "ALPHA_OVER"
    tr = s.transform
    for f in range(a, b + 1):
        (x0, y0), (x1, y1) = points(f)
        tr.scale_x = max(0.5, math.hypot(x1 - x0, y1 - y0)) / W
        tr.scale_y = thick / H
        tr.rotation = math.atan2(y1 - y0, x1 - x0)
        tr.offset_x, tr.offset_y = (x0 + x1) / 2 - W / 2, (y0 + y1) / 2 - H / 2
        for p in ("scale_x", "scale_y", "rotation", "offset_x", "offset_y"):
            tr.keyframe_insert(p, frame=f)
    fade(s, a, b, 1, 10)


DOT = os.path.join(os.path.dirname(os.path.abspath(spec_path)), "_callout_dot.png")
if not os.path.exists(DOT):
    import numpy as np
    n = 128
    yy, xx = np.mgrid[0:n, 0:n]
    alpha = np.clip((n / 2 - 2 - np.hypot(xx - (n - 1) / 2, yy - (n - 1) / 2)) / 2.0, 0, 1)
    px = np.ones((n, n, 4), np.float32)
    px[..., 3] = alpha
    im = bpy.data.images.new("dot", n, n, alpha=True)
    im.pixels.foreach_set(px.ravel())
    im.filepath_raw, im.file_format = DOT, "PNG"
    im.save()


def dot(a, b, point):
    s = strips.new_image("dot", DOT, channel=9, frame_start=a)
    s.frame_final_duration = max(1, b - a)
    s.blend_type = "ALPHA_OVER"
    tr = s.transform
    tr.scale_x = tr.scale_y = 11 * U / 128.0
    for f in range(a, b + 1):
        x, y = point(f)
        tr.offset_x, tr.offset_y = x - W / 2, y - H / 2
        tr.keyframe_insert("offset_x", frame=f)
        tr.keyframe_insert("offset_y", frame=f)
    fade(s, a, b, 4, 10)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def tracker(k):
    last = [(0.5 * W, 0.5 * H)]

    def point(f):
        p = TRACKS[k][min(f, END)]
        if p:
            last[0] = (min(max(p[0], 0.03), 0.97) * W, min(max(p[1], 0.03), 0.97) * H)
        return last[0]

    return point


for k, c in enumerate(spec["callouts"]):
    a, b = c["start"], c["end"]
    if still is not None and not a <= still <= b:
        continue
    size, sub_size = c.get("size", 40) * U, 22 * U
    width = max(text_width(c["title"], size, "font_title"), text_width(c.get("sub", ""), sub_size, "font_body"))
    x = min(max(c["anchor"][0] * W - (width if c.get("align") == "right" else 0), 0.035 * W), 0.965 * W - width)
    y = c["anchor"][1] * H
    underline = y - 30 * U * c.get("size", 40) / 40
    right = c.get("side", "right") == "right"  # which end of the underline the leader joins
    elbow = (x + width + 10 * U, underline) if right else (x - 10 * U, underline)
    far = x if right else x + width
    point = tracker(k)
    line(a, b, lambda f, p=point, e=elbow, a=a: (p(f), (p(f)[0] + (e[0] - p(f)[0]) * ease((f - a) / 9), p(f)[1] + (e[1] - p(f)[1]) * ease((f - a) / 9))), 2 * U)
    line(a + 7, b, lambda f, e=elbow, far=far, u=underline, a=a: (e, (e[0] + (far - e[0]) * ease((f - a - 7) / 9), u)), 2 * U)
    dot(a, b, point)
    text(c["title"], a + 10, b, x, y, size, "font_title")
    if c.get("sub"):
        text(c["sub"], a + 14, b, x, underline - 26 * U, sub_size, top=0.92)
    seconds = (b - a - 19) / sc.render.fps
    if seconds < 2.0:
        print("SHORT", c["title"], "fully readable for only", round(seconds, 1), "s: give it 1-2 s more")

r = sc.render
if still is not None:
    r.image_settings.file_format = "PNG"
    r.filepath = outfile
    sc.frame_set(still)
    bpy.ops.render.render(write_still=True)
    print("STILL", outfile)
else:
    r.image_settings.media_type = "VIDEO"
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format, r.ffmpeg.codec = "MPEG4", "H264"
    r.ffmpeg.constant_rate_factor, r.ffmpeg.ffmpeg_preset = "HIGH", "GOOD"
    r.ffmpeg.audio_codec = "NONE"
    r.filepath = outfile
    r.use_file_extension = False
    bpy.ops.render.render(animation=True)
    print("ASSEMBLED", outfile)
