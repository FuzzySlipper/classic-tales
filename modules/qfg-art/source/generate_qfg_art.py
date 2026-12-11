#!/usr/bin/env python3
"""Procedural EGA/VGA storybook pixel art generator for qfg-art (Hero's Valley)."""

from pathlib import Path
import random
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent


def save_rgba(img: Image.Image, rel_path: str) -> None:
    out = ROOT / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGBA").save(out, format="PNG")


def make_tileset() -> None:
    rng = random.Random(1989)
    ts = 32
    sheet = Image.new("RGBA", (ts * 16, ts), (0, 0, 0, 0))
    d = ImageDraw.Draw(sheet)

    def tile_box(idx: int):
        return idx * ts, 0

    # 0: Cobblestone (warm Bavarian town square)
    x0, y0 = tile_box(0)
    d.rectangle([x0, y0, x0 + 31, y0 + 31], fill=(116, 108, 98, 255))
    stones = [
        (1, 1, 13, 9), (15, 1, 30, 9),
        (1, 11, 8, 19), (10, 11, 22, 19), (24, 11, 30, 19),
        (1, 21, 15, 30), (17, 21, 30, 30),
    ]
    for sx1, sy1, sx2, sy2 in stones:
        shade = rng.randint(-10, 12)
        col = (146 + shade, 136 + shade, 122 + shade, 255)
        hi = (176 + shade, 166 + shade, 150 + shade, 255)
        sh = (92 + shade, 84 + shade, 76 + shade, 255)
        d.rectangle([x0 + sx1, y0 + sy1, x0 + sx2, y0 + sy2], fill=col)
        d.line([x0 + sx1, y0 + sy1, x0 + sx2, y0 + sy1], fill=hi)
        d.line([x0 + sx1, y0 + sy2, x0 + sx2, y0 + sy2], fill=sh)

    # 1: Valley Grass
    x0, y0 = tile_box(1)
    d.rectangle([x0, y0, x0 + 31, y0 + 31], fill=(54, 126, 56, 255))
    for _ in range(55):
        px = x0 + rng.randint(0, 31)
        py = y0 + rng.randint(0, 31)
        c = rng.choice([(44, 108, 46, 255), (68, 148, 66, 255), (84, 164, 72, 255)])
        d.point((px, py), fill=c)
    for fx, fy, fc in [(6, 8, (245, 220, 96, 255)), (22, 19, (250, 245, 220, 255)), (14, 26, (230, 150, 180, 255))]:
        d.rectangle([x0 + fx, y0 + fy, x0 + fx + 1, y0 + fy + 1], fill=fc)

    # 2: Half-Timbered Bavarian Wall
    x0, y0 = tile_box(2)
    d.rectangle([x0, y0, x0 + 31, y0 + 31], fill=(226, 212, 184, 255))
    # Stone foundation
    d.rectangle([x0, y0 + 23, x0 + 31, y0 + 31], fill=(124, 118, 110, 255))
    d.line([x0, y0 + 23, x0 + 31, y0 + 23], fill=(82, 76, 70, 255))
    # Dark oak timber framing
    oak = (88, 56, 34, 255)
    oak_hi = (118, 78, 48, 255)
    d.rectangle([x0, y0, x0 + 31, y0 + 3], fill=oak)
    d.rectangle([x0, y0 + 19, x0 + 31, y0 + 22], fill=oak)
    d.rectangle([x0, y0, x0 + 3, y0 + 22], fill=oak)
    d.rectangle([x0 + 28, y0, x0 + 31, y0 + 22], fill=oak)
    d.line([x0 + 3, y0 + 3, x0 + 15, y0 + 19], fill=oak, width=2)
    d.line([x0 + 28, y0 + 3, x0 + 16, y0 + 19], fill=oak, width=2)
    d.line([x0 + 1, y0 + 1, x0 + 30, y0 + 1], fill=oak_hi)

    # 3: Oak Door (arched tavern/guild door)
    x0, y0 = tile_box(3)
    d.rectangle([x0, y0, x0 + 31, y0 + 31], fill=(116, 108, 98, 255))
    d.rectangle([x0 + 4, y0 + 3, x0 + 27, y0 + 31], fill=(112, 70, 38, 255))
    d.rectangle([x0 + 6, y0 + 5, x0 + 25, y0 + 31], fill=(142, 92, 52, 255))
    for px in (11, 16, 21):
        d.line([x0 + px, y0 + 5, x0 + px, y0 + 31], fill=(96, 58, 30, 255))
    # Iron bands + gold handle
    d.rectangle([x0 + 6, y0 + 11, x0 + 25, y0 + 13], fill=(64, 68, 76, 255))
    d.rectangle([x0 + 6, y0 + 23, x0 + 25, y0 + 25], fill=(64, 68, 76, 255))
    d.ellipse([x0 + 20, y0 + 16, x0 + 23, y0 + 19], fill=(242, 200, 74, 255))

    # 4: Guild Wood Floor
    x0, y0 = tile_box(4)
    d.rectangle([x0, y0, x0 + 31, y0 + 31], fill=(146, 100, 58, 255))
    for py in range(0, 32, 8):
        d.line([x0, y0 + py, x0 + 31, y0 + py], fill=(104, 68, 36, 255))
        d.line([x0, y0 + py + 1, x0 + 31, y0 + py + 1], fill=(168, 118, 72, 255))
        joint = (py * 3 + 11) % 28 + 2
        d.line([x0 + joint, y0 + py, x0 + joint, y0 + py + 7], fill=(104, 68, 36, 255))

    # 5: Guild Crimson & Gold Hearth Rug
    x0, y0 = tile_box(5)
    d.rectangle([x0, y0, x0 + 31, y0 + 31], fill=(146, 36, 42, 255))
    d.rectangle([x0 + 2, y0 + 2, x0 + 29, y0 + 29], outline=(232, 186, 68, 255), width=2)
    d.rectangle([x0 + 6, y0 + 6, x0 + 25, y0 + 25], fill=(168, 44, 52, 255))
    d.polygon([(x0 + 16, y0 + 8), (x0 + 23, y0 + 16), (x0 + 16, y0 + 24), (x0 + 9, y0 + 16)], fill=(236, 194, 78, 255))
    d.polygon([(x0 + 16, y0 + 12), (x0 + 19, y0 + 16), (x0 + 16, y0 + 20), (x0 + 13, y0 + 16)], fill=(146, 36, 42, 255))

    # 6: Alpine Pine Tree
    x0, y0 = tile_box(6)
    d.rectangle([x0, y0, x0 + 31, y0 + 31], fill=(38, 94, 42, 255))
    d.rectangle([x0 + 13, y0 + 23, x0 + 18, y0 + 30], fill=(96, 62, 34, 255))
    for top_y, half_w, col in [
        (14, 13, (22, 68, 36, 255)),
        (8, 11, (30, 92, 46, 255)),
        (2, 8, (46, 124, 58, 255)),
    ]:
        d.polygon([(x0 + 16, y0 + top_y), (x0 + 16 - half_w, y0 + top_y + 11), (x0 + 16 + half_w, y0 + top_y + 11)], fill=col)

    # 7: Golden Forest Dirt Path
    x0, y0 = tile_box(7)
    d.rectangle([x0, y0, x0 + 31, y0 + 31], fill=(164, 132, 84, 255))
    for _ in range(45):
        px = x0 + rng.randint(0, 31)
        py = y0 + rng.randint(0, 31)
        c = rng.choice([(140, 108, 66, 255), (186, 154, 104, 255), (126, 98, 58, 255)])
        d.point((px, py), fill=c)

    # 8: Mountain Cliff Rock
    x0, y0 = tile_box(8)
    d.rectangle([x0, y0, x0 + 31, y0 + 31], fill=(82, 86, 98, 255))
    d.polygon([(x0 + 2, y0 + 28), (x0 + 11, y0 + 4), (x0 + 22, y0 + 7), (x0 + 30, y0 + 28)], fill=(108, 114, 128, 255))
    d.polygon([(x0 + 11, y0 + 4), (x0 + 17, y0 + 14), (x0 + 6, y0 + 24)], fill=(138, 144, 158, 255))
    d.line([x0 + 17, y0 + 14, x0 + 26, y0 + 26], fill=(56, 60, 72, 255), width=2)

    # 9: Mountain Brook Water
    x0, y0 = tile_box(9)
    d.rectangle([x0, y0, x0 + 31, y0 + 31], fill=(34, 96, 168, 255))
    for wy in (5, 13, 21, 27):
        wx = (wy * 5) % 16 + 3
        d.line([x0 + wx, y0 + wy, x0 + wx + 9, y0 + wy], fill=(104, 178, 232, 255))
        d.line([x0 + wx + 2, y0 + wy + 1, x0 + wx + 6, y0 + wy + 1], fill=(182, 224, 250, 255))

    # 10: Wooden Footbridge
    x0, y0 = tile_box(10)
    d.rectangle([x0, y0, x0 + 31, y0 + 31], fill=(34, 96, 168, 255))
    d.rectangle([x0, y0 + 4, x0 + 31, y0 + 27], fill=(142, 98, 56, 255))
    for px in range(0, 32, 6):
        d.line([x0 + px, y0 + 4, x0 + px, y0 + 27], fill=(92, 60, 32, 255))
    d.rectangle([x0, y0 + 3, x0 + 31, y0 + 6], fill=(108, 70, 36, 255))
    d.rectangle([x0, y0 + 25, x0 + 31, y0 + 28], fill=(108, 70, 36, 255))

    # 11: Flagged Stone Bastion Floor
    x0, y0 = tile_box(11)
    d.rectangle([x0, y0, x0 + 31, y0 + 31], fill=(96, 98, 108, 255))
    for rx, ry in [(1, 1), (17, 1), (1, 17), (17, 17)]:
        d.rectangle([x0 + rx, y0 + ry, x0 + rx + 13, y0 + ry + 13], fill=(116, 118, 128, 255))
        d.line([x0 + rx, y0 + ry, x0 + rx + 13, y0 + ry], fill=(142, 146, 156, 255))

    # 12: Mossy Cave Wall
    x0, y0 = tile_box(12)
    d.rectangle([x0, y0, x0 + 31, y0 + 31], fill=(66, 62, 58, 255))
    d.ellipse([x0 + 2, y0 + 3, x0 + 18, y0 + 19], fill=(88, 84, 78, 255))
    d.ellipse([x0 + 13, y0 + 11, x0 + 30, y0 + 29], fill=(96, 92, 84, 255))
    d.rectangle([x0 + 5, y0 + 4, x0 + 12, y0 + 7], fill=(54, 118, 56, 255))
    d.rectangle([x0 + 18, y0 + 12, x0 + 25, y0 + 15], fill=(54, 118, 56, 255))

    # 13: Moonpetal Meadow
    x0, y0 = tile_box(13)
    d.rectangle([x0, y0, x0 + 31, y0 + 31], fill=(58, 134, 62, 255))
    for mx, my in [(8, 8), (22, 10), (14, 20), (24, 24), (7, 23)]:
        d.ellipse([x0 + mx - 2, y0 + my - 2, x0 + mx + 2, y0 + my + 2], fill=(186, 224, 255, 255))
        d.point((x0 + mx, y0 + my), fill=(255, 236, 128, 255))

    # 14: Roaring Guild Hearth
    x0, y0 = tile_box(14)
    d.rectangle([x0, y0, x0 + 31, y0 + 31], fill=(104, 96, 90, 255))
    d.rectangle([x0 + 5, y0 + 8, x0 + 26, y0 + 28], fill=(42, 28, 22, 255))
    d.polygon([(x0 + 16, y0 + 10), (x0 + 9, y0 + 26), (x0 + 23, y0 + 26)], fill=(238, 108, 32, 255))
    d.polygon([(x0 + 16, y0 + 15), (x0 + 12, y0 + 26), (x0 + 20, y0 + 26)], fill=(252, 214, 72, 255))

    # 15: Brigand Palisade Wall
    x0, y0 = tile_box(15)
    d.rectangle([x0, y0, x0 + 31, y0 + 31], fill=(54, 72, 46, 255))
    for px in range(2, 30, 7):
        d.polygon([(x0 + px + 2, y0 + 2), (x0 + px, y0 + 8), (x0 + px + 5, y0 + 8)], fill=(154, 112, 68, 255))
        d.rectangle([x0 + px, y0 + 8, x0 + px + 5, y0 + 30], fill=(116, 78, 44, 255))
        d.line([x0 + px + 1, y0 + 8, x0 + px + 1, y0 + 30], fill=(144, 98, 56, 255))
    d.rectangle([x0, y0 + 14, x0 + 31, y0 + 17], fill=(82, 52, 28, 255))
    d.rectangle([x0, y0 + 24, x0 + 31, y0 + 27], fill=(82, 52, 28, 255))

    save_rgba(sheet, "tiles/valley_tiles.png")


def draw_humanoid(
    filename: str,
    skin=(236, 198, 162, 255),
    hair=(92, 58, 30, 255),
    tunic=(186, 44, 48, 255),
    accent=(234, 192, 74, 255),
    cloak=None,
    boots=(72, 48, 32, 255),
    hat=None,
    beard=None,
    weapon=None,
    shield=False,
) -> None:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Soft ground shadow
    d.ellipse([8, 26, 24, 31], fill=(0, 0, 0, 96))
    # Cloak back
    if cloak:
        d.polygon([(11, 11), (21, 11), (25, 26), (7, 26)], fill=cloak)
    # Boots & legs
    d.rectangle([11, 22, 14, 28], fill=boots)
    d.rectangle([18, 22, 21, 28], fill=boots)
    # Torso / tunic
    d.rectangle([10, 12, 22, 23], fill=tunic)
    d.rectangle([10, 18, 22, 20], fill=accent)  # belt
    d.rectangle([15, 18, 17, 20], fill=(250, 224, 120, 255))  # buckle
    # Arms
    d.rectangle([7, 13, 10, 20], fill=tunic)
    d.rectangle([22, 13, 25, 20], fill=tunic)
    d.rectangle([7, 19, 9, 21], fill=skin)
    d.rectangle([23, 19, 25, 21], fill=skin)
    # Head
    d.rectangle([12, 5, 20, 12], fill=skin)
    d.rectangle([11, 4, 21, 7], fill=hair)
    d.point((14, 8), fill=(26, 26, 36, 255))
    d.point((18, 8), fill=(26, 26, 36, 255))
    if beard:
        d.rectangle([12, 10, 20, 14], fill=beard)
    if hat == "hood":
        d.polygon([(10, 10), (16, 2), (22, 10)], fill=tunic)
        d.rectangle([11, 4, 21, 7], fill=tunic)
    elif hat == "wizard":
        d.polygon([(8, 6), (16, 0), (24, 6)], fill=tunic)
        d.line([9, 6, 23, 6], fill=accent, width=1)
    elif hat == "plume":
        d.rectangle([10, 3, 22, 6], fill=tunic)
        d.polygon([(19, 3), (24, 0), (22, 5)], fill=(236, 68, 62, 255))
    elif hat == "helm":
        d.rectangle([11, 3, 21, 7], fill=(176, 186, 198, 255))
        d.line([16, 2, 16, 7], fill=accent)
    elif hat == "bandana":
        d.rectangle([11, 4, 21, 6], fill=(182, 34, 40, 255))
        d.rectangle([12, 9, 20, 12], fill=(42, 38, 46, 255))
    if weapon == "sword":
        d.line([25, 19, 29, 7], fill=(216, 226, 236, 255), width=2)
        d.line([23, 18, 27, 20], fill=accent, width=2)
    elif weapon == "staff":
        d.line([25, 6, 25, 28], fill=(128, 84, 44, 255), width=2)
        d.ellipse([23, 3, 27, 7], fill=(116, 214, 255, 255))
    elif weapon == "dagger":
        d.line([24, 19, 28, 14], fill=(214, 224, 234, 255), width=2)
    elif weapon == "halberd":
        d.line([26, 4, 26, 28], fill=(116, 78, 42, 255), width=2)
        d.polygon([(26, 5), (30, 8), (26, 12)], fill=(196, 206, 218, 255))
    elif weapon == "basket":
        d.rectangle([22, 18, 28, 24], fill=(174, 126, 66, 255))
        d.rectangle([23, 16, 27, 19], fill=(74, 174, 88, 255))
    if shield:
        d.polygon([(4, 13), (10, 13), (10, 21), (7, 24), (4, 21)], fill=(138, 92, 48, 255), outline=(228, 194, 82, 255))
    save_rgba(img, f"sprites/{filename}")


def make_sprites() -> None:
    # Heroes
    draw_humanoid("hero_fighter.png", tunic=(168, 178, 192, 255), accent=(234, 192, 74, 255), cloak=(178, 38, 42, 255), hat="helm", weapon="sword", shield=True)
    draw_humanoid("hero_mage.png", hair=(224, 186, 98, 255), tunic=(56, 68, 158, 255), accent=(242, 204, 82, 255), cloak=(40, 48, 124, 255), hat="wizard", weapon="staff")
    draw_humanoid("hero_thief.png", hair=(54, 42, 34, 255), tunic=(48, 114, 64, 255), accent=(182, 134, 72, 255), cloak=(34, 84, 46, 255), hat="hood", weapon="dagger")

    # Town NPCs
    draw_humanoid("npc_wolfgang.png", hair=(228, 228, 232, 255), beard=(236, 236, 240, 255), tunic=(168, 42, 46, 255), accent=(242, 202, 76, 255), cloak=(116, 28, 34, 255))
    draw_humanoid("npc_healer.png", hair=(212, 214, 220, 255), tunic=(64, 146, 86, 255), accent=(238, 224, 176, 255), cloak=(46, 108, 66, 255), weapon="basket")
    draw_humanoid("npc_sheriff.png", hair=(112, 82, 54, 255), tunic=(42, 72, 134, 255), accent=(236, 198, 80, 255), hat="plume", weapon="halberd")
    draw_humanoid("npc_innkeeper.png", hair=(166, 88, 44, 255), tunic=(146, 52, 76, 255), accent=(244, 236, 214, 255))

    # Monsters
    draw_humanoid("monster_brigand.png", tunic=(78, 56, 46, 255), accent=(188, 44, 46, 255), cloak=(56, 42, 38, 255), hat="bandana", weapon="sword")

    # Goblin Scout
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([9, 26, 23, 30], fill=(0, 0, 0, 90))
    d.rectangle([12, 15, 20, 24], fill=(104, 72, 42, 255))
    d.rectangle([12, 23, 15, 28], fill=(92, 138, 62, 255))
    d.rectangle([17, 23, 20, 28], fill=(92, 138, 62, 255))
    d.ellipse([11, 7, 21, 16], fill=(106, 158, 68, 255))
    d.polygon([(11, 11), (6, 9), (11, 13)], fill=(106, 158, 68, 255))
    d.polygon([(21, 11), (26, 9), (21, 13)], fill=(106, 158, 68, 255))
    d.point((14, 11), fill=(246, 216, 62, 255))
    d.point((18, 11), fill=(246, 216, 62, 255))
    d.line([6, 8, 12, 25], fill=(142, 96, 52, 255), width=2)
    d.polygon([(5, 4), (3, 10), (9, 9)], fill=(198, 206, 216, 255))
    save_rgba(img, "sprites/monster_goblin.png")

    # Enchanted Cave Bear
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([4, 25, 28, 31], fill=(0, 0, 0, 100))
    d.ellipse([6, 10, 26, 27], fill=(108, 72, 46, 255))
    d.ellipse([10, 14, 22, 25], fill=(134, 92, 60, 255))
    d.ellipse([9, 4, 23, 16], fill=(116, 78, 50, 255))
    d.ellipse([8, 3, 13, 8], fill=(92, 58, 36, 255))
    d.ellipse([19, 3, 24, 8], fill=(92, 58, 36, 255))
    d.ellipse([13, 10, 19, 15], fill=(168, 126, 90, 255))
    d.rectangle([15, 10, 17, 12], fill=(42, 30, 24, 255))
    # Shimmering enchanted cyan eyes
    d.point((13, 8), fill=(120, 236, 255, 255))
    d.point((19, 8), fill=(120, 236, 255, 255))
    d.rectangle([7, 23, 12, 29], fill=(86, 56, 36, 255))
    d.rectangle([20, 23, 25, 29], fill=(86, 56, 36, 255))
    save_rgba(img, "sprites/monster_bear.png")

    # Object: Healer's Oak (gnarled oak + golden glinting nest!)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([6, 26, 26, 31], fill=(0, 0, 0, 90))
    d.rectangle([12, 16, 20, 29], fill=(108, 70, 38, 255))
    d.line([14, 16, 14, 29], fill=(136, 92, 52, 255))
    d.ellipse([3, 3, 29, 20], fill=(38, 114, 48, 255))
    d.ellipse([6, 1, 26, 16], fill=(56, 144, 62, 255))
    d.ellipse([9, 3, 23, 12], fill=(78, 172, 78, 255))
    # Nest & gleaming gold ring!
    d.ellipse([18, 7, 26, 12], fill=(132, 88, 44, 255))
    d.ellipse([20, 7, 24, 10], fill=(252, 224, 78, 255))
    d.point((22, 6), fill=(255, 255, 220, 255))
    save_rgba(img, "sprites/obj_oak.png")

    # Object: Adventurers' Notice Board
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([7, 22, 10, 30], fill=(96, 62, 34, 255))
    d.rectangle([22, 22, 25, 30], fill=(96, 62, 34, 255))
    d.rectangle([3, 5, 28, 23], fill=(116, 76, 40, 255), outline=(72, 44, 22, 255))
    d.rectangle([5, 7, 26, 21], fill=(164, 120, 72, 255))
    # Pinned quest notices
    for nx, ny in [(7, 9), (14, 9), (20, 10), (10, 15)]:
        d.rectangle([nx, ny, nx + 5, ny + 5], fill=(244, 232, 198, 255))
        d.point((nx + 2, ny), fill=(208, 44, 44, 255))
    save_rgba(img, "sprites/obj_board.png")

    # Object: Hero's Logbook Lectern
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([13, 16, 19, 29], fill=(104, 68, 38, 255))
    d.rectangle([9, 27, 23, 30], fill=(82, 52, 28, 255))
    d.rectangle([6, 9, 26, 18], fill=(138, 86, 44, 255))
    d.rectangle([8, 10, 15, 17], fill=(246, 236, 206, 255))
    d.rectangle([17, 10, 24, 17], fill=(246, 236, 206, 255))
    d.line([22, 13, 27, 5], fill=(248, 248, 250, 255), width=2)
    save_rgba(img, "sprites/obj_logbook.png")

    # Object: Sparring Dummy
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([14, 6, 18, 29], fill=(112, 74, 40, 255))
    d.rectangle([6, 12, 26, 15], fill=(112, 74, 40, 255))
    d.rectangle([10, 11, 22, 22], fill=(214, 182, 106, 255))
    d.ellipse([12, 4, 20, 11], fill=(224, 194, 120, 255))
    d.ellipse([13, 13, 19, 19], fill=(196, 48, 46, 255))
    d.point((16, 16), fill=(252, 232, 110, 255))
    save_rgba(img, "sprites/obj_dummy.png")

    # Object: Brigand Strongbox
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([5, 25, 27, 30], fill=(0, 0, 0, 95))
    d.rectangle([6, 12, 26, 27], fill=(92, 58, 34, 255), outline=(54, 58, 68, 255), width=2)
    d.line([6, 17, 26, 17], fill=(54, 58, 68, 255), width=2)
    d.rectangle([13, 15, 19, 21], fill=(238, 196, 72, 255))
    d.point((16, 18), fill=(36, 28, 22, 255))
    save_rgba(img, "sprites/obj_strongbox.png")

    # Object: Town Well
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([6, 18, 26, 29], fill=(132, 134, 140, 255), outline=(78, 80, 88, 255))
    d.ellipse([9, 19, 23, 24], fill=(42, 112, 178, 255))
    d.line([8, 9, 8, 20], fill=(116, 76, 40, 255), width=2)
    d.line([24, 9, 24, 20], fill=(116, 76, 40, 255), width=2)
    d.polygon([(4, 11), (16, 3), (28, 11)], fill=(156, 62, 46, 255))
    save_rgba(img, "sprites/obj_well.png")


def make_portraits() -> None:
    specs = [
        ("portrait_fighter.png", (42, 62, 92, 255), (176, 186, 198, 255), (186, 44, 46, 255), (108, 68, 34, 255)),
        ("portrait_mage.png", (34, 42, 96, 255), (56, 68, 162, 255), (242, 204, 82, 255), (232, 196, 108, 255)),
        ("portrait_thief.png", (28, 58, 42, 255), (46, 112, 62, 255), (192, 148, 78, 255), (58, 44, 34, 255)),
    ]
    for fname, bg, outfit, trim, hair in specs:
        img = Image.new("RGBA", (48, 48), bg)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, 47, 47], outline=(206, 166, 76, 255), width=2)
        # Shoulders
        d.polygon([(6, 46), (14, 30), (34, 30), (42, 46)], fill=outfit)
        d.line([14, 30, 34, 30], fill=trim, width=3)
        # Face
        d.ellipse([15, 11, 33, 31], fill=(238, 198, 162, 255))
        # Hair / hood
        d.pieslice([13, 8, 35, 24], 180, 360, fill=hair)
        # Eyes & smile
        d.rectangle([19, 19, 21, 21], fill=(30, 30, 40, 255))
        d.rectangle([27, 19, 29, 21], fill=(30, 30, 40, 255))
        d.line([21, 26, 27, 26], fill=(154, 92, 74, 255))
        save_rgba(img, f"portraits/{fname}")


def make_pictures() -> None:
    def sky_gradient(img: Image.Image, top, bottom):
        d = ImageDraw.Draw(img)
        for y in range(120):
            t = y / 119.0
            c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3)) + (255,)
            d.line([0, y, 319, y], fill=c)

    # 1. Valley Intro (Aldervale alpine vista & guild banner)
    img = Image.new("RGBA", (320, 200), (0, 0, 0, 255))
    sky_gradient(img, (44, 96, 178), (168, 214, 242))
    d = ImageDraw.Draw(img)
    # Sun & alpine peaks
    d.ellipse([246, 18, 278, 50], fill=(254, 232, 134, 255))
    for peak, col in [
        ([(0, 130), (62, 46), (130, 130)], (96, 108, 134, 255)),
        ([(96, 130), (174, 36), (254, 130)], (82, 94, 122, 255)),
        ([(200, 130), (278, 52), (320, 130)], (98, 110, 138, 255)),
    ]:
        d.polygon(peak, fill=col)
    # Snow caps
    d.polygon([(174, 36), (156, 58), (174, 52), (192, 58)], fill=(242, 246, 252, 255))
    d.polygon([(62, 46), (48, 66), (62, 60), (76, 66)], fill=(242, 246, 252, 255))
    # Emerald valley & cobblestone road
    d.rectangle([0, 120, 319, 199], fill=(54, 128, 56, 255))
    d.polygon([(130, 200), (150, 124), (172, 124), (206, 200)], fill=(166, 134, 86, 255))
    # Timbered Adventurers' Guild & town gate
    d.rectangle([92, 86, 228, 134], fill=(224, 210, 182, 255), outline=(86, 54, 32, 255), width=2)
    d.polygon([(82, 88), (160, 56), (238, 88)], fill=(158, 54, 44, 255))
    d.rectangle([144, 102, 176, 134], fill=(104, 64, 34, 255))
    # Golden shield crest
    d.polygon([(152, 68), (168, 68), (168, 78), (160, 84), (152, 78)], fill=(242, 202, 76, 255))
    save_rgba(img, "pictures/valley_intro.png")

    # 2. Healer's Glade (Ancient Oak & gleaming nest)
    img = Image.new("RGBA", (320, 200), (0, 0, 0, 255))
    sky_gradient(img, (68, 148, 204), (196, 232, 224))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 118, 319, 199], fill=(56, 136, 58, 255))
    # Cottage on left
    d.rectangle([28, 92, 106, 146], fill=(222, 208, 178, 255), outline=(88, 56, 32, 255), width=2)
    d.polygon([(20, 94), (67, 64), (114, 94)], fill=(142, 64, 46, 255))
    d.rectangle([58, 116, 78, 146], fill=(106, 68, 38, 255))
    # Ancient Oak on right
    d.rectangle([206, 86, 236, 168], fill=(102, 66, 36, 255))
    d.ellipse([142, 22, 294, 112], fill=(36, 106, 44, 255))
    d.ellipse([156, 14, 280, 94], fill=(56, 142, 60, 255))
    # Nest with gleaming gold ring
    d.ellipse([226, 46, 258, 62], fill=(134, 90, 44, 255))
    d.ellipse([236, 44, 248, 54], fill=(254, 222, 76, 255))
    save_rgba(img, "pictures/healer_glade.png")

    # 3. Brigand Ridge (Dusk mountain outpost)
    img = Image.new("RGBA", (320, 200), (0, 0, 0, 255))
    sky_gradient(img, (26, 28, 68), (138, 72, 92))
    d = ImageDraw.Draw(img)
    d.ellipse([48, 20, 74, 46], fill=(242, 238, 208, 255))
    d.rectangle([0, 122, 319, 199], fill=(74, 72, 82, 255))
    # Palisade & watchtower
    for x in range(36, 284, 14):
        d.polygon([(x + 6, 78), (x, 92), (x + 12, 92)], fill=(122, 84, 48, 255))
        d.rectangle([x, 92, x + 11, 144], fill=(92, 62, 36, 255))
    d.rectangle([132, 46, 188, 144], fill=(82, 84, 96, 255), outline=(44, 46, 56, 255), width=2)
    # Torches
    for tx in (122, 198):
        d.ellipse([tx - 6, 86, tx + 6, 100], fill=(248, 134, 40, 255))
        d.ellipse([tx - 3, 90, tx + 3, 98], fill=(254, 226, 108, 255))
    save_rgba(img, "pictures/brigand_ridge.png")

    # 4. Hero of Aldervale Victory
    img = Image.new("RGBA", (320, 200), (0, 0, 0, 255))
    sky_gradient(img, (72, 46, 36), (138, 86, 50))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 132, 319, 199], fill=(126, 84, 48, 255))
    # Crimson banner & Baron's Silver Signet
    d.polygon([(112, 16), (208, 16), (208, 128), (160, 152), (112, 128)], fill=(164, 34, 40, 255), outline=(242, 202, 76, 255), width=3)
    d.ellipse([130, 42, 190, 102], fill=(224, 232, 242, 255), outline=(242, 202, 76, 255), width=4)
    d.polygon([(160, 52), (178, 72), (160, 92), (142, 72)], fill=(242, 202, 76, 255))
    save_rgba(img, "pictures/hero_victory.png")


def make_skins() -> None:
    # Panel texture (subtle dark forest-emerald parchment weave)
    panel = Image.new("RGBA", (32, 32), (21, 33, 27, 244))
    d = ImageDraw.Draw(panel)
    for y in range(0, 32, 4):
        d.line([0, y, 31, y], fill=(26, 42, 34, 244))
    save_rgba(panel, "skins/qfg_panel.png")

    # Ornate antique-gold 9-slice frame
    frame = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(frame)
    d.rectangle([0, 0, 23, 23], outline=(98, 68, 28, 255), width=2)
    d.rectangle([2, 2, 21, 21], outline=(218, 174, 74, 255), width=2)
    d.rectangle([4, 4, 19, 19], outline=(62, 46, 22, 255), width=1)
    for cx, cy in [(2, 2), (19, 2), (2, 19), (19, 19)]:
        d.rectangle([cx, cy, cx + 2, cy + 2], fill=(248, 216, 112, 255))
    save_rgba(frame, "skins/qfg_frame.png")

    # Storybook button 9-slice
    btn = Image.new("RGBA", (16, 16), (34, 58, 44, 255))
    d = ImageDraw.Draw(btn)
    d.rectangle([0, 0, 15, 15], outline=(196, 154, 62, 255), width=1)
    d.line([1, 1, 14, 1], fill=(74, 118, 88, 255))
    d.line([1, 14, 14, 14], fill=(20, 36, 26, 255))
    save_rgba(btn, "skins/qfg_button.png")


if __name__ == "__main__":
    make_tileset()
    make_sprites()
    make_portraits()
    make_pictures()
    make_skins()
    print("Generated qfg-art assets cleanly.")
