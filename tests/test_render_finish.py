"""Headless test for the Render Finish add-on.

blender -b --factory-startup --python tests/test_render_finish.py -- <out_dir>
"""
import os
import sys
import time

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.join(HERE, "_rf_out")
os.makedirs(OUT, exist_ok=True)

import render_finish  # noqa: E402
from render_finish import graph, luts, ops, presets  # noqa: E402

render_finish.register()
results = []


def check(name, ok, info=""):
    results.append((name, bool(ok)))
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {info}")


def load(path):
    img = bpy.data.images.load(path)
    img.colorspace_settings.is_data = True  # compare stored values
    a = np.array(img.pixels[:], np.float32).reshape(img.size[1], img.size[0], 4)
    bpy.data.images.remove(img)
    return a[..., :3]


# ------------------------------------------------------------- scene
sc = bpy.context.scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 24
sc.cycles.use_denoising = False
sc.render.resolution_x, sc.render.resolution_y = 480, 270
sc.view_settings.view_transform = "Standard"
bpy.ops.mesh.primitive_plane_add(size=20)
floor = bpy.context.object
floor.name = "Floor"
for name, x, rough, col in (("Hero", -1.2, 0.15, (0.8, 0.2, 0.1)), ("Prop", 1.3, 0.6, (0.2, 0.4, 0.8))):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.9, location=(x, 0, 0.9))
    ob = bpy.context.object
    ob.name = name
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new(name + "Mat")
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*col, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = 0.6 if name == "Hero" else 0.0
    ob.data.materials.append(m)
for name, loc, col, e in (("Key", (-3, -3, 4), (1, .8, .6), 250), ("Rim", (3, 2, 3), (.5, .7, 1), 200)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.color, ld.size = e, col, 1.5
    ob = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (0.9 if loc[1] < 0 else -0.9, 0, 0)
    c = ob.constraints.new("TRACK_TO")
    c.target = bpy.data.objects["Hero"]
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam)
cam.location = (0, -7, 2.2)
c = cam.constraints.new("TRACK_TO")
c.target = floor
sc.camera = cam
if sc.world is None:
    sc.world = bpy.data.worlds.new("World")
sc.world.color = (0.05, 0.05, 0.06)

# ------------------------------------------------------------- capture
t = time.time()
r = bpy.ops.render_finish.capture()
st = sc.render_finish
print("capture", round(time.time() - t, 2), "s", st.capture_path)
check("capture written", r == {"FINISHED"} and os.path.isfile(bpy.path.abspath(st.capture_path)))
check("light groups found", set(st.lightgroups.split(",")) >= {"Key", "Rim", "World"}, st.lightgroups)
check("cryptomatte in capture", "CryptoObject00" in st.passes)
check("tree assigned", sc.compositing_node_group and sc.compositing_node_group.name == graph.TREE)

base_name = os.path.splitext(os.path.basename(st.capture_path))[0]


def render(tag, fmt="PNG"):
    t = time.time()
    p = ops.finish_render(sc, os.path.join(OUT, tag), fmt)
    dt = time.time() - t
    return load(p), dt


s = graph.settings(sc)
neutral, dt = render("00_neutral")
check("compositor-only render is fast", dt < 10, f"{dt:.2f}s")
check("neutral image not black", neutral.mean() > 0.02, f"mean {neutral.mean():.3f}")

# neutral vs straight Combined (no finish) should match
tree = graph.get_tree(sc)
src = tree.nodes["SRC"]
out = next(n for n in tree.nodes if n.bl_idname == "NodeGroupOutput")
tree.links.new(src.outputs["Combined"], out.inputs[0])
raw, _ = render("00_raw")
graph.rebuild(sc)
check("neutral look == raw capture", np.abs(raw - neutral).max() < 0.01, f"max diff {np.abs(raw - neutral).max():.4f}")

# LightMix
s.lightmix["Key"].mute = True
img, _ = render("01_key_muted")
check("muting Key darkens", img.mean() < neutral.mean() * 0.8, f"{img.mean():.3f} vs {neutral.mean():.3f}")
s.lightmix["Key"].mute = False
s.lightmix["Rim"].tint = (1, 0.3, 0.1)
s.lightmix["Rim"].strength = 2.0
img, _ = render("02_rim_orange")
d = img.mean(axis=(0, 1)) - neutral.mean(axis=(0, 1))
check("Rim tint orange shifts red up / blue down", d[0] > 0 and d[2] < 0, str(np.round(d, 3)))
s.lightmix["Rim"].tint = (1, 1, 1)
s.lightmix["Rim"].strength = 1.0

# Enhance: brighten only Hero via Cryptomatte
bpy.ops.object.select_all(action="DESELECT")
bpy.data.objects["Hero"].select_set(True)
bpy.ops.render_finish.enhance_add(kind="LIGHTEN")
layer = s.enhance[0]
check("enhance picks selection", layer.target == "OBJECT" and layer.names == "Hero", layer.names)
layer.intensity = 1.5
img, _ = render("03_hero_brighter")
diff = (img - neutral).mean(axis=2)
changed = diff > 0.02
h, w = changed.shape
left = changed[:, : w // 2].mean()
right = changed[:, w // 2:].mean()
check("only Hero (left) brightened", left > 0.03 and right < left * 0.2, f"left {left:.3f} right {right:.3f}")
layer.invert = True
img, _ = render("04_hero_inverted")
diff = (img - neutral).mean(axis=2) > 0.02
check("inverted mask brightens the rest", diff[:, w // 2:].mean() > diff[:, : w // 2].mean(),
      f"{diff[:, w//2:].mean():.3f}")
layer.invert = False
layer.kind = "REFLECT"
layer.intensity = 1.5
img, _ = render("05_hero_reflect")
check("reflection boost changes Hero", np.abs(img - neutral).max() > 0.02)
layer.kind = "AO"
layer.target = "ALL"
layer.intensity = 1.0
img, _ = render("06_ao")
check("AO darkens", img.mean() < neutral.mean())
bpy.ops.render_finish.enhance_remove(index=0)

# Grade
s.exposure = 1.0
img, _ = render("07_exposure")
check("exposure +1 brightens", img.mean() > neutral.mean() * 1.3)
s.exposure = 0.0
s.warmth = 0.8
img, _ = render("08_warm")
m = img.mean(axis=(0, 1))
check("warmth raises red over blue", m[0] - m[2] > neutral.mean(axis=(0, 1))[0] - neutral.mean(axis=(0, 1))[2])
s.warmth = 0
s.gain = (1.5, 1.0, 1.0)
img, _ = render("09_gain_red")
check("red gain lifts red only", img[..., 0].mean() > neutral[..., 0].mean() + 0.01
      and abs(img[..., 2].mean() - neutral[..., 2].mean()) < 0.01)
s.gain = (1, 1, 1)
s.saturation = 0.0
img, _ = render("10_mono")
check("saturation 0 is grey", np.abs(img[..., 0] - img[..., 2]).max() < 0.02)
s.saturation = 1.0

# Curves
node = tree = None
tree = bpy.data.node_groups[graph.TREE]
cn = tree.nodes["CURVES"]
cn.mapping.curves[3].points[1].location = (1.0, 0.6)
cn.mapping.update()
img, _ = render("11_curve")
check("curve darkens", img.mean() < neutral.mean() * 0.9)
look0 = graph.active_look(sc)
graph.store_curve(sc, look0)
check("curve stored in look", "0.6" in look0.curve_json)

# Looks: new look keeps curve; reset curve on new look; switch back restores
bpy.ops.render_finish.look_add()
check("look added", len(st.looks) == 2 and st.active_look == 1)
bpy.ops.render_finish.reset_section(keys="use_curves")
img_b, _ = render("12_look2_nocurve")
check("look 2 curve reset", abs(img_b.mean() - neutral.mean()) < 0.01)
st.active_look = 0
img_a, _ = render("13_look1_curve")
check("look 1 curve restored", img_a.mean() < neutral.mean() * 0.9)
st.active_look = 1
s = graph.settings(sc)

# LUT identity via custom .cube
cube = os.path.join(OUT, "identity.cube")
luts.write_cube(cube, luts.identity_cube(33))
s.lut = "CUSTOM"
s.lut_path = cube
img, _ = render("14_lut_identity")
check("identity LUT ~ no change", np.abs(img - neutral).mean() < 0.01,
      f"mean {np.abs(img - neutral).mean():.4f} max {np.abs(img - neutral).max():.4f}")
for k in ("WARM_FILM", "TEAL_ORANGE", "CLEAN", "BLEACH", "MATTE"):
    s.lut = k
    img, _ = render(f"15_lut_{k}")
    check(f"LUT {k} changes image", np.abs(img - neutral).mean() > 0.005)
s.lut = "NONE"

# Effects: every one on, render, no errors and image changes
for flag, tag in (("bloom_enabled", "bloom"), ("streaks_enabled", "streaks"), ("prism_enabled", "prism"),
                  ("lens_enabled", "lens"), ("dirt_enabled", "dirt"), ("vignette_enabled", "vignette"),
                  ("grain_enabled", "grain"), ("dof_enabled", "dof")):
    setattr(s, flag, True)
    if flag == "bloom_enabled":
        s.bloom_threshold = 0.5
    if flag == "streaks_enabled":
        s.streaks_threshold = 0.5
    if flag == "prism_enabled":
        s.prism_threshold = 0.4
        s.prism_rays = 0.5
    if flag == "lens_enabled":
        s.lens_distortion = 0.05
    if flag == "dirt_enabled":
        s.dirt_threshold = 0.3
        s.dirt_strength = 2.0
    if flag == "dof_enabled":
        s.dof_focus = 7.0
    img, dt = render(f"16_{tag}")
    check(f"{tag} changes image", np.abs(img - neutral).mean() > 0.002, f"{np.abs(img - neutral).mean():.4f} {dt:.2f}s")
    setattr(s, flag, False)
s.denoise = "FAST"
img, dt = render("17_denoise")
check("denoise runs", img.mean() > 0.02, f"{dt:.2f}s")
s.denoise = "OFF"

# Everything stacked
for f in ("bloom_enabled", "vignette_enabled", "grain_enabled", "lens_enabled", "dirt_enabled", "prism_enabled"):
    setattr(s, f, True)
s.lut = "WARM_FILM"
img, dt = render("18_stacked")
check("full stack renders", img.mean() > 0.02, f"{dt:.2f}s")

# Presets round trip
presets.save_preset("rf_test_preset", graph.active_look(sc))
for k in ("bloom_enabled", "vignette_enabled", "grain_enabled", "lens_enabled", "dirt_enabled", "prism_enabled"):
    s.property_unset(k)
s.lut = "NONE"
st.preset = presets.preset_path("rf_test_preset")
bpy.ops.render_finish.preset_load()
s = graph.settings(sc)
check("preset restores settings", s.bloom_enabled and s.lut == "WARM_FILM")
presets.delete_preset(presets.preset_path("rf_test_preset"))
st.preset = "BUILTIN:Dark Moody"
bpy.ops.render_finish.preset_load()
img, _ = render("19_dark_moody")
check("built-in preset applies", graph.settings(sc).lut == "MATTE" and img.mean() < neutral.mean())

# Snapshot + compare
bpy.ops.render_finish.snapshot()
check("snapshot made", bpy.data.images.get(graph.SNAP) is not None and st.compare)
s.exposure = 1.5
img, _ = render("20_compare")
w2 = img.shape[1] // 2
left_m, right_m = img[:, :w2 - 5].mean(), img[:, w2 + 5:].mean()
check("compare wipe shows two looks", abs(left_m - right_m) > 0.02, f"{left_m:.3f} / {right_m:.3f}")
q = img.shape[1] // 4
col_l, col_r = img[:, q], img[:, 3 * q]
top_bot = abs(img[:20, q].mean() - img[-20:, q].mean())
check("wipe is vertical", np.abs(img[:, :q] - img[:, :q]).max() == 0 and abs(col_l.mean() - col_r.mean()) > 0.02
      and abs(img[:, w2 - 40].mean() - img[:, 40].mean()) < abs(img[:, w2 + 40].mean() - img[:, 40].mean()),
      f"left col {col_l.mean():.3f} right col {col_r.mean():.3f}")
st.compare = False

# Export
st.export_dir = os.path.join(OUT, "exports")
st.looks[0].name = "Clean"
st.looks[1].name = "Moody"
r = bpy.ops.render_finish.export()
f0 = os.path.join(OUT, "exports", "Clean", f"{base_name}_Clean.png")
f1 = os.path.join(OUT, "exports", "Moody", f"{base_name}_Moody.png")
check("export writes one folder per look", r == {"FINISHED"} and os.path.isfile(f0) and os.path.isfile(f1))
if os.path.isfile(f0) and os.path.isfile(f1):
    check("exported looks differ", np.abs(load(f0) - load(f1)).mean() > 0.01)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "rf_test.blend"))
print("\nSUMMARY", sum(ok for _, ok in results), "/", len(results), "passed")
for n, ok in results:
    if not ok:
        print("  failed:", n)

# capture resolution read from the EXR header, and a half-size capture exports at half size
check("capture size from EXR header", st.capture_res == "480×270", st.capture_res)
st.capture_percentage = 50
bpy.ops.render_finish.capture()
check("half-size capture", st.capture_res == "240×135", st.capture_res)
p = ops.finish_render(sc, os.path.join(OUT, "21_half"), "PNG")
im = bpy.data.images.load(p)
check("export matches capture size", tuple(im.size) == (240, 135), str(tuple(im.size)))
print("\nSUMMARY2", sum(ok for _, ok in results), "/", len(results), "passed")
