"""macOS clipboard paths, with osascript and sips faked (runs anywhere, no Blender needed).

    python tests/test_clipboard_mac.py
"""
import importlib.util
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("clipboard", os.path.join(HERE, "..", "claude2blender", "clipboard.py"))
clipboard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(clipboard)

PNG = b"\x89PNG\r\n\x1a\n" + b"\0" * 32
tmp = tempfile.mkdtemp()
ok = 0


def check(cond, msg):
    global ok
    assert cond, msg
    ok += 1
    print("  ok:", msg)


def fake(answer, write=None):
    def run(argv, timeout=15, stdin=None):
        if argv[0] == "osascript":
            assert "on run argv" in stdin.decode(), "script must take argv through an on-run handler"
            if write is not None:
                with open(argv[2] + write, "wb") as fh:
                    fh.write(PNG)
            return subprocess.CompletedProcess(argv, 0, answer.encode(), b"")
        if argv[0] == "sips":
            src, dst = argv[4], argv[6]
            with open(dst, "wb") as fh:
                fh.write(open(src, "rb").read())
            return subprocess.CompletedProcess(argv, 0, b"", b"")
        raise AssertionError(argv)
    clipboard._run = run


sys.platform = "darwin"
os.name = "posix"

fake("C2B_IMAGE", write="")
paths, msg = clipboard.read_clipboard(tmp)
check(len(paths) == 1 and open(paths[0], "rb").read().startswith(PNG[:8]), "PNG bitmap saved")

fake("C2B_TIFF", write=".tiff")
paths, msg = clipboard.read_clipboard(tmp)
check(len(paths) == 1 and not os.path.exists(paths[0] + ".tiff"), "TIFF converted to PNG with sips, temp removed")

copied = os.path.join(tmp, "Photo.JPG")
open(copied, "wb").write(b"\xff\xd8\xff")
fake("C2B_FILE " + copied + "\n")
paths, msg = clipboard.read_clipboard(tmp)
check(paths == [copied], "image file copied in Finder is used directly")

fake("C2B_NONE")
paths, msg = clipboard.read_clipboard(tmp)
check(paths == [] and "No image" in msg, "empty clipboard explained")

print(f"\nAll {ok} macOS clipboard checks passed")
