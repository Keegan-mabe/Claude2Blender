"""Run scripts inside an open Blender window.

Start:  blender.exe [file.blend] --python live_bridge.py -- <bridge_folder>
Then drop NAME.py into <bridge_folder>; the result appears as NAME.log (last line OK or FAILED).
It runs ANY .py placed there with your user rights: use a private folder. Closing Blender stops it.
"""
import bpy, os, sys, io, glob, traceback, contextlib

BOX = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(BOX, exist_ok=True)
# Ignore anything left over from an earlier session.
for old in glob.glob(os.path.join(BOX, "*.py")):
    os.replace(old, old + ".skipped")


def poll():
    for path in sorted(glob.glob(os.path.join(BOX, "*.py"))):
        stem, out = path[:-3], io.StringIO()
        try:
            with open(path, encoding="utf-8") as f:
                code = f.read()
            os.replace(path, stem + ".done")
            window = bpy.context.window_manager.windows[0]
            with contextlib.redirect_stdout(out), bpy.context.temp_override(window=window):
                exec(compile(code, path, "exec"), {"bpy": bpy, "__name__": "__bridge__"})
            status = "OK"
        except Exception:
            out.write(traceback.format_exc())
            status = "FAILED"
        with open(stem + ".log", "w", encoding="utf-8") as f:
            f.write(out.getvalue() + "\n" + status + "\n")
    return 0.5


bpy.app.timers.register(poll, persistent=True)
print("Live bridge watching", BOX)
