"""3D LUTs as 2D strip images, plus the built-in lens dirt texture.

Strip layout (N = cube size): width N*N, height N. Pixel (x = b*N + r, y = g)
holds the output colour for input (r, g, b). The node tree samples two blue
slices with bilinear filtering and blends them, which is trilinear lookup.
"""
import os

import bpy
import numpy as np

N_BUILTIN = 33


def _grid(n):
    v = np.linspace(0.0, 1.0, n, dtype=np.float32)
    b, g, r = np.meshgrid(v, v, v, indexing="ij")  # [b, g, r]
    return np.stack([r, g, b], axis=-1)  # shape (b, g, r, 3)


def _luma(c):
    return (c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722)[..., None]


def _scurve(x, k):
    # contrast around 0.5 that keeps 0 and 1 fixed
    return np.clip(0.5 + (x - 0.5) * k - (k - 1) * 4 * (x - 0.5) ** 3, 0, 1)


def _sat(c, s):
    y = _luma(c)
    return y + (c - y) * s


def warm_film(c):
    c = _scurve(c, 1.15)
    y = _luma(c)
    c = c + np.array([0.05, 0.015, -0.04]) * y
    c = c * 0.96 + 0.025
    return _sat(c, 0.92)


def teal_orange(c):
    y = _luma(c)
    shadow = np.clip(1 - y * 2, 0, 1)
    high = np.clip(y * 2 - 0.6, 0, 1)
    c = c + shadow * np.array([-0.06, 0.02, 0.06]) + high * np.array([0.07, 0.015, -0.06])
    c = c + (y - _luma(c))  # keep brightness
    return _scurve(_sat(c, 1.1), 1.1)


def clean(c):
    c = _scurve(c, 1.08)
    c = c + np.array([-0.01, 0.0, 0.015])
    return _sat(c, 0.95)


def bleach(c):
    y = _luma(c)
    c = c * 0.55 + y * 0.45
    return _scurve(c, 1.35)


def matte(c):
    c = _sat(c, 0.85)
    y = _luma(c)
    shadow = np.clip(1 - y * 2.5, 0, 1)
    c = c + shadow * np.array([-0.02, 0.025, 0.02])
    c = 0.06 + c * 0.88  # faded blacks, soft whites
    return _scurve(c, 1.05)


BUILTIN_FUNCS = {"WARM_FILM": warm_film, "TEAL_ORANGE": teal_orange, "CLEAN": clean,
                 "BLEACH": bleach, "MATTE": matte}


def parse_cube(path):
    n = None
    rows = []
    with open(path, encoding="utf-8", errors="ignore") as f:
        for line in f:
            s = line.strip()
            if not s or s[0] == "#":
                continue
            head = s.split()[0].upper()
            if head == "LUT_3D_SIZE":
                n = int(s.split()[1])
            elif head in {"TITLE", "DOMAIN_MIN", "DOMAIN_MAX", "LUT_1D_SIZE", "LUT_3D_INPUT_RANGE"}:
                if head == "LUT_1D_SIZE":
                    raise ValueError("1D LUTs are not supported, use a 3D .cube")
            else:
                try:
                    rows.append([float(x) for x in s.split()[:3]])
                except ValueError:
                    pass
    if not n or len(rows) != n ** 3:
        raise ValueError(f"Not a valid 3D .cube file ({len(rows)} rows, size {n})")
    # .cube order: r fastest, then g, then b
    return np.asarray(rows, dtype=np.float32).reshape(n, n, n, 3)


def _strip_image(name, data):
    n = data.shape[0]
    strip = data.transpose(1, 0, 2, 3).reshape(n, n * n, 3)  # rows = g, cols = b*n + r
    rgba = np.concatenate([strip, np.ones((n, n * n, 1), np.float32)], axis=-1)
    img = bpy.data.images.get(name)
    if img and (img.size[0] != n * n or img.size[1] != n):
        bpy.data.images.remove(img)
        img = None
    if img is None:
        img = bpy.data.images.new(name, n * n, n, alpha=True, float_buffer=True)
    img.colorspace_settings.is_data = True
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()
    img.use_fake_user = False
    return img, n


def lut_image(kind, path=""):
    """Return (image, size) for a LUT choice, building it on first use."""
    if kind in BUILTIN_FUNCS:
        name = f"RF LUT {kind}"
        img = bpy.data.images.get(name)
        if img:
            return img, img.size[1]
        data = np.clip(BUILTIN_FUNCS[kind](_grid(N_BUILTIN)), 0, 1).astype(np.float32)
        return _strip_image(name, data)
    if kind == "CUSTOM" and path:
        p = bpy.path.abspath(path)
        name = f"RF LUT {os.path.basename(p)}"
        img = bpy.data.images.get(name)
        if img and img.get("rf_src") == p:
            return img, img.size[1]
        img, n = _strip_image(name, parse_cube(p))
        img["rf_src"] = p
        return img, n
    return None, 0


def identity_cube(n=17):
    return _grid(n)


def write_cube(path, data, title="Render Finish"):
    n = data.shape[0]
    with open(path, "w") as f:
        f.write(f'TITLE "{title}"\nLUT_3D_SIZE {n}\n')
        for row in data.reshape(-1, 3):
            f.write(f"{row[0]:.6f} {row[1]:.6f} {row[2]:.6f}\n")


# ------------------------------------------------------------------ lens dirt

def dirt_image(path=""):
    if path:
        p = bpy.path.abspath(path)
        img = bpy.data.images.load(p, check_existing=True)
        return img
    img = bpy.data.images.get("RF Lens Dirt")
    if img:
        return img
    size = 1024
    rng = np.random.default_rng(7)
    acc = np.zeros((size, size), np.float32)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    # soft round smudges of several sizes
    for _ in range(140):
        r = rng.uniform(6, 70)
        cx, cy = rng.uniform(0, size, 2)
        x0, x1 = int(max(cx - 3 * r, 0)), int(min(cx + 3 * r, size))
        y0, y1 = int(max(cy - 3 * r, 0)), int(min(cy + 3 * r, size))
        if x1 <= x0 or y1 <= y0:
            continue
        d2 = (xx[y0:y1, x0:x1] - cx) ** 2 + (yy[y0:y1, x0:x1] - cy) ** 2
        ring = rng.uniform(0, 1) < 0.35
        blob = np.exp(-d2 / (2 * (r * 0.6) ** 2))
        if ring:  # dried droplet edge
            blob = blob * np.clip(np.sqrt(d2) / r, 0, 1) ** 3
        acc[y0:y1, x0:x1] += blob * rng.uniform(0.15, 0.6)
    # a few wipe streaks
    for _ in range(6):
        ang = rng.uniform(0, np.pi)
        off = rng.uniform(-size / 2, size / 2)
        d = np.abs((xx - size / 2) * np.sin(ang) - (yy - size / 2) * np.cos(ang) - off)
        acc += np.exp(-(d / rng.uniform(8, 30)) ** 2) * rng.uniform(0.05, 0.15)
    acc = np.clip(acc, 0, 1) * 0.9 + 0.03
    rgba = np.stack([acc, acc * 0.98, acc * 0.95, np.ones_like(acc)], axis=-1)
    img = bpy.data.images.new("RF Lens Dirt", size, size, alpha=True, float_buffer=False)
    img.colorspace_settings.is_data = True
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()
    return img
