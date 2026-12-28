"""Callouts on finished stills, any aspect ratio. Python + Pillow, no Blender.

    python callout_stills.py boards.json [name ...]

boards.json:
{
  "font_title": "IBMPlexSans-SemiBold.ttf", "font_body": "IBMPlexSans-Regular.ttf",
  "boards": [{
    "name": "features", "image": "in.png", "out": "out.png",
    "ink": "dark" | "light",                      dark text for light sets, white text for dark sets
    "heading": "Key features", "sub": "One line.", "heading_at": [200, 170],
    "footer": ["optional", "lines"], "footer_at": [160, 2000],
    "specs": [{"value": "USB-C", "label": "Wired"}], "specs_at": [160, 2700],
    "arrows": [{"line": [[x0, y0], [x1, y1]]}, {"arc": [cx, cy, radius, start_deg, end_deg]}],
    "callouts": [{"title": "Wrist rest", "lines": ["Raised dots."],
                  "at": [500, 1400], "align": "left" | "right", "dot": [1650, 1880]}]
  }]
}
All positions are source-image pixels. `at` is the top-left of the text block (top-right when align is right).
Relative image paths are resolved from the JSON file's folder. Sizes scale with the image's long side.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SS = 2  # draw at 2x, shrink for smooth lines


def board(cfg, b, root):
    path = lambda p: p if os.path.isabs(p) else os.path.join(root, p)
    img = Image.open(path(b["image"])).convert("RGB")
    W, H = img.size
    u = max(W, H) / 3840 * SS
    light = b.get("ink", "light") == "light"
    ink = (255, 255, 255, 255) if light else (24, 24, 26, 255)
    soft = ink[:3] + (205,)
    ft = lambda size: ImageFont.truetype(path(cfg["font_title"]), int(size * u))
    fb = lambda size: ImageFont.truetype(path(cfg["font_body"]), int(size * u))
    over = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    boxes = []

    if b.get("heading"):
        x, y = (v * SS for v in b["heading_at"])
        d.text((x, y), b["heading"], font=ft(104), fill=ink)
        if b.get("sub"):
            d.text((x, y + 140 * u), b["sub"], font=fb(52), fill=soft)

    for c in b["callouts"]:
        title, body = ft(62), fb(45)
        lines = c.get("lines", [])
        width = max([d.textlength(c["title"], font=title)] + [d.textlength(s, font=body) for s in lines])
        x, y = (v * SS for v in c["at"])
        if c.get("align") == "right":
            x -= width
        rule = y + 84 * u
        height = 104 * u + 60 * u * len(lines)
        boxes.append((c["title"], (x, y, x + width, y + height)))
        at_x = lambda s, f: x + width - d.textlength(s, font=f) if c.get("align") == "right" else x
        d.text((at_x(c["title"], title), y), c["title"], font=title, fill=ink)
        for i, s in enumerate(lines):
            d.text((at_x(s, body), rule + (22 + 60 * i) * u), s, font=body, fill=soft)
        px, py = (v * SS for v in c["dot"])
        near = x if abs(px - x) < abs(px - x - width) else x + width
        lw = max(int(5 * u), 1)
        d.line([(x, rule), (x + width, rule)], fill=ink, width=lw)
        d.line([(near, rule), (px, py)], fill=ink, width=lw)
        r = 15 * u
        d.ellipse((px - r, py - r, px + r, py + r), fill=ink)

    def head(tip, back, size):
        """Arrowhead at `tip`, pointing away from `back`."""
        dx, dy = tip[0] - back[0], tip[1] - back[1]
        n = math.hypot(dx, dy) or 1
        dx, dy = dx / n, dy / n
        bx, by = tip[0] - dx * size, tip[1] - dy * size
        d.polygon([tip, (bx - dy * size * 0.6, by + dx * size * 0.6), (bx + dy * size * 0.6, by - dx * size * 0.6)], fill=ink)

    for a in b.get("arrows", []):
        w, size = max(int(9 * u), 1), 34 * u
        if "line" in a:
            p, q = ((x * SS, y * SS) for x, y in a["line"])
            n = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
            stop = (q[0] - (q[0] - p[0]) / n * size * 0.8, q[1] - (q[1] - p[1]) / n * size * 0.8)
            d.line([p, stop], fill=ink, width=w)
            head(q, p, size)
        else:  # arc: [cx, cy, radius, start_deg, end_deg], clockwise from 3 o'clock, heads at both ends
            cx, cy, r = (v * SS for v in a["arc"][:3])
            a0, a1 = a["arc"][3:5]
            pt = lambda deg: (cx + r * math.cos(math.radians(deg)), cy + r * math.sin(math.radians(deg)))
            trim = math.degrees(size * 0.8 / r)
            d.line([pt(a0 + trim + (a1 - a0 - 2 * trim) * i / 90) for i in range(91)], fill=ink, width=w, joint="curve")
            head(pt(a1), pt(a1 - trim * 1.2), size)
            head(pt(a0), pt(a0 + trim * 1.2), size)

    if b.get("specs"):  # a row of big values with a small label under each, for facts with no single part to point at
        x, y = (v * SS for v in b["specs_at"])
        for item in b["specs"]:
            d.text((x, y), item["value"], font=ft(70), fill=ink)
            d.text((x, y + 96 * u), item["label"], font=fb(45), fill=soft)
            x += max(d.textlength(item["value"], font=ft(70)), d.textlength(item["label"], font=fb(45))) + 190 * u

    if b.get("footer"):
        x, y = (v * SS for v in b["footer_at"])
        for i, s in enumerate(b["footer"]):
            d.text((x, y + 60 * u * i), s, font=fb(42), fill=soft)

    for name, (x0, y0, x1, y1) in boxes:
        if x0 < 0 or y0 < 0 or x1 > W * SS or y1 > H * SS:
            print("WARNING text leaves the frame:", name)
    for i, (a, p) in enumerate(boxes):
        for c, q in boxes[i + 1:]:
            if p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]:
                print("WARNING text overlaps:", a, "/", c)

    over = over.resize((W, H), Image.LANCZOS)
    alpha = over.getchannel("A").filter(ImageFilter.GaussianBlur(10 * u / SS))
    shade = Image.new("RGB", (W, H), (0, 0, 0) if light else (255, 255, 255))
    img = Image.composite(shade, img, alpha.point(lambda v: int(min(v * 1.6, 255) * (0.65 if light else 0.5))))
    img.paste(over, (0, 0), over)
    os.makedirs(os.path.dirname(path(b["out"])) or ".", exist_ok=True)
    img.save(path(b["out"]))
    print("wrote", path(b["out"]), img.size)


if __name__ == "__main__":
    spec = sys.argv[1]
    cfg = json.load(open(spec, encoding="utf-8"))
    for item in cfg["boards"]:
        if len(sys.argv) < 3 or item["name"] in sys.argv[2:]:
            board(cfg, item, os.path.dirname(os.path.abspath(spec)))
