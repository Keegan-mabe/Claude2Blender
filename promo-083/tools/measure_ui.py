"""Measure crop boxes and cursor targets in the real sidebar screenshots -> ui083/measure.json"""
import json, os, sys, glob
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as T
UI = sys.argv[1] if len(sys.argv) > 1 else "/root/promo/ui083"
BOX = {
    "LIGHTMIX_BOX": {"key": (40, 1143, 660, 1310), "halo": (40, 973, 660, 1140), "rim": (40, 1483, 660, 1650)},
    "ENHANCE_BOX": (24, 786, 690, 1082),
    "GRADE_BOX": (20, 770, 690, 1078),
    "GLOW_BOX": (20, 975, 690, 1372),
    "LOOKS_BOX": (20, 575, 740, 822),
    "WIPE_BOX": (30, 848, 690, 990),
}
ROW = {"key": (1244, 1292), "halo": (1074, 1122), "knob": (870, 918), "warm": (969, 1020), "bloom": (1194, 1245),
       "wipe": (931, 979)}
def blue(a):
    return (abs(a[..., 0] - 71) < 30) & (abs(a[..., 1] - 114) < 30) & (abs(a[..., 2] - 179) < 34)
cur = {}
for mid, (y0, y1) in ROW.items():
    pts = []
    files = sorted(glob.glob(f"{UI}/{mid}/[0-9]*.png"))
    if mid in ("key", "warm", "bloom"):  # first screenshot of these repeated the previous panel
        files[0] = files[1]
    for p in files:
        a = np.asarray(Image.open(p).convert("RGB")).astype(int)[y0:y1]
        cols = np.where(blue(a).sum(0) > (y1 - y0) * 0.5)[0]
        x = int(cols.max()) if len(cols) else 60
        if mid == "key":
            x = max(x, 64)
        pts.append([x - 2, (y0 + y1) / 2 + 6])
    cur[mid] = pts
cur["rim"] = [[495, 1608]] * 36
out = dict(BOX, CURSOR=cur, LOOK_ROWS={"0": [300, 614], "1": [300, 670], "2": [300, 724], "3": [300, 778]})
json.dump(out, open(f"{UI}/measure.json", "w"), indent=0)
print({k: (v[0], v[-1]) for k, v in cur.items()})
