#!/usr/bin/env python3
"""
Procedural 16-bit VGA pixel art generator for darkpools-art
(Citadel of the Dark Pools — Gold Box / Pools of Darkness-keyed tactical gauntlet).
"""
from __future__ import annotations

import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WALLS_DIR = os.path.join(ROOT, "walls")
SPRITES_DIR = os.path.join(ROOT, "sprites")


def make_obsidian_wallset() -> Image.Image:
    """512x128 wall_set atlas: [wall | door | floor | ceiling] for Obsidian Citadel."""
    img = Image.new("RGBA", (512, 128), (18, 16, 26, 255))
    d = ImageDraw.Draw(img)

    # 1. Wall (0..128): dark obsidian ashlar blocks with violet-crimson arcane frieze
    d.rectangle([0, 0, 127, 127], fill=(24, 22, 34, 255))
    for row in range(8):
        y = row * 16
        offset = 16 if row % 2 else 0
        for col in range(-1, 5):
            x = col * 32 + offset
            shade = 34 + ((row * 5 + col * 7) % 12)
            d.rectangle([x + 1, y + 1, x + 30, y + 14], fill=(shade, shade - 2, shade + 12, 255))
            d.line([x + 1, y + 1, x + 30, y + 1], fill=(shade + 16, shade + 14, shade + 28, 255))
            d.line([x + 1, y + 14, x + 30, y + 14], fill=(16, 14, 24, 255))
    # Glowing arcane violet/crimson rune frieze band
    d.rectangle([0, 18, 127, 25], fill=(38, 22, 54, 255))
    for rx in range(6, 124, 16):
        d.polygon([(rx, 21), (rx + 4, 19), (rx + 8, 21), (rx + 4, 24)], fill=(188, 62, 216, 255))
        d.point((rx + 4, 21), fill=(255, 196, 242, 255))

    # 2. Door (128..256): iron-bound obsidian vault gate with crimson sigil
    d.rectangle([128, 0, 255, 127], fill=(22, 20, 32, 255))
    d.rectangle([144, 14, 239, 127], fill=(42, 38, 52, 255), outline=(18, 16, 24, 255), width=3)
    for px in range(152, 234, 16):
        d.line([px, 18, px, 126], fill=(28, 26, 38, 255), width=2)
    for py in (36, 78, 114):
        d.rectangle([146, py, 237, py + 6], fill=(74, 72, 88, 255), outline=(22, 20, 28, 255))
    d.ellipse([180, 50, 204, 74], fill=(156, 28, 64, 255), outline=(226, 178, 72, 255), width=2)
    d.ellipse([188, 58, 196, 66], fill=(252, 112, 138, 255))

    # 3. Floor (256..384): polished basalt flagstones with subtle violet mortar seams
    d.rectangle([256, 0, 383, 127], fill=(18, 16, 26, 255))
    for gy in range(0, 128, 32):
        for gx in range(256, 384, 32):
            v = 30 + ((gx // 32 + gy // 32) % 2) * 6
            d.rectangle([gx + 2, gy + 2, gx + 30, gy + 30], fill=(v, v, v + 10, 255))
            d.rectangle([gx + 3, gy + 3, gx + 29, gy + 29], outline=(v + 8, v + 6, v + 18, 255))

    # 4. Ceiling (384..512): ribbed obsidian vaulting
    d.rectangle([384, 0, 511, 127], fill=(14, 12, 20, 255))
    for cy in range(0, 128, 16):
        d.line([384, cy, 511, cy], fill=(28, 24, 40, 255), width=2)
    for cx in range(384, 512, 32):
        d.line([cx, 0, cx, 127], fill=(32, 28, 46, 255), width=2)
    return img


def make_muster_wallset() -> Image.Image:
    """512x128 wall_set atlas for the warm torchlit Muster Outpost."""
    img = Image.new("RGBA", (512, 128), (36, 30, 24, 255))
    d = ImageDraw.Draw(img)

    # Wall: warm dressed sandstone blocks with crimson-gold war banner band
    for row in range(8):
        y = row * 16
        offset = 16 if row % 2 else 0
        for col in range(-1, 5):
            x = col * 32 + offset
            shade = 96 + ((row * 3 + col * 5) % 14)
            d.rectangle([x + 1, y + 1, x + 30, y + 14], fill=(shade, shade - 12, shade - 26, 255))
            d.line([x + 1, y + 1, x + 30, y + 1], fill=(shade + 18, shade + 6, shade - 8, 255))
    d.rectangle([0, 20, 127, 25], fill=(146, 38, 38, 255))
    d.line([0, 20, 127, 20], fill=(224, 182, 78, 255))
    d.line([0, 25, 127, 25], fill=(224, 182, 78, 255))

    # Door: sealed obsidian portal archway with violet glow
    d.rectangle([128, 0, 255, 127], fill=(64, 54, 44, 255))
    d.rectangle([144, 14, 239, 127], fill=(28, 18, 46, 255), outline=(188, 152, 68, 255), width=3)
    d.ellipse([156, 26, 227, 118], fill=(64, 28, 116, 255), outline=(168, 92, 246, 255), width=2)
    d.ellipse([172, 46, 211, 98], fill=(138, 62, 224, 255))

    # Floor: warm timber & flagstone
    for gy in range(0, 128, 32):
        for gx in range(256, 384, 32):
            v = 68 + ((gx // 32 + gy // 32) % 2) * 8
            d.rectangle([gx + 2, gy + 2, gx + 30, gy + 30], fill=(v, v - 10, v - 20, 255))

    # Ceiling: dark timber rafters
    d.rectangle([384, 0, 511, 127], fill=(38, 28, 20, 255))
    for cy in range(0, 128, 16):
        d.rectangle([384, cy, 511, cy + 4], fill=(56, 40, 28, 255))
    return img


def draw_humanoid_hero(primary, trim, weapon_kind="sword", helm=True) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Shadow
    d.ellipse([8, 26, 24, 30], fill=(12, 10, 18, 160))
    # Legs
    d.rectangle([11, 20, 14, 28], fill=(62, 56, 68, 255), outline=(22, 20, 28, 255))
    d.rectangle([17, 20, 20, 28], fill=(62, 56, 68, 255), outline=(22, 20, 28, 255))
    # Torso / armor
    d.rectangle([10, 11, 21, 21], fill=primary, outline=(22, 20, 28, 255))
    d.rectangle([12, 13, 19, 19], fill=trim)
    # Head / helm
    if helm:
        d.rectangle([11, 4, 20, 11], fill=primary, outline=(22, 20, 28, 255))
        d.rectangle([13, 6, 18, 9], fill=(238, 202, 168, 255))
        d.line([14, 4, 17, 4], fill=trim, width=2)
    else:
        d.ellipse([11, 4, 20, 12], fill=(238, 202, 168, 255), outline=(28, 22, 24, 255))
        d.pieslice([10, 2, 21, 11], 180, 360, fill=primary)
    # Weapon
    if weapon_kind == "sword":
        d.line([23, 18, 28, 6], fill=(224, 234, 244, 255), width=2)
        d.line([21, 16, 26, 18], fill=(224, 184, 72, 255), width=2)
        d.rectangle([6, 12, 10, 21], fill=trim, outline=(24, 22, 30, 255))
    elif weapon_kind == "mace":
        d.line([23, 20, 26, 8], fill=(142, 98, 56, 255), width=2)
        d.ellipse([23, 5, 29, 11], fill=(228, 196, 82, 255), outline=(44, 34, 20, 255))
        d.rectangle([6, 12, 10, 21], fill=(228, 196, 82, 255), outline=(44, 34, 20, 255))
    elif weapon_kind == "staff":
        d.line([24, 27, 24, 5], fill=(132, 86, 48, 255), width=2)
        d.ellipse([21, 2, 27, 8], fill=trim, outline=(255, 248, 200, 255))
    elif weapon_kind == "bow":
        d.arc([20, 6, 30, 22], 270, 90, fill=(168, 118, 62, 255), width=2)
        d.line([24, 7, 24, 21], fill=(226, 226, 218, 255), width=1)
        d.line([20, 14, 29, 14], fill=(214, 226, 236, 255), width=1)
    return img


def make_blackguard() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([7, 26, 25, 30], fill=(10, 8, 16, 170))
    d.rectangle([9, 10, 22, 25], fill=(42, 38, 52, 255), outline=(16, 14, 22, 255))
    d.rectangle([11, 12, 20, 18], fill=(148, 32, 48, 255))
    # Horned helm
    d.rectangle([11, 4, 20, 11], fill=(56, 52, 68, 255), outline=(16, 14, 22, 255))
    d.polygon([(11, 5), (7, 2), (10, 8)], fill=(186, 182, 196, 255))
    d.polygon([(20, 5), (24, 2), (21, 8)], fill=(186, 182, 196, 255))
    d.point((14, 7), fill=(255, 76, 76, 255))
    d.point((17, 7), fill=(255, 76, 76, 255))
    # Halberd
    d.line([6, 28, 6, 4], fill=(116, 98, 78, 255), width=2)
    d.polygon([(3, 5), (9, 8), (4, 13)], fill=(198, 208, 220, 255), outline=(28, 26, 36, 255))
    return img


def make_drow_crossbowman() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([8, 26, 24, 30], fill=(10, 8, 16, 160))
    d.polygon([(9, 27), (12, 11), (20, 11), (23, 27)], fill=(48, 28, 72, 255), outline=(18, 12, 28, 255))
    d.ellipse([11, 4, 20, 12], fill=(64, 58, 86, 255), outline=(18, 16, 28, 255))
    d.line([11, 5, 20, 5], fill=(228, 228, 244, 255), width=2)  # silver hair
    d.point((14, 8), fill=(238, 78, 118, 255))
    d.point((17, 8), fill=(238, 78, 118, 255))
    # Venom crossbow
    d.line([4, 15, 16, 15], fill=(136, 96, 58, 255), width=2)
    d.line([8, 11, 8, 19], fill=(176, 186, 204, 255), width=2)
    d.rectangle([2, 14, 5, 16], fill=(92, 232, 92, 255))
    return img


def make_wraith() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(16, 3), (25, 12), (24, 27), (20, 23), (16, 29), (12, 23), (8, 27), (7, 12)],
              fill=(54, 72, 112, 220), outline=(112, 186, 236, 255))
    d.ellipse([11, 7, 21, 15], fill=(18, 24, 42, 255))
    d.rectangle([13, 10, 14, 11], fill=(128, 246, 255, 255))
    d.rectangle([18, 10, 19, 11], fill=(128, 246, 255, 255))
    return img


def make_dark_cleric() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([7, 26, 25, 30], fill=(10, 8, 16, 170))
    d.polygon([(8, 27), (11, 10), (21, 10), (24, 27)], fill=(96, 22, 46, 255), outline=(22, 10, 18, 255))
    d.line([16, 12, 16, 26], fill=(214, 172, 64, 255), width=2)
    d.polygon([(10, 11), (16, 2), (22, 11)], fill=(62, 16, 36, 255), outline=(22, 10, 18, 255))
    d.point((14, 8), fill=(252, 212, 82, 255))
    d.point((18, 8), fill=(252, 212, 82, 255))
    # Dark orb & flail
    d.ellipse([4, 9, 10, 15], fill=(182, 54, 224, 255), outline=(255, 196, 255, 255))
    return img


def make_flame_acolyte() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([7, 26, 25, 30], fill=(10, 8, 16, 170))
    d.polygon([(8, 27), (11, 10), (21, 10), (24, 27)], fill=(154, 44, 22, 255), outline=(36, 14, 10, 255))
    d.polygon([(11, 10), (16, 3), (21, 10)], fill=(198, 72, 24, 255), outline=(36, 14, 10, 255))
    d.point((14, 8), fill=(255, 232, 112, 255))
    d.point((18, 8), fill=(255, 232, 112, 255))
    # Blazing fireball in hand
    d.ellipse([2, 8, 11, 17], fill=(252, 142, 28, 255), outline=(255, 232, 112, 255))
    d.ellipse([5, 11, 8, 14], fill=(255, 252, 216, 255))
    return img


def make_obsidian_golem() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([4, 26, 28, 31], fill=(10, 8, 16, 190))
    # Massive hulking obsidian torso & fists
    d.rectangle([7, 8, 25, 22], fill=(42, 38, 56, 255), outline=(14, 12, 22, 255), width=2)
    d.rectangle([3, 11, 8, 24], fill=(56, 50, 72, 255), outline=(14, 12, 22, 255))
    d.rectangle([24, 11, 29, 24], fill=(56, 50, 72, 255), outline=(14, 12, 22, 255))
    d.rectangle([9, 22, 14, 29], fill=(48, 44, 62, 255), outline=(14, 12, 22, 255))
    d.rectangle([18, 22, 23, 29], fill=(48, 44, 62, 255), outline=(14, 12, 22, 255))
    d.rectangle([12, 3, 20, 9], fill=(52, 46, 68, 255), outline=(14, 12, 22, 255))
    # Molten magma veins (fire-immune tell!)
    d.line([11, 12, 16, 18, 21, 12], fill=(252, 112, 34, 255), width=2)
    d.rectangle([14, 5, 18, 7], fill=(255, 168, 52, 255))
    return img


def make_arcane_conduit() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 23, 22, 29], fill=(64, 60, 78, 255), outline=(18, 16, 26, 255))
    d.polygon([(16, 3), (24, 14), (16, 23), (8, 14)], fill=(68, 198, 242, 255), outline=(22, 56, 86, 255))
    d.polygon([(16, 7), (20, 14), (16, 19), (12, 14)], fill=(192, 248, 255, 255))
    return img


def make_dread_knight() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([6, 26, 26, 30], fill=(10, 8, 16, 180))
    d.polygon([(7, 27), (10, 10), (22, 10), (25, 27)], fill=(48, 18, 36, 255), outline=(16, 10, 18, 255))
    d.rectangle([10, 10, 22, 21], fill=(68, 66, 84, 255), outline=(18, 16, 26, 255))
    d.rectangle([12, 4, 20, 11], fill=(224, 218, 204, 255), outline=(26, 22, 30, 255))  # skull visor
    d.point((14, 7), fill=(255, 62, 82, 255))
    d.point((18, 7), fill=(255, 62, 82, 255))
    # Runeblade
    d.line([4, 22, 9, 4], fill=(198, 84, 238, 255), width=2)
    d.line([5, 22, 10, 4], fill=(242, 216, 255, 255), width=1)
    return img


def make_sovereign_malakor() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([5, 26, 27, 31], fill=(18, 6, 32, 200))
    # Sovereign robes & spiked gold/violet crown
    d.polygon([(6, 28), (9, 10), (23, 10), (26, 28)], fill=(68, 16, 98, 255), outline=(22, 8, 34, 255))
    d.polygon([(12, 28), (16, 11), (20, 28)], fill=(148, 28, 72, 255))
    d.ellipse([11, 5, 21, 14], fill=(228, 222, 208, 255), outline=(24, 16, 32, 255))
    # Crown
    d.polygon([(10, 6), (11, 1), (14, 5), (16, 0), (18, 5), (21, 1), (22, 6)], fill=(238, 192, 64, 255), outline=(88, 56, 16, 255))
    d.rectangle([13, 8, 15, 10], fill=(255, 62, 128, 255))
    d.rectangle([17, 8, 19, 10], fill=(255, 62, 128, 255))
    # Floating dark pool orb
    d.ellipse([2, 8, 10, 16], fill=(196, 48, 242, 255), outline=(255, 216, 112, 255))
    d.ellipse([22, 8, 30, 16], fill=(252, 88, 48, 255), outline=(255, 232, 132, 255))
    return img


def make_obsidian_pillar() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([6, 4, 26, 29], fill=(42, 38, 56, 255), outline=(14, 12, 22, 255), width=2)
    d.rectangle([4, 2, 28, 7], fill=(64, 58, 82, 255), outline=(14, 12, 22, 255))
    d.rectangle([4, 25, 28, 30], fill=(64, 58, 82, 255), outline=(14, 12, 22, 255))
    d.polygon([(16, 10), (20, 16), (16, 22), (12, 16)], fill=(172, 54, 212, 255))
    return img


def make_cinder_rubble() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for rx, ry, rw, rh, col in [
        (4, 18, 10, 8, (68, 54, 52, 255)),
        (14, 20, 12, 7, (58, 46, 48, 255)),
        (8, 13, 11, 7, (82, 62, 56, 255)),
    ]:
        d.ellipse([rx, ry, rx + rw, ry + rh], fill=col, outline=(24, 18, 20, 255))
    for ex, ey in [(7, 21), (16, 23), (12, 16), (22, 22)]:
        d.rectangle([ex, ey, ex + 2, ey + 1], fill=(252, 116, 36, 255))
    return img


def make_prop(kind: str) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if kind == "scouting_table":
        d.rectangle([4, 13, 28, 20], fill=(128, 84, 46, 255), outline=(38, 24, 14, 255))
        d.rectangle([6, 20, 9, 29], fill=(96, 62, 34, 255))
        d.rectangle([23, 20, 26, 29], fill=(96, 62, 34, 255))
        d.rectangle([8, 14, 24, 19], fill=(232, 218, 178, 255), outline=(128, 108, 72, 255))
        d.line([11, 16, 21, 16], fill=(156, 42, 42, 255), width=1)
    elif kind == "reliquary_altar":
        d.rectangle([6, 14, 26, 29], fill=(74, 72, 88, 255), outline=(22, 20, 32, 255))
        d.line([16, 15, 16, 5], fill=(252, 216, 82, 255), width=2)
        d.line([12, 12, 20, 12], fill=(238, 192, 68, 255), width=2)
        d.ellipse([13, 2, 19, 8], fill=(128, 238, 255, 255), outline=(252, 216, 82, 255))
    elif kind == "dark_pool_throne":
        d.rectangle([7, 4, 25, 28], fill=(44, 34, 62, 255), outline=(16, 10, 26, 255), width=2)
        d.polygon([(7, 6), (11, 1), (16, 5), (21, 1), (25, 6)], fill=(198, 58, 224, 255))
        d.ellipse([11, 12, 21, 22], fill=(142, 24, 78, 255), outline=(238, 192, 68, 255), width=2)
    return img


def make_icon(kind: str) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if kind == "silver_warhammer":
        d.line([8, 25, 22, 11], fill=(138, 92, 48, 255), width=3)
        d.rectangle([16, 5, 27, 14], fill=(214, 226, 240, 255), outline=(48, 56, 72, 255))
        d.line([17, 7, 26, 7], fill=(255, 255, 255, 255))
    elif kind == "sunblade":
        d.line([25, 5, 11, 19], fill=(255, 228, 98, 255), width=3)
        d.line([24, 6, 12, 18], fill=(255, 252, 216, 255), width=1)
        d.line([8, 16, 15, 23], fill=(224, 162, 42, 255), width=3)
        d.line([10, 20, 6, 25], fill=(122, 68, 32, 255), width=3)
    elif kind == "cloak_fire_ward":
        d.polygon([(16, 5), (25, 11), (27, 26), (5, 26), (7, 11)], fill=(48, 116, 196, 255), outline=(18, 42, 82, 255))
        d.ellipse([12, 9, 20, 17], fill=(126, 226, 255, 255), outline=(238, 198, 78, 255))
    elif kind == "ring_iron_will":
        d.ellipse([7, 8, 25, 26], outline=(204, 212, 228, 255), width=4)
        d.ellipse([13, 5, 19, 11], fill=(136, 216, 255, 255), outline=(56, 72, 98, 255))
    elif kind == "wand_frost":
        d.line([7, 25, 23, 9], fill=(142, 196, 236, 255), width=3)
        d.polygon([(22, 4), (27, 9), (22, 14), (17, 9)], fill=(176, 244, 255, 255), outline=(42, 112, 162, 255))
    elif kind == "scroll_arcane":
        d.rectangle([8, 6, 24, 26], fill=(236, 222, 182, 255), outline=(92, 68, 38, 255))
        d.rectangle([6, 5, 26, 9], fill=(192, 156, 96, 255), outline=(74, 52, 28, 255))
        d.rectangle([6, 23, 26, 27], fill=(192, 156, 96, 255), outline=(74, 52, 28, 255))
        d.line([11, 13, 21, 13], fill=(156, 42, 196, 255), width=2)
        d.line([11, 18, 19, 18], fill=(156, 42, 196, 255), width=2)
    elif kind == "potion_healing":
        d.rectangle([13, 5, 19, 10], fill=(168, 118, 68, 255), outline=(54, 36, 18, 255))
        d.ellipse([7, 11, 25, 28], fill=(214, 34, 56, 255), outline=(68, 16, 28, 255), width=2)
        d.ellipse([10, 14, 16, 20], fill=(252, 112, 128, 255))
    elif kind == "antitoxin":
        d.rectangle([13, 5, 19, 10], fill=(168, 118, 68, 255), outline=(54, 36, 18, 255))
        d.ellipse([8, 11, 24, 28], fill=(56, 192, 104, 255), outline=(22, 68, 38, 255), width=2)
        d.ellipse([11, 14, 16, 20], fill=(146, 246, 178, 255))
    elif kind == "obsidian_seal_key":
        d.ellipse([5, 9, 16, 21], fill=(168, 64, 224, 255), outline=(238, 196, 78, 255), width=2)
        d.line([16, 15, 27, 15], fill=(238, 196, 78, 255), width=3)
        d.rectangle([22, 16, 24, 22], fill=(238, 196, 78, 255))
        d.rectangle([25, 16, 27, 21], fill=(238, 196, 78, 255))
    elif kind == "crown_of_the_pool":
        d.polygon([(5, 23), (5, 10), (11, 16), (16, 7), (21, 16), (27, 10), (27, 23)],
                  fill=(238, 192, 64, 255), outline=(88, 56, 16, 255))
        d.ellipse([14, 15, 18, 19], fill=(198, 54, 238, 255))
    return img


def main() -> None:
    os.makedirs(WALLS_DIR, exist_ok=True)
    os.makedirs(SPRITES_DIR, exist_ok=True)

    make_obsidian_wallset().save(os.path.join(WALLS_DIR, "obsidian_citadel.png"))
    make_muster_wallset().save(os.path.join(WALLS_DIR, "muster_hall.png"))

    draw_humanoid_hero((118, 126, 142, 255), (192, 52, 52, 255), "sword", True).save(os.path.join(SPRITES_DIR, "hero_fighter.png"))
    draw_humanoid_hero((212, 206, 188, 255), (232, 188, 64, 255), "sword", True).save(os.path.join(SPRITES_DIR, "hero_paladin.png"))
    draw_humanoid_hero((62, 92, 156, 255), (232, 196, 78, 255), "mace", False).save(os.path.join(SPRITES_DIR, "hero_cleric.png"))
    draw_humanoid_hero((98, 42, 148, 255), (96, 224, 252, 255), "staff", False).save(os.path.join(SPRITES_DIR, "hero_mage.png"))
    draw_humanoid_hero((46, 114, 62, 255), (168, 118, 62, 255), "bow", False).save(os.path.join(SPRITES_DIR, "hero_ranger.png"))

    make_blackguard().save(os.path.join(SPRITES_DIR, "blackguard.png"))
    make_drow_crossbowman().save(os.path.join(SPRITES_DIR, "drow_crossbowman.png"))
    make_wraith().save(os.path.join(SPRITES_DIR, "reliquary_wraith.png"))
    make_dark_cleric().save(os.path.join(SPRITES_DIR, "dark_cleric.png"))
    make_flame_acolyte().save(os.path.join(SPRITES_DIR, "flame_acolyte.png"))
    make_obsidian_golem().save(os.path.join(SPRITES_DIR, "obsidian_golem.png"))
    make_arcane_conduit().save(os.path.join(SPRITES_DIR, "arcane_conduit.png"))
    make_dread_knight().save(os.path.join(SPRITES_DIR, "dread_knight.png"))
    make_sovereign_malakor().save(os.path.join(SPRITES_DIR, "sovereign_malakor.png"))

    make_obsidian_pillar().save(os.path.join(SPRITES_DIR, "obsidian_pillar.png"))
    make_cinder_rubble().save(os.path.join(SPRITES_DIR, "cinder_rubble.png"))

    for pk in ("scouting_table", "reliquary_altar", "dark_pool_throne"):
        make_prop(pk).save(os.path.join(SPRITES_DIR, f"{pk}.png"))

    for ik in (
        "silver_warhammer", "sunblade", "cloak_fire_ward", "ring_iron_will",
        "wand_frost", "scroll_arcane", "potion_healing", "antitoxin",
        "obsidian_seal_key", "crown_of_the_pool",
    ):
        make_icon(ik).save(os.path.join(SPRITES_DIR, f"{ik}.png"))

    print("Generated darkpools-art wall_sets, heroes, monsters, terrain, props, and icons cleanly.")


if __name__ == "__main__":
    main()
