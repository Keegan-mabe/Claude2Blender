"""Finish one shot with Render Finish: copy the scene, capture the camera once, build Looks, export.

  blender -b SCENE.blend --python finish_shot.py -- --camera A01_hero_three_quarter
          [--looks "Studio,Rim Drama,Product Pop,Clean Cool"] [--setup project_setup.py]
          [--percentage 100] [--format PNG] [--out DIR]
  Without -b, Blender stays open on the copy with the Finish viewer, ready to try by hand.
  --reuse DIR/copy.blend : skip the copy and capture, just (re)build Looks on an existing finish copy.

Never saves over SCENE.blend: everything goes to <scene folder>/finish_<camera>/.
"""
import argparse, glob, os, sys, time
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from studio import finish

a = argparse.ArgumentParser()
a.add_argument("--camera"); a.add_argument("--looks", default=",".join(finish.DEFAULT))
a.add_argument("--setup"); a.add_argument("--percentage", type=int, default=100)
a.add_argument("--format", default="PNG"); a.add_argument("--out"); a.add_argument("--reuse", action="store_true")
args = a.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

print("RF addon:", finish.load_addon())
sc = bpy.context.scene
src = bpy.data.filepath
if not args.reuse:
    cam = args.camera or sc.camera.name
    work = args.out or os.path.join(os.path.dirname(src), f"finish_{cam}")
    os.makedirs(work, exist_ok=True)
    copy = os.path.join(work, f"{os.path.splitext(os.path.basename(src))[0]}_{cam}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=copy, copy=False)  # from here on we only touch the copy
    if args.setup:
        exec(compile(open(args.setup, encoding="utf-8").read(), args.setup, "exec"), {"bpy": bpy, "CAMERA": cam})
    sc.camera = bpy.data.objects[cam]
    bpy.ops.wm.save_mainfile()  # the copy holds the shot state (exposure, lights) that every export uses
    t = time.time()
    exr = finish.capture(sc, cam, args.percentage)
    print(f"RF captured {cam} in {time.time() - t:.1f} s -> {exr}  groups: {sc.render_finish.lightgroups}")
    bpy.ops.wm.save_mainfile()  # keep the capture even if a later step fails
else:
    work = os.path.dirname(src)
    if not os.path.isfile(bpy.path.abspath(sc.render_finish.capture_path)):
        exrs = sorted(glob.glob(os.path.join(work, "finish", "*.exr")), key=os.path.getmtime)
        if not exrs:
            raise SystemExit("RF --reuse: no capture in this file or in finish/*.exr")
        bpy.ops.render_finish.load_capture(filepath=exrs[-1])
        print("RF reusing capture", exrs[-1])
names = finish.make_looks([n.strip() for n in args.looks.split(",") if n.strip()])
t = time.time()
finish.export(os.path.join(work, "looks"), args.format)
print(f"RF exported {names} in {time.time() - t:.1f} s -> {os.path.join(work, 'looks')}")
bpy.ops.wm.save_mainfile()

if not bpy.app.background:
    def _open():
        w = bpy.context.window_manager.windows[0]
        with bpy.context.temp_override(window=w, screen=w.screen, area=w.screen.areas[0]):
            bpy.ops.render_finish.open_viewer()
    bpy.app.timers.register(_open, first_interval=1.0)
