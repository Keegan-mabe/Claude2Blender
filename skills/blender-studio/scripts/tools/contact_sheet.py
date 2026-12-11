"""Contact sheet for approvals. Host Python with Pillow, not Blender.

    python contact_sheet.py <folder> <out.jpg> [glob=*.png] [cell_width=480]
"""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont


def main(src, out, pattern="*.png", cell=480):
    files = sorted(glob.glob(os.path.join(src, pattern)))
    if not files:
        raise SystemExit(f"No files match {pattern} in {src}")
    cols = min(5, len(files))
    height = cell * 9 // 16 + 28
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * height), (24, 24, 24))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", 16)
    except OSError:
        font = ImageFont.load_default()
    for i, f in enumerate(files):
        im = Image.open(f)
        if im.mode == "RGBA":
            grey = Image.new("RGB", im.size, (128, 128, 128))
            grey.paste(im, mask=im.split()[3])
            im = grey
        else:
            im = im.convert("RGB")
        im.thumbnail((cell - 8, height - 34))
        x, y = (i % cols) * cell, (i // cols) * height
        sheet.paste(im, (x + (cell - im.width) // 2, y + 4))
        draw.text((x + 6, y + height - 24), os.path.splitext(os.path.basename(f))[0], fill=(230, 230, 230), font=font)
    sheet.save(out, quality=88)
    print("SHEET", out, len(files))


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], *(a[2:3] or ["*.png"]), *[int(v) for v in a[3:4]])
