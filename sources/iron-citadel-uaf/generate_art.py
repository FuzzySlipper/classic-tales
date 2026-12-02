#!/usr/bin/env python3
"""Generate original procedural 24-bit BMP sprites & backdrop for Iron Citadel UAF sample."""
import os
import struct

ROOT = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(ROOT, "Resources")
os.makedirs(RES, exist_ok=True)


def write_bmp24(path: str, width: int, height: int, pixels_rgb):
    row_stride = (width * 3 + 3) & ~3
    img_size = row_stride * height
    header = struct.pack(
        "<2sIHHI", b"BM", 54 + img_size, 0, 0, 54
    ) + struct.pack(
        "<IIIHHIIIIII", 40, width, height, 1, 24, 0, img_size, 2835, 2835, 0, 0
    )
    body = bytearray(img_size)
    for y in range(height):
        src_y = height - 1 - y
        for x in range(width):
            r, g, b = pixels_rgb[src_y * width + x]
            off = y * row_stride + x * 3
            body[off] = b
            body[off + 1] = g
            body[off + 2] = r
    with open(path, "wb") as f:
        f.write(header)
        f.write(body)


def make_sentinel():
    w, h = 32, 48
    px = [(18, 22, 32)] * (w * h)
    for y in range(h):
        for x in range(w):
            # Armored iron sentinel silhouette with glowing amber visor and halberd
            if 10 <= x <= 21 and 8 <= y <= 17:
                px[y * w + x] = (140, 148, 166)  # helm
            if 12 <= x <= 19 and 12 <= y <= 14:
                px[y * w + x] = (242, 186, 72)   # glowing visor
            if 8 <= x <= 23 and 18 <= y <= 34:
                px[y * w + x] = (108, 116, 134) if (x + y) % 2 == 0 else (92, 98, 114)  # cuirass
            if 11 <= x <= 20 and 21 <= y <= 29:
                px[y * w + x] = (186, 146, 72)   # bronze chest emblem
            if (9 <= x <= 14 or 17 <= x <= 22) and 35 <= y <= 45:
                px[y * w + x] = (78, 84, 98)     # greaves
            if x == 25 and 6 <= y <= 45:
                px[y * w + x] = (142, 100, 58)   # halberd shaft
            if 24 <= x <= 29 and 6 <= y <= 14:
                px[y * w + x] = (204, 212, 226)  # halberd blade
    write_bmp24(os.path.join(RES, "icon_iron_sentinel.bmp"), w, h, px)


def make_stalker():
    w, h = 32, 48
    px = [(20, 16, 22)] * (w * h)
    for y in range(h):
        for x in range(w):
            dx = x - 16
            dy = y - 28
            if dx * dx + dy * dy <= 90:
                px[y * w + x] = (176, 68, 44) if (x ^ y) & 2 else (138, 48, 34)
            if (x in (12, 13, 19, 20)) and 23 <= y <= 25:
                px[y * w + x] = (255, 224, 92)   # glowing eyes
            if 10 <= x <= 22 and 36 <= y <= 44 and x % 3 != 0:
                px[y * w + x] = (224, 134, 62)   # claws
    write_bmp24(os.path.join(RES, "icon_cinder_stalker.bmp"), w, h, px)


def make_gatehouse():
    w, h = 64, 48
    px = []
    for y in range(h):
        for x in range(w):
            if y < 16:
                px.append((28, 36, 58))          # night sky
            elif 16 <= x <= 48 and 14 <= y <= 42:
                # Stone archway + iron portcullis bars
                if (x - 16) % 6 == 0 or (y - 14) % 8 == 0:
                    px.append((66, 72, 86))
                else:
                    px.append((22, 24, 34))
            else:
                # Citadel masonry
                shade = 10 if ((x // 8 + y // 6) % 2 == 0) else 0
                px.append((94 + shade, 90 + shade, 98 + shade))
    write_bmp24(os.path.join(RES, "pic_gatehouse.bmp"), w, h, px)


if __name__ == "__main__":
    make_sentinel()
    make_stalker()
    make_gatehouse()
    print("Generated Iron Citadel BMP art in", RES)
