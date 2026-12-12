"""Final edit for the Claude2Blender 0.8.3 / Render Finish promo.

python3 comp083.py <out_dir> [scale] [f0 f1 | frames=a,b,c]

Every render image comes from Render Finish frames of ONE capture (rf_frames.py);
every UI image is a real Blender 5.0.1 screenshot (ui_capture_083.py).
Motion, layout, type and cursor are presentation, drawn here.
"""
import functools
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("PROMO", "/root/promo")
RF = os.path.join(ROOT, "rf")          # Render Finish frames: rf/<id>/<i>.png, rf/look_<Name>.png
UI = os.path.join(ROOT, "ui083")       # sidebar screenshots: ui083/<seq>/<i>.png
FONTS = os.path.join(ROOT, "fonts")
sys.path.insert(0, HERE)
import timeline as TL  # noqa: E402
import uilayout as UL  # noqa: E402

OUT = sys.argv[1]
S = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
W0, H0 = 2160, 2700
W, H = int(W0 * S), int(H0 * S)
PRE = dict(f0=557, n=96)   # Presets beat, inserted after Colour; later shots keep their own numbering
TOTAL = 777 + PRE["n"]


# ------------------------------------------------------------------ colour
def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


BG = hexc("#1b101e")
BG2 = hexc("#2a1830")
INK = hexc("#f3e9dc")
AMBER = hexc("#ffb25c")
LAV = hexc("#b9a7dc")
MUTE = hexc("#9a889e")
CARD = hexc("#140b16")


# ------------------------------------------------------------------ easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def seg(f, a, b):
    return clamp((f - a) / (b - a))


def eio(t, p=3):
    t = clamp(t)
    return 0.5 * (2 * t) ** p if t < 0.5 else 1 - 0.5 * (2 - 2 * t) ** p


def eout(t, p=3):
    return 1 - (1 - clamp(t)) ** p


def lerp(a, b, t):
    return a + (b - a) * t


def lrect(a, b, t):
    return tuple(lerp(x, y, t) for x, y in zip(a, b))


# ------------------------------------------------------------------ images
def _read(path):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im is None:
        raise FileNotFoundError(path)
    if im.ndim == 2:
        im = np.dstack([im] * 3)
    im = im[..., :3][..., ::-1]
    return (im.astype(np.float32) / (65535.0 if im.dtype == np.uint16 else 255.0)).copy()


@functools.lru_cache(maxsize=10)
def rf(name):
    """A Render Finish frame at full size: 'look_Nightfall' or 'key/012'."""
    im = _read(os.path.join(RF, name + ".png"))
    if im.shape[1] != W0:  # preview frames from a smaller capture
        im = cv2.resize(im, (W0, H0), interpolation=cv2.INTER_LINEAR)
    return im


def rf_move(mid, i):
    m = next(x for x in TL.MOVES if x["id"] == mid)
    i = int(clamp(i, 0, m["frames"] - 1))
    return rf(f"{mid}/{i:03d}")


@functools.lru_cache(maxsize=10)
def ui(name):
    return _read(os.path.join(UI, name + ".png"))


STALE0 = {"key", "warm", "bloom"}  # their first screenshot repeated the previous panel; step 1 == step 0


LAG = int(os.environ.get("UI_LAG", "0"))  # the first capture ran one redraw late (1); the settled one does not


def ui_move(mid, i):
    m = next(x for x in TL.MOVES if x["id"] == mid)
    i = int(clamp(i + LAG, LAG, m["frames"] - 1))
    return ui(f"{mid}/{i:03d}")


def crop_scale(img, src, dw, dh):
    """Crop src=(x0,y0,x1,y1) in img pixels (floats ok) and scale to dw x dh, sub-pixel exact."""
    x0, y0, x1, y1 = src
    sx, sy = (x1 - x0) / dw, (y1 - y0) / dh
    M = np.float32([[1 / sx, 0, -x0 / sx + 0.5 / sx - 0.5], [0, 1 / sy, -y0 / sy + 0.5 / sy - 0.5]])
    if sx >= 2.0:  # big downscale: area filter first for clean detail
        k = int(sx)
        small = cv2.resize(img, (max(1, img.shape[1] // k), max(1, img.shape[0] // k)), interpolation=cv2.INTER_AREA)
        return crop_scale(small, (x0 / k, y0 / k, x1 / k, y1 / k), dw, dh)
    return cv2.warpAffine(img, M, (dw, dh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def put(canvas, img, rect, src=None, alpha=1.0, mask=None):
    """Place img (cropped to src) into canvas rect=(x0,y0,x1,y1) in master px."""
    x0, y0, x1, y1 = [v * S for v in rect]
    ix0, iy0, ix1, iy1 = math.floor(x0), math.floor(y0), math.ceil(x1), math.ceil(y1)
    dw, dh = ix1 - ix0, iy1 - iy0
    if dw <= 0 or dh <= 0:
        return
    if src is None:
        src = (0, 0, img.shape[1], img.shape[0])
    sx0, sy0, sx1, sy1 = src
    kx, ky = (sx1 - sx0) / (x1 - x0), (sy1 - sy0) / (y1 - y0)
    s2 = (sx0 - (x0 - ix0) * kx, sy0 - (y0 - iy0) * ky, sx0 - (x0 - ix0) * kx + dw * kx, sy0 - (y0 - iy0) * ky + dh * ky)
    patch = crop_scale(img, s2, dw, dh)
    # soft edge coverage for sub-pixel rect edges
    cov = np.ones((dh, dw), np.float32)
    cov[:, 0] *= 1 - (x0 - ix0)
    cov[:, -1] *= 1 - (ix1 - x1)
    cov[0, :] *= 1 - (y0 - iy0)
    cov[-1, :] *= 1 - (iy1 - y1)
    a = cov * alpha
    if mask is not None:
        if mask.shape != a.shape:
            mask = cv2.resize(mask, (dw, dh), interpolation=cv2.INTER_LINEAR)
        a = a * mask
    cx0, cy0 = max(ix0, 0), max(iy0, 0)
    cx1, cy1 = min(ix1, W), min(iy1, H)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    p = patch[cy0 - iy0:cy1 - iy0, cx0 - ix0:cx1 - ix0]
    a = a[cy0 - iy0:cy1 - iy0, cx0 - ix0:cx1 - ix0, None]
    canvas[cy0:cy1, cx0:cx1] = canvas[cy0:cy1, cx0:cx1] * (1 - a) + p * a


def fill(canvas, rect, col, alpha=1.0, radius=0):
    x0, y0, x1, y1 = [int(round(v * S)) for v in rect]
    if radius <= 0:
        sl = canvas[max(y0, 0):max(y1, 0), max(x0, 0):max(x1, 0)]
        sl[:] = sl * (1 - alpha) + col * alpha
        return
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle((x0, y0, x1 - 1, y1 - 1), int(radius * S), fill=255)
    a = np.asarray(m, np.float32)[..., None] / 255 * alpha
    canvas[:] = canvas * (1 - a) + col * a


def shadow(canvas, rect, strength=0.55, blur=60, dy=24, radius=0):
    x0, y0, x1, y1 = [v * S for v in rect]
    m = np.zeros((H, W), np.float32)
    cv2.rectangle(m, (int(x0), int(y0 + dy * S)), (int(x1), int(y1 + dy * S)), 1.0, -1)
    k = max(3, int(blur * S) | 1)
    m = cv2.GaussianBlur(m, (k, k), 0)
    canvas[:] = canvas * (1 - m[..., None] * strength) + np.array([0.02, 0.0, 0.03], np.float32) * m[..., None] * strength


def line(canvas, a, b, col, w=2, alpha=1.0):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).line([(a[0] * S, a[1] * S), (b[0] * S, b[1] * S)], fill=255, width=max(1, int(round(w * S))))
    al = np.asarray(m, np.float32)[..., None] / 255 * alpha
    canvas[:] = canvas * (1 - al) + col * al


# ------------------------------------------------------------------ type
@functools.lru_cache(maxsize=64)
def font(kind, size, weight=None):
    """Instrument Serif (upright only) for headlines, Inter Tight for text, JetBrains Mono for values."""
    path = {"display": "InstrumentSerif-Regular.ttf", "sans": "InterTight%5Bwght%5D.ttf",
            "mono": "JetBrainsMono%5Bwght%5D.ttf"}[kind]
    f = ImageFont.truetype(os.path.join(FONTS, path), max(4, int(round(size * S))))
    if weight and kind in ("sans", "mono"):
        try:
            f.set_variation_by_axes([weight])
        except Exception:  # noqa: BLE001
            pass
    return f


def text(canvas, s, kind, size, x, y, col, alpha=1.0, weight=None, track=0.0, reveal=1.0, anchor="ls",
         clip=True):
    """Draw s with its baseline at (x, y) master px. reveal 0..1 slides the line up from a mask."""
    if alpha <= 0 or reveal <= 0:
        return 0
    f = font(kind, size, weight)
    asc, desc = f.getmetrics()
    # measure with tracking
    chars = list(s)
    adv = [f.getlength(c) for c in chars]
    tr = track * size * S
    tw = sum(adv) + tr * (len(chars) - 1)
    pad = int(size * S * 0.5)
    im = Image.new("L", (int(tw) + 2 * pad, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    cx = pad
    if track == 0:
        d.text((pad, pad), s, font=f, fill=255)
    else:
        for c, a in zip(chars, adv):
            d.text((cx, pad), c, font=f, fill=255)
            cx += a + tr
    m = np.asarray(im, np.float32) / 255
    ox = x * S - pad
    if anchor[0] == "m":
        ox -= tw / 2
    elif anchor[0] == "r":
        ox -= tw
    oy = y * S - asc - pad
    if reveal < 1:
        e = eout(reveal, 4)
        shift = (1 - e) * (asc + desc) * 1.05
        h = m.shape[0]
        mm = np.zeros_like(m)
        sh = int(round(shift))
        if sh < h:
            mm[sh:] = m[:h - sh]
        if clip:  # mask at the line box: text rises from below its own baseline
            cut = pad + asc + desc
            mm[cut:] = 0
        m = mm * (0.35 + 0.65 * e)
    xi, yi = int(round(ox)), int(round(oy))
    h, w = m.shape
    x0, y0 = max(xi, 0), max(yi, 0)
    x1, y1 = min(xi + w, W), min(yi + h, H)
    if x1 <= x0 or y1 <= y0:
        return tw / S
    a = m[y0 - yi:y1 - yi, x0 - xi:x1 - xi, None] * alpha
    canvas[y0:y1, x0:x1] = canvas[y0:y1, x0:x1] * (1 - a) + col * a
    return tw / S


def width(s, kind, size, weight=None, track=0.0):
    f = font(kind, size, weight)
    return (sum(f.getlength(c) for c in s) + track * size * S * (len(s) - 1)) / S


# ------------------------------------------------------------------ cursor
_CUR = [(0, 0), (0, 34), (8.5, 26.5), (14, 39), (19.5, 36.5), (14, 24.5), (25, 24.5)]


def cursor(canvas, x, y, press=0.0, alpha=1.0, size=1.9):
    if alpha <= 0:
        return
    k = size * (1 - 0.12 * press) * S
    pts = [(x * S + px * k, y * S + py * k) for px, py in _CUR]
    for col, grow, a in ((np.array([0, 0, 0], np.float32), 2.6, 0.35), (np.array([0.05, 0.03, 0.06], np.float32), 1.4, 1.0),
                         (np.array([1, 1, 1], np.float32), 0.0, 1.0)):
        m = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(m)
        if grow > 2:
            q = [(px + 3 * S, py + 5 * S) for px, py in pts]
            d.polygon(q, fill=255)
            mm = cv2.GaussianBlur(np.asarray(m, np.float32), (0, 0), 4 * S) / 255
        else:
            d.polygon(pts, fill=255, outline=255 if grow else None, width=max(1, int(grow * S * 2)) if grow else 1)
            if grow:
                d.line(pts + [pts[0]], fill=255, width=max(1, int(grow * 2 * S)))
            mm = np.asarray(m, np.float32) / 255
        al = mm[..., None] * a * alpha
        canvas[:] = canvas * (1 - al) + col * al
    if press > 0:  # click ring
        r = (14 + 26 * press) * S
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).ellipse((x * S - r, y * S - r, x * S + r, y * S + r), outline=255, width=max(1, int(3 * S)))
        al = np.asarray(m, np.float32)[..., None] / 255 * (1 - press) * 0.8 * alpha
        canvas[:] = canvas * (1 - al) + AMBER * al


# ------------------------------------------------------------------ frame furniture
def base():
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    xx = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]
    g = np.clip(1 - ((xx - 0.7) ** 2 * 1.2 + (yy - 0.15) ** 2 * 0.9), 0, 1) ** 2
    return (BG + (BG2 - BG) * g).astype(np.float32) * np.ones((H, W, 3), np.float32)


BASE = None


def chrome(c, f, chapter=None, num=None, alpha=1.0):
    """Top line: product + version on the left, chapter index on the right."""
    if alpha <= 0:
        return
    text(c, "Claude2Blender", "sans", 34, 120, 150, INK, alpha, weight=560, track=0.02)
    w = width("Claude2Blender", "sans", 34, 560, 0.02)
    text(c, "0.8.3", "mono", 30, 120 + w + 22, 150, AMBER, alpha, weight=500)
    if chapter:
        text(c, chapter, "sans", 30, W0 - 120, 150, MUTE, alpha, weight=480, track=0.12, anchor="rs")
    line(c, (120, 186), (W0 - 120, 186), INK, 1.5, 0.16 * alpha)


def chapter_head(c, f, f0, num, title, sub=None, x=120, y=2560, size=150, col=INK, rest=None):
    """One title per chapter, always bottom-left on the same baseline."""
    t = f - f0
    w = text(c, title, "display", size, x, y, col, 1.0, reveal=seg(t, 0, 18))
    if rest:
        text(c, " " + rest, "display", size, x + w, y, LAV, 1.0, reveal=seg(t, 5, 23))


def value_chip(c, x, y, label, value, alpha=1.0, live=False):
    """Mono readout that mirrors the slider value shown in the UI."""
    if alpha <= 0:
        return
    w1 = width(label, "sans", 44, 520, 0.02)
    w2 = width(value, "mono", 50, 520)
    fill(c, (x, y - 68, x + w1 + w2 + 116, y + 32), CARD, 0.74 * alpha, radius=50)
    if live:
        cy = y - 18
        fill(c, (x + 32, cy - 9, x + 50, cy + 9), AMBER, alpha, radius=9)
    text(c, label, "sans", 44, x + 70, y, INK * 0.88, alpha, weight=520, track=0.02)
    text(c, value, "mono", 50, x + 70 + w1 + 26, y + 1, AMBER, alpha, weight=520)


# ------------------------------------------------------------------ shots
def fmt(v):
    if isinstance(v, tuple):
        return "#%02X%02X%02X" % tuple(int(round(clamp(x) ** (1 / 2.2) * 255)) for x in v)
    return f"{v:.2f}"   # same precision as the Blender slider


MOVE = {m["id"]: m for m in TL.MOVES}


def move_value(mid, i):
    m = MOVE[mid]
    return TL.state_at(m, int(clamp(i, 0, m["frames"] - 1)))[m["path"]]


def mstep(f, f0, mid):
    """Step of move mid at frame f when the move starts at f0 (holds at both ends)."""
    return int(clamp(f - f0, 0, MOVE[mid]["frames"] - 1))


def render_card(c, img, rect, src, alpha=1.0, frame=True):
    if frame:
        shadow(c, rect, 0.5 * alpha, 70, 30)
    put(c, img, rect, src, alpha)
    if frame:
        x0, y0, x1, y1 = rect
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            line(c, a, b, INK, 1.2, 0.12 * alpha)


def fit(rect, box, anchor="tl"):
    """Largest rect inside `rect` with the aspect of `box`."""
    x0, y0, x1, y1 = rect
    bw, bh = box[2] - box[0], box[3] - box[1]
    k = min((x1 - x0) / bw, (y1 - y0) / bh)
    w, h = bw * k, bh * k
    ox = x0 if anchor[1] == "l" else (x1 - w if anchor[1] == "r" else (x0 + x1 - w) / 2)
    oy = y0 if anchor[0] == "t" else (y1 - h if anchor[0] == "b" else (y0 + y1 - h) / 2)
    return (ox, oy, ox + w, oy + h)


def ui_card(c, img, rect, src, alpha=1.0, radius=26, anchor="tl"):
    rect = fit(rect, src, anchor)
    if alpha <= 0:
        return rect
    shadow(c, rect, 0.6 * alpha, 80, 34)
    x0, y0, x1, y1 = rect
    m = Image.new("L", (int(round((x1 - x0) * S)), int(round((y1 - y0) * S))), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), int(radius * S), fill=255)
    put(c, img, rect, src, alpha, np.asarray(m, np.float32) / 255)
    return rect


# -- 1. Intro: the finished image, the title, then back to the single capture.
def shot_intro(c, f):
    dusk = rf("look_Lavender_Hour")
    cap = rf("look_Capture")
    # camera: from a macro on the knurled knob out to the whole image (constant perceived speed)
    k = eio(seg(f, 0, 58), 3)
    a = (700, 380, 1460, 1330)            # knob macro (4:5)
    b = (0, 0, W0, H0)
    wa, wb = a[2] - a[0], b[2] - b[0]
    w = wa * (wb / wa) ** k
    kk = (w - wa) / (wb - wa)
    src = (lerp(a[0], b[0], kk), lerp(a[1], b[1], kk), lerp(a[0], b[0], kk) + w, lerp(a[1], b[1], kk) + w * 1.25)
    # inset the image into a card from f62
    t = eio(seg(f, 62, 90), 3)
    rect = lrect((0, 0, W0, H0), UL.CAPTURE_CARD, t)
    img = dusk if f < 70 else dusk * (1 - eio(seg(f, 70, 88))) + cap * eio(seg(f, 70, 88))
    if t > 0:
        c[:] = BASE
        render_card(c, img, rect, src, 1.0, frame=t > 0.02)
    else:
        put(c, img, (0, 0, W0, H0), src)
    # bottom gradient for type
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    shade = np.clip((g - 0.55) / 0.45, 0, 1) ** 1.6 * 0.75 * (1 - t)
    c[:] = c * (1 - shade) + BG * shade
    fo = 1 - seg(f, 56, 68)
    text(c, "Claude2Blender", "sans", 40, 120, 2120, INK, fo, weight=560, track=0.02, reveal=seg(f, 14, 30))
    w = width("Claude2Blender", "sans", 40, 560, 0.02)
    text(c, "0.8.3", "mono", 36, 120 + w + 24, 2120, AMBER, fo, weight=500, reveal=seg(f, 18, 34))
    text(c, "Render Finish", "display", 250, 108, 2370, INK, fo, reveal=seg(f, 22, 44))
    # after the inset: name what we are looking at
    if t > 0:
        x0, y0, x1, y1 = UL.CAPTURE_CARD
        text(c, "One Cycles render.", "display", 150, 120, 2560, INK, 1.0, reveal=seg(f, 74, 94))
        text(c, "CAPTURE  ·  2160×2700  ·  8 LIGHT GROUPS", "mono", 36, 124, y1 + 64, MUTE, seg(f, 80, 92),
             weight=480)


# -- 2. Relight: editorial split, render above, the real LightMix box below.
REL = dict(f0=90, key=105, halo=167, rim=229, end=291)


def shot_relight(c, f):
    c[:] = BASE
    t_in = eio(seg(f, 90, 106))
    if f < REL["halo"]:
        mid, f0 = "key", REL["key"]
    elif f < REL["rim"]:
        mid, f0 = "halo", REL["halo"]
    else:
        mid, f0 = "rim", REL["rim"]
    i = mstep(f, f0, mid)
    img = rf_move(mid, i)
    rect = lrect(UL.CAPTURE_CARD, UL.REL_RENDER, t_in)
    src = lrect((0, 0, W0, H0), UL.REL_SRC, t_in)
    render_card(c, img, rect, src)
    chapter_head(c, f, 94, "01", "Relight")
    # the UI: the box of the light group being changed, enlarged
    box = UL.LIGHTMIX_BOX[mid]
    u = ui_move(mid, i)
    a_ui = eout(seg(f, 96, 116))
    urect = ui_card(c, u, UL.REL_UI, box, a_ui, anchor="tr")
    # label + live readout over the render
    names = {"key": ("Key", "Strength"), "halo": ("Halo_LED", "Strength"), "rim": ("Rim", "Strength")}
    g, p = names[mid]
    v = move_value(mid, i)
    lab_a = eout(seg(f, f0 - 10, f0 + 4))
    value_chip(c, UL.REL_RENDER[0] + 36, UL.REL_RENDER[1] + 120, f"{g}  ·  {p}", fmt(v), lab_a,
               live=0 < f - f0 < MOVE[mid]["frames"])
    # cursor on the real control: slider fill edge (or the tint swatch)
    cx, cy = UL.cursor_on(mid, i, urect, box)
    cursor(c, cx, cy, press=seg(f, f0 - 5, f0) if f < f0 else 0.0, alpha=a_ui)


# -- 3. Enhance: image column left, the real Enhance panel right.
ENH = dict(f0=291, outline=309, move=333, end=421)
_MASK = {}


def knob_mask():
    if "m" not in _MASK:
        a = rf_move("knob", 0)
        b = rf_move("knob", MOVE["knob"]["frames"] - 1)
        d = np.abs(b - a).max(axis=2)
        m = (d > 0.02).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
        n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
        if n > 1:
            big = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
            m = (lab == big).astype(np.uint8)
        edge = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((7, 7), np.uint8)).astype(np.float32)
        _MASK["m"] = np.dstack([edge] * 3)
    return _MASK["m"]


def shot_enhance(c, f):
    c[:] = BASE
    t_in = eio(seg(f, 291, 312))
    i = mstep(f, ENH["move"], "knob")
    img = rf_move("knob", i)
    rect = UL.ENH_RENDER
    src = lrect(UL.REL_SRC, UL.ENH_SRC, t_in)
    # outline of the Cryptomatte target, drawn from the capture's own change mask
    o = seg(f, ENH["outline"], ENH["outline"] + 12) * (1 - seg(f, ENH["move"] + 30, ENH["move"] + 50))
    if o > 0:
        e = knob_mask()
        img = img * (1 - e * o * 0.9) + AMBER * e * o * 0.9
    render_card(c, img, lrect(UL.REL_RENDER, rect, t_in), src)
    chapter_head(c, f, 298, "02", "Enhance")
    u = ui_move("knob", i)
    a_ui = eout(seg(f, 300, 320))
    erect = ui_card(c, u, UL.ENH_UI, UL.ENHANCE_BOX, a_ui)
    v = move_value("knob", i)
    value_chip(c, UL.ENH_RENDER[0] + 36, UL.ENH_RENDER[1] + 120, "Reflections  ·  Knob", fmt(v),
               eout(seg(f, 318, 332)), live=0 < f - ENH["move"] < MOVE["knob"]["frames"])
    cx, cy = UL.cursor_on("knob", i, erect, UL.ENHANCE_BOX)
    cursor(c, cx, cy, alpha=a_ui)


# -- 4. Colour: full-bleed image, the grade controls as a floating card.
COL = dict(f0=421, warm=439, bloom=491, end=557)


def shot_colour(c, f):
    if f < COL["bloom"]:
        mid, f0, box = "warm", COL["warm"], UL.GRADE_BOX
    else:
        mid, f0, box = "bloom", COL["bloom"], UL.GLOW_BOX
    i = mstep(f, f0, mid)
    img = rf_move(mid, i)
    t_in = eio(seg(f, 421, 445))
    # from the enhance card out to full bleed, slow drift (presentation move on a still)
    drift = seg(f, 421, 557)
    full = (60 * drift, 75 * drift, W0 - 60 * (1 - drift) * 0 - 60 * drift + 60, H0)
    src = lrect(UL.ENH_SRC, (40 + 40 * drift, 50 + 50 * drift, W0 - 40 - 40 * drift, H0 - 50 - 50 * drift), t_in)
    c[:] = BASE
    put(c, img, lrect(UL.ENH_RENDER, (0, 0, W0, H0), t_in), src)
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    shade = (np.clip((0.32 - g) / 0.32, 0, 1) ** 1.5 * 0.8 + np.clip((g - 0.62) / 0.38, 0, 1) ** 1.4 * 0.55) * t_in
    c[:] = c * (1 - shade) + BG * shade
    chapter_head(c, f, 430, "03", "Colour", rest="and atmosphere")
    u = ui_move(mid, i)
    a_ui = eout(seg(f, 432, 450))
    rect = ui_card(c, u, UL.COL_UI[mid], box, a_ui, anchor="br")
    names = {"warm": "Colour Grade  ·  Warmth", "bloom": "Bloom  ·  Strength"}
    value_chip(c, 120, 240, names[mid], fmt(move_value(mid, i)), eout(seg(f, f0 - 10, f0 + 2)),
               live=0 < f - f0 < MOVE[mid]["frames"])
    cx, cy = UL.cursor_on(mid, i, rect, box)
    cursor(c, cx, cy, alpha=a_ui)


# -- 4b. Presets: built-in presets applied on top of the finished edit (lights and Enhance kept).
PRESET_IMG = ["look_Nightfall"] + ["presets/" + n.replace(" ", "_") for n in TL.PRESETS]
PRE_STEP = 22     # frames per preset
PRE_IN = 12       # first preset is picked at f0 + PRE_IN


def preset_state(f):
    """(index k of the preset being shown 0..4, blend 0..1 into it, ui screenshot id, press 0..1)."""
    r = f - PRE["f0"] - PRE_IN
    if r < 0:
        return 0, 1.0, 0, 0.0
    k = min(len(TL.PRESETS), 1 + int(r // PRE_STEP))
    q = r - (k - 1) * PRE_STEP
    # picked at q=0, Apply pressed at q=6..9, image turns over q=8..16
    blend = eio(seg(q, 8, 16))
    shot_i = 2 * k - 1 if q < 8 else 2 * k
    press = seg(q, 5, 8) * (1 - seg(q, 9, 12))
    return k, blend, shot_i, press


def shot_presets(c, f):
    k, blend, shot_i, press = preset_state(f)
    a = rf(PRESET_IMG[k - 1]) if k > 0 else rf("look_Nightfall")
    b = rf(PRESET_IMG[k])
    img = a * (1 - blend) + b * blend
    c[:] = BASE
    t_in = eio(seg(f, PRE["f0"], PRE["f0"] + 16))
    # from the full-bleed Colour shot back into a card
    render_card(c, img, lrect((0, 0, W0, H0), UL.PRE_RENDER, t_in), lrect((40, 50, W0 - 40, H0 - 50), UL.PRE_SRC, t_in))
    chapter_head(c, f, PRE["f0"] + 4, "", "Presets")
    a_ui = eout(seg(f, PRE["f0"] + 4, PRE["f0"] + 18))
    top = ui_card(c, ui(f"presets/{shot_i:03d}"), UL.PRE_TOP_UI, UL.PRESET_TOP_BOX, a_ui)
    a_gr = eout(seg(f, PRE["f0"] + 8, PRE["f0"] + 22))
    ui_card(c, ui(f"presets_grade/{shot_i:03d}"), UL.PRE_GRADE_UI, UL.PRESET_GRADE_BOX, a_gr, anchor="tr")
    name = TL.PRESETS[k - 1] if k > 0 else "Nightfall"
    value_chip(c, UL.PRE_RENDER[0] + 36, UL.PRE_RENDER[1] + 120, "Preset", name,
               eout(seg(f, PRE["f0"] + 6, PRE["f0"] + 18)), live=False)
    # pointer: on the preset menu while it is picked, glides to Apply Preset, presses, back
    r = f - PRE["f0"] - PRE_IN
    q = r - (k - 1) * PRE_STEP
    m = 0.0 if k == 0 else eio(seg(q, 0, 5)) * (1 - (eio(seg(q, 14, 21)) if k < len(TL.PRESETS) else 0))
    p0 = UL.preset_point("menu", top, UL.PRESET_TOP_BOX)
    p1 = UL.preset_point("apply", top, UL.PRESET_TOP_BOX)
    cursor(c, lerp(p0[0], p1[0], m), lerp(p0[1], p1[1], m), press=press, alpha=a_ui)


# -- 5. Looks: triptych of three saved Looks, then the real Compare wipe.
LOOK = dict(f0=557, end=627)


def shot_looks(c, f):
    c[:] = BASE
    chapter_head(c, f, 562, "04", "Looks")
    names = ["Nightfall", "Lavender Hour", "Ember Noir"]
    x0, y0, x1, y1 = UL.TRIPTYCH
    gap = 24
    cw = (x1 - x0 - 2 * gap) / 3
    for k, n in enumerate(names):
        img = rf("look_" + n.replace(" ", "_"))
        t = 1.0 if k == 0 else eio(seg(f, 555 + k * 4, 569 + k * 4))
        cx0 = x0 + k * (cw + gap)
        # same crop window in every panel: a match cut across the Looks
        sx0 = UL.TRI_SRC[0] + (UL.TRI_SRC[2] - UL.TRI_SRC[0]) * (k / 3)
        sx1 = UL.TRI_SRC[0] + (UL.TRI_SRC[2] - UL.TRI_SRC[0]) * ((k + 1) / 3)
        ty = (1 - t) * 160
        render_card(c, img, (cx0, y0 + ty, cx0 + cw, y1 + ty), (sx0, UL.TRI_SRC[1], sx1, UL.TRI_SRC[3]), t)
        text(c, n, "display", 64, cx0, y1 + 96, INK, t, reveal=seg(f, 562 + k * 4, 580 + k * 4))
    # the real Looks list, active row stepping through the Looks
    a_ui = eout(seg(f, 566, 582))
    k = 1 + min(2, int(max(0, f - 588) // 13))
    # each screenshot shows the Look picked just before it (Blender redraws one step late)
    shot_for = ({1: "looks/002", 2: "looks/003", 3: "compare/000"} if LAG else
                {1: "looks/001", 2: "looks/002", 3: "looks/003"})
    lrect_ = ui_card(c, ui(shot_for[k]), UL.LOOKS_UI, UL.LOOKS_BOX, a_ui, anchor="tr")
    lx, ly = UL.look_row(k, lrect_, UL.LOOKS_BOX)
    cursor(c, lx, ly, alpha=a_ui)


CMP = dict(f0=627, wipe=637, end=717)


def shot_compare(c, f):
    c[:] = BASE
    chapter_head(c, f, 630, "05", "Compare")
    m = MOVE["wipe"]
    n = m["frames"]
    i = mstep(f, CMP["wipe"], "wipe")
    j = n - 1 - i                      # played right to left: before on the left, after revealed
    img = rf(f"wipe/{j:03d}")
    t_in = eio(seg(f, 627, 642))
    render_card(c, img, UL.CMP_RENDER, UL.CMP_SRC, 1.0)
    pos = move_value("wipe", j)
    xs = UL.CMP_RENDER[0] + (UL.CMP_RENDER[2] - UL.CMP_RENDER[0]) * ((pos * W0 - UL.CMP_SRC[0]) /
                                                                        (UL.CMP_SRC[2] - UL.CMP_SRC[0]))
    # presentation guide on the real split position
    lt = seg(f, CMP["wipe"] - 6, CMP["wipe"] + 4)
    line(c, (xs, UL.CMP_RENDER[1]), (xs, UL.CMP_RENDER[3]), INK, 3, 0.85 * lt)
    fill(c, (xs - 30, (UL.CMP_RENDER[1] + UL.CMP_RENDER[3]) / 2 - 30, xs + 30, (UL.CMP_RENDER[1] + UL.CMP_RENDER[3]) / 2 + 30), INK, 0.9 * lt, radius=30)
    text(c, "SNAPSHOT", "mono", 28, UL.CMP_RENDER[0] + 36, UL.CMP_RENDER[1] + 64, INK, 0.9 * t_in, weight=520)
    text(c, "NIGHTFALL", "mono", 28, UL.CMP_RENDER[2] - 36, UL.CMP_RENDER[1] + 64, AMBER, 0.9 * t_in, weight=520,
         anchor="rs")
    u = ui(f"wipe/{min(j + LAG, n - 1):03d}")
    crect = ui_card(c, u, UL.CMP_UI, UL.WIPE_BOX, eout(seg(f, 630, 646)), anchor="tr")
    cx, cy = UL.cursor_on("wipe", j, crect, UL.WIPE_BOX)
    cursor(c, cx, cy, alpha=eout(seg(f, 630, 646)))


# -- 6. Close.
def shot_close(c, f):
    img = rf("look_Ember_Noir")
    t = eio(seg(f, 717, 745))
    c[:] = BASE
    src = lrect(UL.CMP_SRC, (0, 0, W0, H0), t)
    put(c, img, lrect(UL.CMP_RENDER, (0, 0, W0, H0), t), src)
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    shade = np.clip((g - 0.5) / 0.5, 0, 1) ** 1.3 * 0.85 * t
    c[:] = c * (1 - shade) + BG * shade
    text(c, "One render.", "display", 200, 120, 2150, INK, 1.0, reveal=seg(f, 728, 748))
    text(c, "Endless possibilities.", "display", 200, 120, 2340, LAV, 1.0, reveal=seg(f, 736, 756))
    a = seg(f, 748, 764)
    text(c, "Claude2Blender", "sans", 40, 120, 2560, INK, a, weight=600, track=0.02)
    w = width("Claude2Blender", "sans", 40, 600, 0.02)
    text(c, "0.8.3", "mono", 36, 120 + w + 24, 2560, AMBER, a, weight=500)
    text(c, "with Render Finish  ·  Free on GitHub", "sans", 36, 120 + w + 140, 2560, MUTE, a, weight=430)
    text(c, "Keegan O'Neill  ·  Ben Trost", "sans", 30, W0 - 120, 2560, MUTE, a, weight=430, anchor="rs")


def _later(fn):
    return lambda c, f: fn(c, f - PRE["n"])


SHOTS = [(0, 90, shot_intro), (90, 291, shot_relight), (291, 421, shot_enhance), (421, 557, shot_colour),
         (557, 557 + PRE["n"], shot_presets),
         (557 + PRE["n"], 627 + PRE["n"], _later(shot_looks)), (627 + PRE["n"], 717 + PRE["n"], _later(shot_compare)),
         (717 + PRE["n"], TOTAL, _later(shot_close))]


def frame(f):
    global BASE
    if BASE is None:
        BASE = base()
    c = BASE.copy()
    for a, b, fn in SHOTS:
        if a <= f < b:
            fn(c, f)
            break
    # gentle grain + dither so the dark gradients never band
    rng = np.random.default_rng(f)
    c += (rng.standard_normal((H, W, 1)).astype(np.float32) * 0.006)
    return np.clip(c, 0, 1)


def save(f):
    c = frame(f)
    out = (c * 255 + np.random.default_rng(f + 9).random((H, W, 3))).clip(0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(OUT, f"{f:04d}.png"), out[..., ::-1])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    args = sys.argv[3:]
    if args and args[0].startswith("frames="):
        fs = [int(x) for x in args[0][7:].split(",")]
    elif len(args) >= 2:
        fs = range(int(args[0]), int(args[1]))
    else:
        fs = range(TOTAL)
    for f in fs:
        save(f)
        print("FRAME", f, flush=True)
