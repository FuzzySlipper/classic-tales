#!/usr/bin/env python3
"""
Deterministic pixel-art generator for eob-art (Beneath the Floating Eye).
Produces crisp 16-bit VGA-style sewer & crypt wall_sets (512x128) and
32x32 monster/prop sprites with transparent backgrounds.
"""
from __future__ import annotations

import math
import os
import random
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WALLS_DIR = os.path.join(ROOT, "walls")
SPRITES_DIR = os.path.join(ROOT, "sprites")


def clamp(v: int) -> int:
    return max(0, min(255, int(v)))


def jitter(rgb: tuple[int, int, int], rng: random.Random, amt: int = 8) -> tuple[int, int, int, int]:
    d = rng.randint(-amt, amt)
    return (clamp(rgb[0] + d), clamp(rgb[1] + d), clamp(rgb[2] + d), 255)


def draw_bricks(
    img: Image.Image,
    ox: int,
    base_rgb: tuple[int, int, int],
    mortar_rgb: tuple[int, int, int],
    moss_rgb: tuple[int, int, int] | None,
    seed: int,
    accent_rgb: tuple[int, int, int] | None = None,
) -> None:
    rng = random.Random(seed)
    px = img.load()
    rows = 8
    rh = 128 // rows
    for y in range(128):
        for x in range(128):
            px[ox + x, y] = (*mortar_rgb, 255)

    for r in range(rows):
        y0 = r * rh
        offset = 16 if r % 2 == 1 else 0
        bw = 32
        for c in range(-1, 5):
            x0 = c * bw + offset
            shade = rng.randint(-12, 12)
            brick = (clamp(base_rgb[0] + shade), clamp(base_rgb[1] + shade), clamp(base_rgb[2] + shade))
            for by in range(y0 + 2, min(128, y0 + rh - 1)):
                for bx in range(max(0, x0 + 2), min(128, x0 + bw - 1)):
                    c_rgb = list(brick)
                    # Top-left bevel highlight, bottom-right shadow
                    if by == y0 + 2 or bx == x0 + 2:
                        c_rgb = [clamp(v + 18) for v in c_rgb]
                    elif by == y0 + rh - 2 or bx == x0 + bw - 2:
                        c_rgb = [clamp(v - 20) for v in c_rgb]
                    else:
                        n = rng.randint(-6, 6)
                        c_rgb = [clamp(v + n) for v in c_rgb]
                    px[ox + bx, by] = (c_rgb[0], c_rgb[1], c_rgb[2], 255)

    # Damp moss / lichen patches along sewer joints or runic trim in crypt
    if moss_rgb is not None:
        for _ in range(14):
            mx = rng.randint(6, 120)
            my = rng.randint(10, 118)
            for dy in range(-5, 6):
                for dx in range(-7, 8):
                    if dx * dx * 0.6 + dy * dy <= rng.randint(8, 22):
                        tx, ty = mx + dx, my + dy
                        if 0 <= tx < 128 and 0 <= ty < 128:
                            px[ox + tx, ty] = jitter(moss_rgb, rng, 10)
    if accent_rgb is not None:
        # Carved runic frieze band across upper wall
        for x in range(128):
            px[ox + x, 14] = (*accent_rgb, 255)
            px[ox + x, 26] = (*accent_rgb, 255)
            if (x // 4) % 2 == 0:
                px[ox + x, 18] = (*accent_rgb, 255)
                px[ox + x, 22] = (*accent_rgb, 255)
            if x % 16 in (6, 7, 8, 9):
                for ry in range(17, 24):
                    px[ox + x, ry] = (*accent_rgb, 255)


def make_sewer_wallset() -> Image.Image:
    img = Image.new("RGBA", (512, 128), (24, 28, 26, 255))
    rng = random.Random(1991)

    # 0: Mossy damp sewer brickwork wall
    draw_bricks(img, 0, (78, 86, 82), (32, 36, 34), (48, 84, 52), seed=101)
    # Add an arched dark drainage grate inset in the lower wall
    d = ImageDraw.Draw(img)
    d.rectangle([48, 84, 80, 124], fill=(18, 24, 22, 255), outline=(44, 48, 46, 255), width=2)
    for bx in range(54, 78, 6):
        d.line([bx, 86, bx, 122], fill=(64, 70, 74, 255), width=2)

    # 1: Iron sewer portcullis / barred gate door (x=128..255)
    draw_bricks(img, 128, (74, 82, 78), (30, 34, 32), (46, 78, 48), seed=102)
    d.rectangle([128 + 18, 12, 128 + 110, 127], fill=(16, 18, 20, 255), outline=(56, 62, 66, 255), width=4)
    # Heavy iron portcullis bars + crossbeams
    for bx in range(128 + 26, 128 + 106, 12):
        d.rectangle([bx, 16, bx + 4, 126], fill=(92, 98, 106, 255))
        d.line([bx, 16, bx, 126], fill=(134, 140, 148, 255), width=1)
    for by in (34, 68, 102):
        d.rectangle([128 + 20, by, 128 + 108, by + 6], fill=(78, 84, 92, 255))
        for rx in range(128 + 28, 128 + 106, 12):
            d.rectangle([rx, by + 2, rx + 2, by + 4], fill=(158, 164, 170, 255))
    # Brass padlock ring
    d.ellipse([128 + 90, 62, 128 + 102, 74], fill=(188, 146, 48, 255), outline=(88, 62, 18, 255), width=2)

    # 2: Wet flagstone sewer floor with subtle water channel (x=256..383)
    draw_bricks(img, 256, (62, 68, 66), (26, 30, 30), (38, 64, 48), seed=103)
    # Dark wet drainage seam down the center
    d.rectangle([256 + 56, 0, 256 + 72, 127], fill=(32, 48, 52, 255))
    for y in range(4, 128, 12):
        d.line([256 + 60, y, 256 + 68, y + 3], fill=(64, 96, 102, 255), width=1)

    # 3: Dark vaulted sewer ceiling (x=384..511)
    draw_bricks(img, 384, (44, 48, 48), (20, 22, 24), None, seed=104)
    for bx in (384 + 24, 384 + 100):
        d.rectangle([bx, 0, bx + 8, 127], fill=(30, 32, 34, 255))

    return img


def make_crypt_wallset() -> Image.Image:
    img = Image.new("RGBA", (512, 128), (22, 20, 30, 255))
    d = ImageDraw.Draw(img)

    # 0: Ancient carved indigo-slate crypt stonework with bronze runic frieze
    draw_bricks(img, 0, (66, 64, 86), (28, 26, 38), None, seed=201, accent_rgb=(132, 108, 68))

    # 1: Bronze-studded ancient sanctum door (x=128..255)
    draw_bricks(img, 128, (64, 62, 84), (26, 24, 36), None, seed=202, accent_rgb=(132, 108, 68))
    d.rectangle([128 + 20, 14, 128 + 108, 127], fill=(56, 38, 28, 255), outline=(148, 118, 64, 255), width=4)
    for vx in range(128 + 34, 128 + 102, 16):
        d.line([vx, 18, vx, 125], fill=(38, 24, 18, 255), width=2)
    for hy in (38, 72, 104):
        d.rectangle([128 + 24, hy, 128 + 104, hy + 6], fill=(136, 104, 52, 255))
    # Glowing eye sigil embossed on the sanctum door
    d.ellipse([128 + 48, 52, 128 + 80, 74], fill=(104, 44, 128, 255), outline=(210, 174, 82, 255), width=2)
    d.ellipse([128 + 59, 57, 128 + 69, 69], fill=(245, 206, 78, 255))
    d.rectangle([128 + 63, 59, 128 + 65, 67], fill=(24, 12, 28, 255))

    # 2: Dark basalt inlaid crypt floor (x=256..383)
    draw_bricks(img, 256, (52, 50, 68), (22, 20, 32), None, seed=203)
    d.rectangle([256 + 8, 8, 256 + 120, 120], outline=(88, 76, 56, 255), width=2)

    # 3: Deep vaulted crypt ceiling (x=384..511)
    draw_bricks(img, 384, (36, 34, 48), (16, 14, 24), None, seed=204)
    d.line([384, 64, 511, 64], fill=(78, 66, 48, 255), width=4)

    return img


def sprite_canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def make_kobold(slinger: bool = False) -> Image.Image:
    img, d = sprite_canvas()
    scale = (164, 92, 54, 255) if not slinger else (144, 82, 56, 255)
    dark = (96, 48, 26, 255)
    # Shadow
    d.ellipse([8, 27, 24, 31], fill=(10, 12, 12, 130))
    # Legs & tunic
    d.rectangle([11, 22, 14, 28], fill=dark)
    d.rectangle([18, 22, 21, 28], fill=dark)
    d.rectangle([10, 14, 22, 23], fill=(92, 74, 52, 255), outline=(44, 34, 22, 255))
    # Snouted head + horns
    d.ellipse([10, 7, 21, 15], fill=scale, outline=dark)
    d.rectangle([7, 10, 12, 14], fill=scale)  # snout facing left
    d.line([16, 7, 19, 4], fill=(210, 198, 168, 255), width=2)
    d.point((11, 10), fill=(255, 220, 64, 255))  # bright eye
    if slinger:
        # Hood & swinging sling
        d.arc([9, 5, 22, 15], 180, 360, fill=(68, 86, 58, 255), width=2)
        d.line([9, 16, 4, 8], fill=(168, 132, 84, 255), width=2)
        d.ellipse([2, 6, 7, 11], fill=(198, 198, 206, 255), outline=(88, 88, 96, 255))
    else:
        # Rusty spear & buckler
        d.line([4, 6, 24, 24], fill=(124, 88, 52, 255), width=2)
        d.polygon([(2, 4), (7, 5), (5, 9)], fill=(196, 204, 212, 255))
        d.ellipse([17, 15, 24, 23], fill=(120, 84, 46, 255), outline=(188, 160, 96, 255))
    return img


def make_sewer_slime() -> Image.Image:
    img, d = sprite_canvas()
    d.ellipse([5, 26, 27, 31], fill=(10, 22, 12, 140))
    # Translucent emerald-acid mound
    d.ellipse([5, 13, 27, 29], fill=(54, 164, 72, 230), outline=(24, 92, 38, 255), width=2)
    d.ellipse([8, 10, 24, 24], fill=(78, 202, 92, 220))
    # Glossy bubbles & glowing core
    d.ellipse([10, 13, 15, 17], fill=(178, 250, 148, 240))
    d.ellipse([18, 17, 22, 21], fill=(154, 238, 128, 220))
    d.ellipse([13, 20, 16, 23], fill=(220, 255, 172, 240))
    return img


def make_skeleton(archer: bool = False) -> Image.Image:
    img, d = sprite_canvas()
    bone = (224, 218, 200, 255)
    shade = (148, 140, 124, 255)
    d.ellipse([8, 27, 24, 31], fill=(10, 10, 14, 140))
    # Legs & ribcage
    d.line([13, 20, 12, 28], fill=bone, width=2)
    d.line([19, 20, 20, 28], fill=bone, width=2)
    d.rectangle([12, 12, 20, 20], fill=(38, 34, 46, 255), outline=bone)
    for ry in (14, 16, 18):
        d.line([13, ry, 19, ry], fill=bone, width=1)
    # Skull & eyes
    d.ellipse([11, 4, 21, 12], fill=bone, outline=shade)
    d.point((13, 8), fill=(255, 64, 48, 255))
    d.point((16, 8), fill=(255, 64, 48, 255))
    if archer:
        # Curved bone bow + arrow
        d.arc([3, 7, 15, 25], 90, 270, fill=(214, 198, 162, 255), width=2)
        d.line([9, 8, 9, 24], fill=(168, 168, 176, 255), width=1)
        d.line([4, 16, 17, 16], fill=(240, 216, 132, 255), width=1)
    else:
        # Scimitar & rusted shield
        d.arc([2, 6, 14, 20], 110, 250, fill=(204, 212, 224, 255), width=2)
        d.ellipse([18, 13, 25, 22], fill=(82, 62, 54, 255), outline=(168, 132, 74, 255))
    return img


def make_rook_stalker() -> Image.Image:
    img, d = sprite_canvas()
    d.ellipse([7, 27, 25, 31], fill=(8, 8, 14, 150))
    # Midnight-blue feathered cloak
    d.polygon([(16, 9), (7, 27), (25, 27)], fill=(38, 42, 66, 255), outline=(18, 20, 34, 255))
    d.polygon([(16, 11), (10, 26), (22, 26)], fill=(54, 58, 88, 255))
    # Raven head & sharp golden beak facing left
    d.ellipse([11, 5, 21, 13], fill=(26, 28, 40, 255), outline=(72, 76, 108, 255))
    d.polygon([(6, 9), (12, 7), (12, 11)], fill=(218, 172, 68, 255))
    d.point((13, 8), fill=(255, 216, 78, 255))
    # Gleaming curved dagger
    d.line([5, 16, 12, 19], fill=(212, 224, 240, 255), width=2)
    return img


def make_floating_eye_tyrant() -> Image.Image:
    img, d = sprite_canvas()
    # Hover shadow below
    d.ellipse([8, 28, 24, 31], fill=(18, 8, 24, 120))
    # 6 sinuous eyestalks radiating from upper body
    stalks = [
        ((10, 11), (4, 5), (96, 238, 255, 255)),
        ((13, 9), (9, 3), (255, 84, 62, 255)),
        ((16, 8), (16, 2), (255, 214, 72, 255)),
        ((19, 9), (23, 3), (96, 238, 255, 255)),
        ((22, 11), (28, 6), (255, 84, 62, 255)),
        ((24, 15), (29, 13), (220, 104, 255, 255)),
    ]
    for (x0, y0), (x1, y1), glow in stalks:
        d.line([x0, y0, x1, y1], fill=(124, 46, 108, 255), width=2)
        d.ellipse([x1 - 2, y1 - 2, x1 + 2, y1 + 2], fill=glow, outline=(42, 14, 48, 255))
    # Main floating violet-crimson orb body
    d.ellipse([7, 9, 25, 26], fill=(138, 42, 86, 255), outline=(66, 18, 48, 255), width=2)
    d.ellipse([9, 11, 23, 24], fill=(168, 56, 104, 255))
    # Giant central glowing eye
    d.ellipse([10, 11, 21, 19], fill=(246, 238, 212, 255), outline=(72, 20, 48, 255))
    d.ellipse([12, 12, 19, 18], fill=(248, 188, 38, 255))
    d.rectangle([15, 13, 16, 17], fill=(22, 8, 24, 255))
    d.point((13, 13), fill=(255, 255, 255, 255))
    # Fanged maw below eye
    d.arc([10, 18, 22, 24], 0, 180, fill=(32, 8, 20, 255), width=3)
    for tx in (12, 15, 18, 20):
        d.point((tx, 21), fill=(242, 236, 220, 255))
    return img


def make_brazier() -> Image.Image:
    img, d = sprite_canvas()
    d.ellipse([9, 26, 23, 30], fill=(12, 10, 10, 140))
    # Iron tripod bowl
    d.line([12, 19, 10, 28], fill=(64, 66, 74, 255), width=2)
    d.line([20, 19, 22, 28], fill=(64, 66, 74, 255), width=2)
    d.polygon([(8, 15), (24, 15), (21, 21), (11, 21)], fill=(78, 82, 92, 255), outline=(38, 40, 46, 255))
    # Warm dancing flame
    d.polygon([(11, 15), (16, 4), (21, 15)], fill=(244, 118, 32, 255))
    d.polygon([(13, 15), (16, 8), (19, 15)], fill=(255, 224, 96, 255))
    return img


def make_gem_pedestal() -> Image.Image:
    img, d = sprite_canvas()
    d.ellipse([8, 26, 24, 30], fill=(10, 10, 14, 140))
    d.rectangle([11, 12, 21, 27], fill=(112, 114, 122, 255), outline=(54, 56, 64, 255))
    d.rectangle([9, 9, 23, 13], fill=(138, 140, 148, 255), outline=(58, 60, 68, 255))
    d.rectangle([9, 25, 23, 28], fill=(92, 94, 102, 255), outline=(48, 50, 58, 255))
    # Glowing emerald-cyan gem recess
    d.polygon([(16, 4), (20, 8), (16, 12), (12, 8)], fill=(76, 228, 196, 255), outline=(22, 94, 82, 255))
    return img


def make_scepter_altar() -> Image.Image:
    img, d = sprite_canvas()
    d.ellipse([6, 26, 26, 31], fill=(14, 10, 22, 150))
    # Stepped ancient stone altar
    d.rectangle([7, 23, 25, 28], fill=(82, 78, 104, 255), outline=(42, 38, 58, 255))
    d.rectangle([10, 16, 22, 24], fill=(104, 98, 128, 255), outline=(48, 44, 66, 255))
    # Radiant Scepter of the Deep hovering above altar
    d.line([16, 16, 16, 5], fill=(238, 196, 68, 255), width=2)
    d.ellipse([12, 2, 20, 10], fill=(92, 236, 255, 255), outline=(248, 216, 98, 255), width=2)
    d.point((15, 5), fill=(255, 255, 255, 255))
    return img


def main() -> None:
    os.makedirs(WALLS_DIR, exist_ok=True)
    os.makedirs(SPRITES_DIR, exist_ok=True)

    make_sewer_wallset().save(os.path.join(WALLS_DIR, "sewer_brick.png"))
    make_crypt_wallset().save(os.path.join(WALLS_DIR, "ancient_crypt.png"))

    make_kobold(False).save(os.path.join(SPRITES_DIR, "kobold.png"))
    make_kobold(True).save(os.path.join(SPRITES_DIR, "kobold_slinger.png"))
    make_sewer_slime().save(os.path.join(SPRITES_DIR, "sewer_slime.png"))
    make_skeleton(False).save(os.path.join(SPRITES_DIR, "skeleton.png"))
    make_skeleton(True).save(os.path.join(SPRITES_DIR, "bone_archer.png"))
    make_rook_stalker().save(os.path.join(SPRITES_DIR, "rook_stalker.png"))
    make_floating_eye_tyrant().save(os.path.join(SPRITES_DIR, "floating_eye_tyrant.png"))

    make_brazier().save(os.path.join(SPRITES_DIR, "brazier.png"))
    make_gem_pedestal().save(os.path.join(SPRITES_DIR, "gem_pedestal.png"))
    make_scepter_altar().save(os.path.join(SPRITES_DIR, "scepter_altar.png"))
    print("Generated eob-art wall_sets and sprites cleanly.")


if __name__ == "__main__":
    main()
