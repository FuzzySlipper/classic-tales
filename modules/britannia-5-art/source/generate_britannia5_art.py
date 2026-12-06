#!/usr/bin/env python3
"""
Procedural retro pixel-art generator for the `britannia-5-art` Rusty Tales asset module.
Produces crisp Ultima V-inspired 16x16 tilesets (Britain Keep with lowered/raised
drawbridge & sleeping cots, Underworld cavern with closed/open portcullis & magma)
and 16x16 overhead/tactical sprites (Shadowlord, Blackthorn Guard, Gargoyle,
Sleeping NPC, Skiff, Magic Carpet, Resistance Scout, Shard of Falsehood, Flame of Truth).
Uses only Python standard library (zlib + struct) for deterministic reproduction.
"""
from __future__ import annotations

import os
import struct
import zlib

OUT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def write_png(path: str, width: int, height: int, pixels: list[tuple[int, int, int, int]]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        row = pixels[y * width : (y + 1) * width]
        for r, g, b, a in row:
            raw.extend((r, g, b, a))
    compressed = zlib.compress(bytes(raw), 9)

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", compressed) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


class Canvas:
    def __init__(self, w: int, h: int, bg: tuple[int, int, int, int] = (0, 0, 0, 0)):
        self.w = w
        self.h = h
        self.px = [bg] * (w * h)

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y * self.w + x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1):
            for x in range(x0, x1):
                self.set(x, y, c)

    def blit(self, ox: int, oy: int, other: "Canvas") -> None:
        for y in range(other.h):
            for x in range(other.w):
                c = other.px[y * other.w + x]
                if c[3] > 0:
                    self.set(ox + x, oy + y, c)

    def draw_pattern(self, ox: int, oy: int, rows: list[str], pal: dict[str, tuple[int, int, int, int]]) -> None:
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch in pal:
                    self.set(ox + x, oy + y, pal[ch])

    def save(self, rel_path: str) -> None:
        write_png(os.path.join(OUT_ROOT, rel_path), self.w, self.h, self.px)


def tile_from_ascii(rows: list[str], pal: dict[str, tuple[int, int, int, int]]) -> Canvas:
    c = Canvas(16, 16)
    c.draw_pattern(0, 0, rows, pal)
    return c


def make_moat_tile() -> Canvas:
    t = Canvas(16, 16, (22, 68, 152, 255))
    for y in (2, 6, 10, 14):
        for x in range(16):
            if (x + y) % 5 in (0, 1):
                t.set(x, y, (52, 118, 212, 255))
            elif (x + y) % 5 == 2:
                t.set(x, y, (112, 178, 240, 255))
    return t


def build_britain_keep_sheet() -> None:
    sheet = Canvas(16 * 16, 16)

    # 0: Cobblestone
    t = Canvas(16, 16, (108, 112, 124, 255))
    for y in range(16):
        for x in range(16):
            if y % 4 == 0 or (x + (y // 4) * 3) % 6 == 0:
                t.set(x, y, (72, 76, 86, 255))
            elif y % 4 == 1 and (x + (y // 4) * 3) % 6 == 1:
                t.set(x, y, (144, 148, 162, 255))
    sheet.blit(0 * 16, 0, t)

    # 1: Town Lawn
    t = Canvas(16, 16, (44, 124, 52, 255))
    for x, y in [(2, 3), (6, 2), (11, 5), (4, 9), (13, 10), (8, 13), (3, 14)]:
        t.set(x, y, (74, 168, 72, 255))
        t.set(x + 1, y - 1, (94, 192, 82, 255))
    for x, y in [(9, 7), (1, 11), (14, 3)]:
        t.set(x, y, (28, 88, 36, 255))
    sheet.blit(1 * 16, 0, t)

    # 2: Castle Brick Wall
    t = Canvas(16, 16, (132, 122, 112, 255))
    for y in range(16):
        for x in range(16):
            if y % 4 == 0 or (x + (y // 4) * 4) % 8 == 0:
                t.set(x, y, (68, 62, 58, 255))
            elif y % 4 == 1:
                t.set(x, y, (168, 158, 146, 255))
            elif y % 4 == 3:
                t.set(x, y, (104, 96, 88, 255))
    sheet.blit(2 * 16, 0, t)

    # 3: Oak Door
    pal_door = {
        "#": (98, 92, 84, 255),
        "d": (86, 50, 24, 255),
        "w": (128, 78, 38, 255),
        "l": (154, 98, 52, 255),
        "i": (52, 56, 66, 255),
        "g": (236, 196, 68, 255),
    }
    t = tile_from_ascii([
        "################",
        "##dddddddddddd##",
        "#ddwwlwwwwlwwdd#",
        "#diiiiwwwwiiiid#",
        "#dwwlwwwwwwlwwd#",
        "#dwwlwwwwwwlwwd#",
        "#dwwlwwwwwwlwwd#",
        "#dwwlwwwwwggwwd#",
        "#dwwlwwwwwggwwd#",
        "#dwwlwwwwwwlwwd#",
        "#dwwlwwwwwwlwwd#",
        "#diiiiwwwwiiiid#",
        "#dwwlwwwwwwlwwd#",
        "#dwwlwwwwwwlwwd#",
        "#dddddddddddddd#",
        "################",
    ], pal_door)
    sheet.blit(3 * 16, 0, t)

    # 4: Castle Moat
    sheet.blit(4 * 16, 0, make_moat_tile())

    # 5: Lowered Drawbridge (oak planks + iron chains spanning the moat)
    t = make_moat_tile()
    t.rect(1, 0, 15, 16, (124, 78, 38, 255))
    for y in range(0, 16, 3):
        t.rect(1, y, 15, y + 1, (76, 46, 22, 255))
        t.rect(2, y + 1, 14, y + 2, (156, 104, 56, 255))
    # Iron side chains and bolts
    for y in range(16):
        c = (196, 204, 218, 255) if y % 2 == 0 else (92, 98, 112, 255)
        t.set(1, y, c)
        t.set(2, y, (52, 56, 66, 255))
        t.set(14, y, c)
        t.set(13, y, (52, 56, 66, 255))
    sheet.blit(5 * 16, 0, t)

    # 6: Raised Drawbridge (retracted timber edge at north + vertical chains over open moat)
    t = make_moat_tile()
    # Retracted bridge lip at top edge
    t.rect(1, 0, 15, 4, (96, 60, 30, 255))
    t.rect(1, 3, 15, 4, (54, 34, 18, 255))
    for x in (3, 6, 9, 12):
        t.set(x, 1, (164, 112, 62, 255))
    # Red warning iron spikes along bottom edge of raised bridge
    for x in (2, 5, 8, 11, 13):
        t.set(x, 4, (196, 204, 218, 255))
        t.set(x, 5, (140, 148, 164, 255))
    # Hanging chains into the water
    for y in range(0, 12):
        c = (182, 190, 206, 255) if y % 2 == 0 else (72, 78, 92, 255)
        t.set(2, y, c)
        t.set(13, y, c)
    sheet.blit(6 * 16, 0, t)

    # 7: Royal Carpet
    t = Canvas(16, 16, (156, 24, 38, 255))
    t.rect(0, 0, 2, 16, (98, 102, 114, 255))
    t.rect(14, 0, 16, 16, (98, 102, 114, 255))
    t.rect(2, 0, 3, 16, (236, 194, 58, 255))
    t.rect(13, 0, 14, 16, (236, 194, 58, 255))
    for y in (3, 11):
        t.rect(6, y, 10, y + 2, (236, 194, 58, 255))
    sheet.blit(7 * 16, 0, t)

    # 8: Shop Counter
    t = Canvas(16, 16, (118, 78, 42, 255))
    t.rect(0, 0, 16, 3, (74, 46, 22, 255))
    t.rect(0, 13, 16, 16, (74, 46, 22, 255))
    t.rect(1, 3, 15, 13, (156, 108, 60, 255))
    t.rect(1, 4, 15, 5, (186, 136, 80, 255))
    # Small brass scale & potion bottle on counter
    t.rect(3, 6, 6, 11, (64, 168, 224, 255))
    t.rect(4, 5, 5, 6, (220, 232, 244, 255))
    t.rect(10, 6, 13, 10, (238, 198, 64, 255))
    sheet.blit(8 * 16, 0, t)

    # 9: Timber Floor
    t = Canvas(16, 16, (124, 86, 48, 255))
    for y in range(16):
        if y % 4 == 0:
            t.rect(0, y, 16, y + 1, (86, 56, 30, 255))
        elif y % 4 == 1:
            t.rect(0, y, 16, y + 1, (142, 100, 58, 255))
    for y, x in [(2, 5), (6, 12), (10, 3), (14, 10)]:
        t.set(x, y, (72, 46, 24, 255))
    sheet.blit(9 * 16, 0, t)

    # 10: Wooden Bed / Cot (on timber floor)
    t = Canvas(16, 16, (124, 86, 48, 255))
    # Oak bedframe
    t.rect(2, 1, 14, 15, (84, 50, 24, 255))
    t.rect(3, 2, 13, 14, (132, 84, 42, 255))
    # White pillow at top
    t.rect(4, 3, 12, 6, (238, 234, 222, 255))
    t.rect(4, 5, 12, 6, (198, 194, 184, 255))
    # Royal-blue quilt with gold stitch
    t.rect(4, 6, 12, 13, (46, 84, 168, 255))
    t.rect(4, 6, 12, 7, (238, 202, 78, 255))
    t.rect(4, 10, 12, 11, (34, 64, 134, 255))
    sheet.blit(10 * 16, 0, t)

    # 11: Tavern Hearth / Table (on timber floor)
    t = Canvas(16, 16, (124, 86, 48, 255))
    t.rect(2, 2, 14, 14, (78, 48, 22, 255))
    t.rect(3, 3, 13, 13, (158, 106, 56, 255))
    # Candle glow & two ale tankards
    t.rect(7, 6, 9, 9, (255, 226, 108, 255))
    t.set(8, 5, (255, 250, 210, 255))
    t.rect(4, 9, 6, 12, (206, 166, 76, 255))
    t.rect(10, 4, 12, 7, (206, 166, 76, 255))
    sheet.blit(11 * 16, 0, t)

    # 12: Flame of Truth Marble Pedestal
    t = Canvas(16, 16, (148, 28, 42, 255))
    t.rect(2, 2, 14, 14, (196, 204, 218, 255))
    t.rect(3, 3, 13, 13, (232, 238, 248, 255))
    t.rect(5, 5, 11, 11, (64, 152, 236, 255))
    t.rect(6, 6, 10, 10, (132, 216, 255, 255))
    sheet.blit(12 * 16, 0, t)

    # 13: Oak Tree
    pal_tree = {
        ".": (44, 124, 52, 255),
        "d": (18, 68, 28, 255),
        "g": (36, 114, 42, 255),
        "l": (76, 174, 68, 255),
        "b": (106, 68, 34, 255),
        "k": (74, 46, 22, 255),
    }
    t = tile_from_ascii([
        ".....dddddd.....",
        "...ddggllggdd...",
        "..dggllllllggd..",
        ".dggllggggllggd.",
        ".dggggggggggggd.",
        ".dglgggggggglgd.",
        ".dggggggggggggd.",
        "..dggggggggggd..",
        "...ddggggggdd...",
        ".....ddbbdd.....",
        "......kbbk......",
        "......kbbk......",
        "......kbbk......",
        ".....kkbbkk.....",
        "................",
        "................",
    ], pal_tree)
    sheet.blit(13 * 16, 0, t)

    # 14: Blackthorn Banner Stone
    t = Canvas(16, 16, (66, 68, 78, 255))
    t.rect(3, 1, 13, 15, (124, 22, 34, 255))
    t.rect(4, 2, 12, 14, (164, 30, 46, 255))
    t.rect(6, 5, 10, 11, (30, 28, 36, 255))
    t.rect(7, 6, 9, 10, (212, 176, 68, 255))
    sheet.blit(14 * 16, 0, t)

    # 15: Cellar Trapdoor
    t = Canvas(16, 16, (108, 112, 124, 255))
    t.rect(2, 2, 14, 14, (64, 40, 20, 255))
    t.rect(3, 3, 13, 13, (112, 72, 36, 255))
    for x in (6, 9):
        t.rect(x, 3, x + 1, 13, (74, 46, 22, 255))
    t.rect(10, 7, 12, 9, (216, 222, 232, 255))
    sheet.blit(15 * 16, 0, t)

    sheet.save("tiles/britain_keep.png")


def build_underworld_sheet() -> None:
    sheet = Canvas(10 * 16, 16)

    # 0: Obsidian Flagstone (bright enough to read clearly under torchlight!)
    t = Canvas(16, 16, (74, 78, 96, 255))
    for y in range(16):
        for x in range(16):
            if y % 8 == 0 or (x + (y // 8) * 4) % 8 == 0:
                t.set(x, y, (44, 46, 60, 255))
            elif y % 8 == 1:
                t.set(x, y, (98, 104, 126, 255))
    sheet.blit(0 * 16, 0, t)

    # 1: Basalt Cavern Wall
    t = Canvas(16, 16, (44, 40, 54, 255))
    t.rect(1, 1, 15, 15, (64, 58, 76, 255))
    t.rect(2, 2, 14, 6, (88, 82, 104, 255))
    t.rect(2, 10, 14, 14, (36, 32, 46, 255))
    for x, y in [(4, 4), (10, 3), (7, 8), (12, 9), (3, 12)]:
        t.set(x, y, (116, 110, 134, 255))
        t.set(x + 1, y + 1, (28, 24, 36, 255))
    sheet.blit(1 * 16, 0, t)

    # 2: Magma Chasm
    t = Canvas(16, 16, (164, 34, 14, 255))
    for y in range(16):
        for x in range(16):
            v = (x * 3 + y * 5) % 11
            if v in (0, 1):
                t.set(x, y, (246, 146, 28, 255))
            elif v == 2:
                t.set(x, y, (255, 224, 88, 255))
            elif v in (6, 7):
                t.set(x, y, (118, 22, 12, 255))
    t.rect(0, 0, 16, 1, (48, 38, 48, 255))
    t.rect(0, 15, 16, 16, (48, 38, 48, 255))
    sheet.blit(2 * 16, 0, t)

    # 3: Closed Iron Portcullis
    t = Canvas(16, 16, (52, 54, 68, 255))
    t.rect(0, 0, 16, 2, (98, 102, 122, 255))
    t.rect(0, 14, 16, 16, (98, 102, 122, 255))
    # Heavy vertical steel bars + horizontal crossbars
    for x in (2, 6, 10, 14):
        t.rect(x - 1, 1, x, 15, (148, 158, 178, 255))
        t.rect(x, 1, x + 1, 15, (214, 222, 238, 255))
    for y in (5, 10):
        t.rect(1, y, 15, y + 2, (168, 178, 198, 255))
        t.rect(1, y + 1, 15, y + 2, (92, 98, 114, 255))
    sheet.blit(3 * 16, 0, t)

    # 4: Open Portcullis Archway
    t = Canvas(16, 16, (78, 82, 100, 255))
    # Side stone jambs + lifted iron teeth at top edge
    t.rect(0, 0, 2, 16, (108, 112, 132, 255))
    t.rect(14, 0, 16, 16, (108, 112, 132, 255))
    t.rect(0, 0, 16, 2, (132, 138, 158, 255))
    for x in (3, 6, 9, 12):
        t.rect(x, 2, x + 1, 4, (206, 214, 230, 255))
    sheet.blit(4 * 16, 0, t)

    # 5: Iron Gate Lever
    t = Canvas(16, 16, (74, 78, 96, 255))
    # Base plate
    t.rect(4, 9, 12, 14, (52, 56, 70, 255))
    t.rect(5, 10, 11, 13, (124, 132, 152, 255))
    # Angled lever shaft + crimson handle orb
    for i in range(6):
        t.set(7 + i // 2, 10 - i, (202, 210, 226, 255))
        t.set(8 + i // 2, 10 - i, (132, 140, 160, 255))
    t.rect(9, 2, 12, 5, (238, 56, 56, 255))
    t.set(10, 3, (255, 186, 148, 255))
    sheet.blit(5 * 16, 0, t)

    # 6: Runic Threshold
    t = Canvas(16, 16, (74, 78, 96, 255))
    t.rect(3, 3, 13, 13, (56, 62, 82, 255))
    for x, y in [(6, 5), (7, 5), (8, 5), (9, 5), (7, 6), (8, 7), (7, 8), (6, 9), (9, 9), (7, 10), (8, 10)]:
        t.set(x, y, (88, 214, 248, 255))
    sheet.blit(6 * 16, 0, t)

    # 7: Ascent Stairs
    t = Canvas(16, 16, (56, 60, 74, 255))
    for i in range(4):
        y0 = 2 + i * 3
        shade = 154 - i * 22
        t.rect(2, y0, 14, y0 + 2, (shade, shade + 6, shade + 18, 255))
        t.rect(2, y0 + 2, 14, y0 + 3, (36, 38, 50, 255))
    sheet.blit(7 * 16, 0, t)

    # 8: Obsidian Vault Plinth
    t = Canvas(16, 16, (68, 72, 90, 255))
    t.rect(2, 2, 14, 14, (40, 28, 56, 255))
    t.rect(3, 3, 13, 13, (88, 52, 128, 255))
    t.rect(5, 5, 11, 11, (148, 86, 204, 255))
    t.rect(6, 6, 10, 10, (216, 164, 255, 255))
    sheet.blit(8 * 16, 0, t)

    # 9: Underground Stream
    t = Canvas(16, 16, (22, 42, 98, 255))
    for y in (3, 8, 13):
        for x in range(16):
            if (x + y) % 5 in (0, 1):
                t.set(x, y, (52, 92, 168, 255))
    sheet.blit(9 * 16, 0, t)

    sheet.save("tiles/underworld.png")


def build_sprites() -> None:
    # 1. Shadowlord Faulinei (midnight wraith cloak + glowing crimson eyes & aura)
    pal_sl = {
        "k": (14, 10, 22, 255),
        "p": (42, 22, 66, 255),
        "v": (86, 44, 128, 255),
        "r": (244, 42, 58, 255),
        "o": (255, 164, 88, 255),
        "g": (176, 44, 92, 255),
    }
    tile_from_ascii([
        ".....kkkkkk.....",
        "....kppvvppk....",
        "...kpvvvvvvpk...",
        "...kpkkvvkkpk...",
        "...kprkppkrpk...",
        "...kpkkvvkkpk...",
        "..kkppvvvvppkk..",
        ".kppvvgrrgvvppk.",
        ".kpvvpgrrgpvvpk.",
        ".kpvppprrpppvpk.",
        "..kppvvvvvvppk..",
        "..kppvvppvvppk..",
        "..kpvppkkppvpk..",
        "..kppk.kk.kppk..",
        "..kpk..kk..kpk..",
        "...k........k...",
    ], pal_sl).save("sprites/shadowlord.png")

    # 2. Blackthorn Guard (dark iron helm, crimson surcoat, tall halberd)
    pal_bg = {
        "k": (16, 16, 24, 255),
        "s": (132, 142, 160, 255),
        "l": (214, 222, 238, 255),
        "r": (176, 28, 42, 255),
        "b": (112, 20, 32, 255),
        "w": (124, 82, 42, 255),
        "f": (236, 198, 156, 255),
        "g": (238, 196, 62, 255),
    }
    tile_from_ascii([
        "..ll..kkkk......",
        ".llskksssskk....",
        ".llskslsslsk....",
        "..w.ksfkkfsk....",
        "..w..kssssk.....",
        "..w.krrrrrrk....",
        "..wkrrggrrrkk...",
        "..wkrrggrrrsk...",
        "..w.krrbrrrk....",
        "..w..krrrrk.....",
        "..w..kbbbbk.....",
        "..w..ks..sk.....",
        "..w..ks..sk.....",
        "..w..kk..kk.....",
        "..w..kk..kk.....",
        "................",
    ], pal_bg).save("sprites/blackthorn_guard.png")

    # 3. Underworld Gargoyle (crimson-winged horned sentinel)
    pal_gg = {
        "k": (18, 12, 20, 255),
        "r": (168, 42, 46, 255),
        "d": (108, 26, 34, 255),
        "l": (214, 86, 72, 255),
        "y": (255, 222, 74, 255),
        "h": (216, 202, 182, 255),
    }
    tile_from_ascii([
        "....hk....kh....",
        "....kdkkkdk.....",
        ".kk..krrrk..kk..",
        "kddk.kryrk.kddk.",
        "kdrdkkrrrkdkrdk.",
        "kdrlkklllkkdrdk.",
        "kddk.krrrk.kddk.",
        ".kk..krdrk..kk..",
        ".....krrrk......",
        "....kdrdrdk.....",
        "....kdk.kdk.....",
        "....kdk.kdk.....",
        "...khk...khk....",
        "...kk.....kk....",
        "................",
        "................",
    ], pal_gg).save("sprites/gargoyle.png")

    # 4. Sleeping NPC (tucked into blue & gold quilt with pillow and 'Z')
    pal_slp = {
        "k": (20, 22, 34, 255),
        "w": (238, 234, 222, 255),
        "f": (238, 198, 156, 255),
        "h": (146, 86, 42, 255),
        "b": (46, 92, 184, 255),
        "d": (28, 58, 128, 255),
        "g": (244, 208, 76, 255),
        "z": (176, 228, 255, 255),
    }
    tile_from_ascii([
        "..........zzz...",
        "...........z....",
        "..........zzz...",
        "................",
        "...kkkkkkkkkk...",
        "..kwwkhhhhkwwk..",
        "..kwwkffffkwwk..",
        "..kggggggggggk..",
        "..kbbbbbbbbbbk..",
        "..kbbddbbddbbk..",
        "..kbbbbbbbbbbk..",
        "..kbbddbbddbbk..",
        "..kddddddddddk..",
        "...kkkkkkkkkk...",
        "................",
        "................",
    ], pal_slp).save("sprites/sleeping_npc.png")

    # 5. Skiff Rowboat (nimble timber boat with two crossed oars)
    pal_sk = {
        "k": (24, 16, 12, 255),
        "w": (164, 108, 54, 255),
        "d": (108, 66, 30, 255),
        "l": (212, 160, 96, 255),
        "o": (236, 212, 148, 255),
    }
    tile_from_ascii([
        "......k..k......",
        ".....ko..ok.....",
        "....ko....ok....",
        "...kllllllllk...",
        "..klwwwwwwwwlk..",
        ".klwwddddddwwlk.",
        "klwwdwwwwwwdwwlk",
        "klwwdwwwwwwdwwlk",
        "klwwdwwwwwwdwwlk",
        ".klwwddddddwwlk.",
        "..klwwwwwwwwlk..",
        "...kkkkkkkkkk...",
        "....ko....ok....",
        ".....ko..ok.....",
        "......k..k......",
        "................",
    ], pal_sk).save("sprites/skiff.png")

    # 6. Magic Carpet (ornate royal crimson & gold tasseled rug)
    pal_cp = {
        "k": (24, 12, 18, 255),
        "g": (246, 204, 62, 255),
        "r": (184, 28, 46, 255),
        "d": (122, 18, 32, 255),
        "c": (68, 178, 242, 255),
        "w": (248, 244, 224, 255),
    }
    tile_from_ascii([
        "................",
        "................",
        "g.kkkkkkkkkkkk.g",
        ".kggggggggggggk.",
        "gkgrrrrrrrrrrgkg",
        ".kgrddggggddrgk.",
        "gkgrdgcccggdrgkg",
        ".kgrdgwcwggdrgk.",
        "gkgrdgcccggdrgkg",
        ".kgrddggggddrgk.",
        "gkgrrrrrrrrrrgkg",
        ".kggggggggggggk.",
        "g.kkkkkkkkkkkk.g",
        "................",
        "................",
        "................",
    ], pal_cp).save("sprites/carpet.png")

    # 7. Resistance Scout (Sentri — emerald hooded cloak & silver clasp)
    pal_ra = {
        "k": (14, 20, 16, 255),
        "g": (36, 126, 66, 255),
        "l": (76, 178, 98, 255),
        "d": (20, 74, 40, 255),
        "f": (236, 198, 156, 255),
        "s": (212, 224, 238, 255),
        "b": (96, 64, 34, 255),
    }
    tile_from_ascii([
        ".....kkkkkk.....",
        "....kggllggk....",
        "...kglgggglgk...",
        "...kgkffffkgk...",
        "...kgkfkkfkgk...",
        "....kggggggk....",
        "...kgglsslggk...",
        "..kgglgggglggk..",
        "..kggdggggdggk..",
        "...kgdggggdgk...",
        "....kddddddk....",
        "....kbb..bbk....",
        "....kbb..bbk....",
        "....kkk..kkk....",
        "................",
        "................",
    ], pal_ra).save("sprites/resistance_agent.png")

    # 8. Shard of Falsehood (levitating violet-crimson crystal)
    pal_sh = {
        "k": (18, 10, 26, 255),
        "p": (122, 42, 168, 255),
        "v": (184, 72, 232, 255),
        "r": (244, 56, 98, 255),
        "w": (255, 222, 255, 255),
    }
    tile_from_ascii([
        ".......kk.......",
        "......kwwk......",
        ".....kwvvrk.....",
        "....kwvvrrpk....",
        "....kvvrrppk....",
        "...kwvvrrpppk...",
        "...kvvrrrpppk...",
        "...kvrrrppppk...",
        "....kvrrpppk....",
        "....kprrpppk....",
        ".....kprppk.....",
        "......kppk......",
        ".......kk.......",
        ".....k....k.....",
        "......k..k......",
        "................",
    ], pal_sh).save("sprites/shard_prop.png")

    # 9. Flame of Truth (radiant sapphire-cyan & gold sacred flame)
    pal_fl = {
        "k": (18, 30, 58, 255),
        "b": (42, 128, 238, 255),
        "c": (108, 214, 255, 255),
        "w": (244, 252, 255, 255),
        "g": (248, 212, 74, 255),
    }
    tile_from_ascii([
        ".......kk.......",
        "......kcck......",
        ".....kcwwck.....",
        "....kbcwwcbk....",
        "....kbcwwcbk....",
        "...kbbcwwcbbk...",
        "...kbcgwwgcbk...",
        "...kbcgwwgcbk...",
        "..kbbcgwwgcbbk..",
        "..kbbccggccbbk..",
        "...kbbbggbbbk...",
        "....kbbbbbbk....",
        "...kggggggggk...",
        "..kggggggggggk..",
        "...kkkkkkkkkk...",
        "................",
    ], pal_fl).save("sprites/flame_prop.png")


if __name__ == "__main__":
    build_britain_keep_sheet()
    build_underworld_sheet()
    build_sprites()
    print("Generated britannia-5-art tilesets and sprites in", OUT_ROOT)
