"""Layout rects (master px, 2160x2700) and crop boxes inside the sidebar screenshots.

Crop boxes are in screenshot pixels (top-left origin) and are filled in from the real
screenshots (see measure_ui.py). Cursor targets come from the slider fill measured per
frame, so the pointer always sits on the real slider edge.
"""
import json
import os

ROOT = os.environ.get("PROMO", "/root/promo")
_M = os.path.join(ROOT, "ui083", "measure.json")
MEAS = json.load(open(_M)) if os.path.exists(_M) else {}

CAPTURE_CARD = (300, 150, 1860, 2100)
REL_RENDER = (120, 150, 2040, 1640)
REL_SRC = (180, 590, 1980, 1900)
REL_UI = (560, 1760, 2040, 2300)
ENH_RENDER = (120, 150, 2040, 1640)
ENH_SRC = (520, 470, 1640, 1342)
ENH_UI = (630, 1720, 2040, 2360)
COL_UI = {"warm": (600, 1500, 2040, 2330), "bloom": (600, 1400, 2040, 2330)}
TRIPTYCH = (120, 150, 2040, 1700)
TRI_SRC = (180, 560, 1980, 2235)
LOOKS_UI = (640, 1860, 2040, 2370)
CMP_RENDER = (120, 150, 2040, 1900)
CMP_SRC = (80, 380, 2080, 2203)
CMP_UI = (540, 2000, 2040, 2330)

# crop boxes in the sidebar screenshots (x0, y0, x1, y1); defaults until measured
LIGHTMIX_BOX = MEAS.get("LIGHTMIX_BOX", {"key": (0, 0, 700, 260), "halo": (0, 0, 700, 260), "rim": (0, 0, 700, 260)})
ENHANCE_BOX = tuple(MEAS.get("ENHANCE_BOX", (0, 0, 700, 1300)))
GRADE_BOX = tuple(MEAS.get("GRADE_BOX", (0, 0, 700, 620)))
GLOW_BOX = tuple(MEAS.get("GLOW_BOX", (0, 0, 700, 620)))
LOOKS_BOX = tuple(MEAS.get("LOOKS_BOX", (0, 0, 700, 300)))
WIPE_BOX = tuple(MEAS.get("WIPE_BOX", (0, 0, 700, 180)))
CURSOR = MEAS.get("CURSOR", {})      # {move: [[x, y] per step]} in screenshot px
ROWS = MEAS.get("LOOK_ROWS", {})     # {"1": [x, y], ...}


def _map(pt, rect, box):
    x0, y0, x1, y1 = rect
    bx0, by0, bx1, by1 = box
    return (x0 + (pt[0] - bx0) / (bx1 - bx0) * (x1 - x0), y0 + (pt[1] - by0) / (by1 - by0) * (y1 - y0))


def cursor_on(mid, i, rect, box):
    pts = CURSOR.get(mid)
    if not pts:
        return (rect[0] + (rect[2] - rect[0]) * 0.6, rect[1] + (rect[3] - rect[1]) * 0.5)
    lag = int(os.environ.get("UI_LAG", "0"))
    i = max(lag, min(len(pts) - 1, i + lag))
    return _map(pts[i], rect, box)


def look_row(k, rect, box):
    p = ROWS.get(str(k))
    if not p:
        return (rect[0] + 200, rect[1] + 60 + 40 * k)
    return _map(p, rect, box)


# Presets beat: render card on top, the Presets row and Colour Grade as two cards below
PRE_RENDER = (120, 150, 2040, 1600)
PRE_SRC = (180, 640, 1980, 1980)
PRE_TOP_UI = (120, 1680, 1080, 2100)
PRE_GRADE_UI = (1130, 1680, 2040, 2620)
PRESET_TOP_BOX = tuple(MEAS.get("PRESET_TOP_BOX", (30, 1250, 640, 1460)))
PRESET_GRADE_BOX = tuple(MEAS.get("PRESET_GRADE_BOX", (30, 840, 640, 1335)))
PRESET_PTS = MEAS.get("PRESET_PTS", {"menu": (220, 1350), "apply": (180, 1419)})


def preset_point(which, rect, box):
    return _map(PRESET_PTS[which], rect, box)
