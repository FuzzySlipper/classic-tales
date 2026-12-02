#!/usr/bin/env python3
"""
Procedural retro pixel-art generator for the `britannia-art` Rusty Tales asset module.
Produces crisp Ultima IV-inspired 16x16 tilesets, overhead/tactical sprites,
3D first-person dungeon walls (512x128), and cobalt-and-gold UI skin textures.
Uses only Python standard library (zlib + struct) so it runs anywhere reproducibly.
"""
from __future__ import annotations

import math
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


def build_overworld_sheet() -> None:
    sheet = Canvas(16 * 16, 16)

    # 0: Deep Ocean
    t = Canvas(16, 16, (18, 52, 138, 255))
    for y in (3, 9, 14):
        for x in range(16):
            if (x + y) % 5 in (0, 1):
                t.set(x, y, (46, 98, 198, 255))
            elif (x + y) % 5 == 2:
                t.set(x, y, (88, 148, 232, 255))
    sheet.blit(0 * 16, 0, t)

    # 1: Shoals / Coast
    t = Canvas(16, 16, (36, 124, 186, 255))
    for y in (2, 7, 12):
        for x in range(16):
            if (x + y * 2) % 4 in (0, 1):
                t.set(x, y, (98, 192, 232, 255))
            elif (x + y * 2) % 4 == 2:
                t.set(x, y, (175, 232, 248, 255))
    sheet.blit(1 * 16, 0, t)

    # 2: Meadow Grass
    t = Canvas(16, 16, (44, 126, 52, 255))
    for x, y in [(2, 3), (6, 2), (11, 4), (4, 8), (13, 9), (8, 12), (2, 14), (12, 13)]:
        t.set(x, y, (68, 164, 68, 255))
        t.set(x + 1, y - 1, (86, 186, 76, 255))
    for x, y in [(9, 6), (3, 11), (14, 3)]:
        t.set(x, y, (30, 96, 38, 255))
    sheet.blit(2 * 16, 0, t)

    # 3: Forest
    pal_tree = {
        ".": (36, 108, 44, 255),
        "d": (18, 66, 26, 255),
        "g": (34, 102, 38, 255),
        "l": (64, 148, 56, 255),
        "b": (106, 68, 36, 255),
    }
    t = tile_from_ascii([
        "....dd....dd....",
        "...dggd..dggd...",
        "..dglggddglggd..",
        "..dggggddggggd..",
        ".dglggggglggggd.",
        ".dgggggddgggggd.",
        "..ddbbddddbbdd..",
        "....bb....bb....",
        "..dd....dd......",
        ".dggd..dggd..dd.",
        "dglggddglggddggd",
        "dggggddggggdglgd",
        ".ddbbddggggdgggd",
        "...bb..ddbbddbbd",
        ".........bb..bb.",
        "................",
    ], pal_tree)
    sheet.blit(3 * 16, 0, t)

    # 4: Hills
    pal_hill = {
        ".": (44, 126, 52, 255),
        "d": (92, 82, 44, 255),
        "m": (138, 122, 62, 255),
        "l": (178, 160, 88, 255),
    }
    t = tile_from_ascii([
        "................",
        "................",
        "....dddd........",
        "...dmlldd.......",
        "..dmllmmmd..ddd.",
        ".dmmmmmmmmdmlld.",
        "dmmmmmmmmmmmmmmd",
        "dddddddddddddddd",
        "................",
        ".......dddd.....",
        "......dmlldd....",
        "..ddddmllmmmd...",
        ".dmlldmmmmmmmd..",
        "dmmmmmmmmmmmmmd.",
        "ddddddddddddddd.",
        "................",
    ], pal_hill)
    sheet.blit(4 * 16, 0, t)

    # 5: Mountains
    pal_mtn = {
        ".": (46, 86, 58, 255),
        "d": (68, 72, 82, 255),
        "g": (116, 120, 134, 255),
        "l": (162, 168, 182, 255),
        "w": (236, 242, 250, 255),
    }
    t = tile_from_ascii([
        ".......dd.......",
        "......dwwd......",
        ".....dwwwwd.....",
        "....dwwllwwd....",
        "...dggllllggd...",
        "..dggglggggggd..",
        ".dggggdwwdggggd.",
        "dggggdwwwwdggggd",
        "dgggdwwllggdgggd",
        "dggdggllllggdggd",
        "dgdgggglgggggdgd",
        "ddggggggggggggdd",
        "dggggggddggggggd",
        "dgggggddddgggggd",
        "dddddddddddddddd",
        "................",
    ], pal_mtn)
    sheet.blit(5 * 16, 0, t)

    # 6: Swamp
    t = Canvas(16, 16, (56, 88, 48, 255))
    for y in range(16):
        for x in range(16):
            if (x * 3 + y * 5) % 7 == 0:
                t.set(x, y, (88, 62, 108, 255))
            elif (x + y * 2) % 9 == 0:
                t.set(x, y, (118, 162, 62, 255))
    for bx, by in [(4, 5), (11, 10), (7, 13)]:
        t.rect(bx, by, bx + 2, by + 2, (152, 208, 86, 255))
    sheet.blit(6 * 16, 0, t)

    # 7: Lava
    t = Canvas(16, 16, (44, 18, 16, 255))
    for y in range(16):
        for x in range(16):
            v = math.sin(x * 0.7 + y * 0.5) + math.cos(y * 0.8 - x * 0.3)
            if v > 0.7:
                t.set(x, y, (252, 212, 68, 255))
            elif v > 0.1:
                t.set(x, y, (238, 102, 24, 255))
            elif v > -0.4:
                t.set(x, y, (176, 36, 18, 255))
    sheet.blit(7 * 16, 0, t)

    # 8: Cobble Road
    t = Canvas(16, 16, (158, 136, 98, 255))
    for y in range(0, 16, 4):
        for x in range(16):
            t.set(x, y, (114, 96, 68, 255))
        off = 2 if (y // 4) % 2 else 0
        for x in range(off, 16, 5):
            for dy in range(4):
                t.set(x, y + dy, (114, 96, 68, 255))
    for x, y in [(3, 2), (10, 6), (6, 10), (13, 14)]:
        t.set(x, y, (186, 166, 124, 255))
    sheet.blit(8 * 16, 0, t)

    # 9: Timber Bridge
    t = Canvas(16, 16, (36, 114, 184, 255))
    t.rect(0, 2, 16, 14, (132, 86, 44, 255))
    t.rect(0, 2, 16, 4, (92, 56, 26, 255))
    t.rect(0, 12, 16, 14, (92, 56, 26, 255))
    for x in range(0, 16, 3):
        t.rect(x, 4, x + 1, 12, (98, 62, 30, 255))
        t.rect(x + 1, 5, x + 2, 11, (162, 112, 60, 255))
    sheet.blit(9 * 16, 0, t)

    # 10: Castle Britannia
    pal_castle = {
        ".": (44, 126, 52, 255),
        "b": (32, 34, 46, 255),
        "s": (184, 190, 204, 255),
        "w": (232, 236, 244, 255),
        "d": (118, 124, 138, 255),
        "g": (244, 200, 56, 255),
        "r": (204, 42, 48, 255),
    }
    t = tile_from_ascii([
        ".r......g......r",
        ".rr....ggg....rr",
        ".b.b..b.b.b..b.b",
        ".wsw..wwsww..wsw",
        ".wswbbwwswwbbwsw",
        ".wswsswwswwsswsw",
        ".wswwwwwwwwwwsw.",
        ".wswwdwwwdwwwsw.",
        ".wswdddddddwwsw.",
        ".wswwsbbbswwwsw.",
        ".wswwsbbbswwwsw.",
        ".wswwsbbbswwwsw.",
        ".wswwsbbbswwwsw.",
        ".ddddsbbbsddddd.",
        ".....sssss......",
        "................",
    ], pal_castle)
    sheet.blit(10 * 16, 0, t)

    # 11: Virtue Town
    pal_town = {
        ".": (44, 126, 52, 255),
        "r": (176, 62, 44, 255),
        "R": (214, 92, 62, 255),
        "w": (222, 212, 188, 255),
        "s": (146, 142, 136, 255),
        "b": (44, 34, 28, 255),
        "y": (244, 212, 92, 255),
    }
    t = tile_from_ascii([
        "................",
        "...rr......rr...",
        "..rRRr....rRRr..",
        ".rRRRRr..rRRRRr.",
        ".bbbbbb..bbbbbb.",
        ".wwywwb..bwwyww.",
        ".wwwwwb..bwwwww.",
        ".wwbwwbbbbwwbww.",
        ".ssssssssssssss.",
        ".swwwsrrrrswwws.",
        ".swywsrRRrswyws.",
        ".swwwsbbbbsswws.",
        ".swwbswwbwsbwws.",
        ".ssssssssssssss.",
        "......bbbb......",
        "................",
    ], pal_town)
    sheet.blit(11 * 16, 0, t)

    # 12: Shrine of Virtue (Golden Ankh)
    pal_shrine = {
        ".": (44, 126, 52, 255),
        "s": (216, 220, 228, 255),
        "d": (142, 148, 162, 255),
        "g": (248, 206, 58, 255),
        "G": (255, 242, 152, 255),
        "o": (178, 122, 24, 255),
    }
    t = tile_from_ascii([
        "................",
        "......gggg......",
        ".....gG..Gg.....",
        ".....gG..Gg.....",
        "......gGGg......",
        "....oggGGggo....",
        "....oGGGGGG.....",
        "......gGGg......",
        "......gGGg......",
        "......gGGg......",
        "....ssgGGgss....",
        "...ssssssssss...",
        "..sdddddddddd...",
        ".ssssssssssssss.",
        ".dddddddddddddd.",
        "................",
    ], pal_shrine)
    sheet.blit(12 * 16, 0, t)

    # 13: Dungeon Hythloth Entrance
    pal_dung = {
        ".": (92, 82, 68, 255),
        "d": (62, 64, 72, 255),
        "s": (118, 122, 134, 255),
        "k": (18, 16, 22, 255),
        "f": (248, 152, 36, 255),
        "y": (255, 232, 118, 255),
    }
    t = tile_from_ascii([
        "....dddddddd....",
        "..ddssssssssdd..",
        ".dsskkkkkkkkssd.",
        ".dskkkkkkkkkksd.",
        "dskkkkkkkkkkkksd",
        "dsykkkkkkkkkkysd",
        "dsfkkkkkkkkkkfsd",
        "dskkkksssskkkksd",
        "dskkkkddddkkkksd",
        "dskkkksssskkkksd",
        "dskkkkddddkkkksd",
        "dskkkksssskkkksd",
        "dsddddddddddddsd",
        "dddddddddddddddd",
        "................",
        "................",
    ], pal_dung)
    sheet.blit(13 * 16, 0, t)

    # 14: Moongate Pedestal
    pal_gate = {
        ".": (44, 126, 52, 255),
        "s": (152, 162, 182, 255),
        "d": (86, 94, 114, 255),
        "b": (64, 134, 224, 255),
        "c": (132, 214, 255, 255),
    }
    t = tile_from_ascii([
        "................",
        ".....ssssss.....",
        "...ssddddddss...",
        "..sd..bbbb..ds..",
        ".sd..bccccb..ds.",
        ".sd.bc....cb.ds.",
        ".sd.b..cc..b.ds.",
        ".sd.b..cc..b.ds.",
        ".sd.bc....cb.ds.",
        ".sd..bccccb..ds.",
        "..sd..bbbb..ds..",
        "...ssddddddss...",
        ".....ssssss.....",
        "................",
        "................",
        "................",
    ], pal_gate)
    sheet.blit(14 * 16, 0, t)

    # 15: Dock / Wharf
    t = Canvas(16, 16, (36, 124, 186, 255))
    t.rect(0, 3, 14, 13, (148, 98, 52, 255))
    for x in range(0, 14, 3):
        t.rect(x, 3, x + 1, 13, (96, 60, 28, 255))
    for px, py in [(2, 3), (12, 3), (2, 11), (12, 11)]:
        t.rect(px, py, px + 2, py + 2, (206, 166, 96, 255))
    sheet.blit(15 * 16, 0, t)

    sheet.save("tiles/overworld.png")


def build_town_sheet() -> None:
    sheet = Canvas(16 * 16, 16)

    # 0: Town Cobblestone
    t = Canvas(16, 16, (124, 124, 134, 255))
    for y in range(0, 16, 4):
        for x in range(16):
            t.set(x, y, (84, 86, 96, 255))
        off = 3 if (y // 4) % 2 else 0
        for x in range(off, 16, 6):
            for dy in range(4):
                t.set(x, y + dy, (84, 86, 96, 255))
    for x, y in [(2, 2), (9, 6), (5, 10), (13, 14)]:
        t.set(x, y, (158, 160, 172, 255))
    sheet.blit(0 * 16, 0, t)

    # 1: Town Grass
    t = Canvas(16, 16, (52, 136, 58, 255))
    for x, y in [(3, 4), (10, 3), (6, 10), (12, 12)]:
        t.set(x, y, (84, 178, 78, 255))
    sheet.blit(1 * 16, 0, t)

    # 2: Brick Wall
    t = Canvas(16, 16, (148, 136, 124, 255))
    for y in range(0, 16, 4):
        t.rect(0, y, 16, y + 1, (64, 58, 56, 255))
        off = 4 if (y // 4) % 2 else 0
        for x in range(off, 16, 8):
            t.rect(x, y, x + 1, y + 4, (64, 58, 56, 255))
        t.rect(1, y + 1, 15, y + 2, (184, 174, 162, 255))
    sheet.blit(2 * 16, 0, t)

    # 3: Oak Door
    t = Canvas(16, 16, (118, 72, 34, 255))
    t.rect(0, 0, 16, 2, (74, 44, 18, 255))
    t.rect(0, 0, 2, 16, (74, 44, 18, 255))
    t.rect(14, 0, 16, 16, (74, 44, 18, 255))
    for x in (5, 10):
        t.rect(x, 2, x + 1, 16, (88, 52, 24, 255))
    t.rect(11, 8, 13, 10, (242, 204, 72, 255))
    sheet.blit(3 * 16, 0, t)

    # 4: Water Moat
    t = Canvas(16, 16, (28, 84, 168, 255))
    for y in (4, 11):
        for x in range(16):
            if (x + y) % 4 < 2:
                t.set(x, y, (82, 156, 228, 255))
    sheet.blit(4 * 16, 0, t)

    # 5: Stone Bridge
    t = Canvas(16, 16, (162, 154, 138, 255))
    t.rect(0, 0, 16, 2, (98, 92, 82, 255))
    t.rect(0, 14, 16, 16, (98, 92, 82, 255))
    for x in range(0, 16, 4):
        t.rect(x, 2, x + 1, 14, (116, 108, 96, 255))
    sheet.blit(5 * 16, 0, t)

    # 6: Royal Carpet
    t = Canvas(16, 16, (168, 28, 38, 255))
    t.rect(0, 0, 16, 2, (238, 196, 56, 255))
    t.rect(0, 14, 16, 16, (238, 196, 56, 255))
    t.rect(4, 6, 12, 10, (204, 48, 52, 255))
    sheet.blit(6 * 16, 0, t)

    # 7: Shop Counter
    t = Canvas(16, 16, (108, 66, 32, 255))
    t.rect(0, 2, 16, 14, (152, 102, 54, 255))
    t.rect(0, 2, 16, 4, (194, 142, 84, 255))
    t.rect(0, 12, 16, 14, (74, 44, 18, 255))
    sheet.blit(7 * 16, 0, t)

    # 8: Wooden Floor
    t = Canvas(16, 16, (132, 92, 52, 255))
    for y in range(0, 16, 4):
        t.rect(0, y, 16, y + 1, (92, 60, 32, 255))
    sheet.blit(8 * 16, 0, t)

    # 9: Golden Throne / Altar
    t = Canvas(16, 16, (168, 28, 38, 255))
    t.rect(3, 2, 13, 14, (226, 182, 48, 255))
    t.rect(5, 4, 11, 11, (252, 224, 116, 255))
    t.rect(6, 5, 10, 9, (186, 36, 44, 255))
    sheet.blit(9 * 16, 0, t)

    # 10: Fountain
    t = Canvas(16, 16, (124, 124, 134, 255))
    t.rect(2, 2, 14, 14, (182, 188, 198, 255))
    t.rect(4, 4, 12, 12, (58, 148, 224, 255))
    t.rect(6, 6, 10, 10, (168, 232, 255, 255))
    sheet.blit(10 * 16, 0, t)

    # 11: Town Oak Tree
    t = Canvas(16, 16, (52, 136, 58, 255))
    t.rect(6, 10, 10, 15, (108, 68, 34, 255))
    t.rect(3, 2, 13, 11, (26, 86, 34, 255))
    t.rect(4, 3, 12, 9, (48, 132, 48, 255))
    t.rect(5, 4, 10, 7, (78, 168, 66, 255))
    sheet.blit(11 * 16, 0, t)

    # 12: Pressure Plate Switch
    t = Canvas(16, 16, (66, 68, 78, 255))
    t.rect(2, 2, 14, 14, (194, 154, 46, 255))
    t.rect(4, 4, 12, 12, (242, 206, 82, 255))
    t.rect(6, 6, 10, 10, (142, 106, 28, 255))
    sheet.blit(12 * 16, 0, t)

    # 13: Dungeon Flagstone
    t = Canvas(16, 16, (58, 60, 70, 255))
    for y in range(0, 16, 8):
        t.rect(0, y, 16, y + 1, (38, 40, 48, 255))
        off = 4 if (y // 8) % 2 else 0
        for x in range(off, 16, 8):
            t.rect(x, y, x + 1, y + 8, (38, 40, 48, 255))
    t.set(3, 3, (78, 82, 94, 255))
    t.set(11, 11, (78, 82, 94, 255))
    sheet.blit(13 * 16, 0, t)

    # 14: Dungeon Secret Stone Wall
    t = Canvas(16, 16, (88, 92, 106, 255))
    t.rect(0, 0, 16, 2, (46, 48, 58, 255))
    t.rect(0, 14, 16, 16, (46, 48, 58, 255))
    t.rect(0, 7, 16, 8, (46, 48, 58, 255))
    t.rect(7, 0, 8, 8, (46, 48, 58, 255))
    t.rect(3, 8, 4, 16, (46, 48, 58, 255))
    t.rect(12, 8, 13, 16, (46, 48, 58, 255))
    t.rect(1, 2, 6, 3, (124, 130, 148, 255))
    t.rect(9, 2, 15, 3, (124, 130, 148, 255))
    sheet.blit(14 * 16, 0, t)

    # 15: Dungeon Lava Pit
    t = Canvas(16, 16, (52, 16, 14, 255))
    t.rect(2, 2, 14, 14, (214, 62, 20, 255))
    t.rect(4, 4, 12, 12, (248, 148, 34, 255))
    t.rect(6, 6, 10, 10, (255, 224, 96, 255))
    sheet.blit(15 * 16, 0, t)

    sheet.save("tiles/town.png")


def build_sprites() -> None:
    def save_sprite(name: str, rows: list[str], pal: dict[str, tuple[int, int, int, int]]) -> None:
        c = tile_from_ascii(rows, pal)
        c.save(f"sprites/{name}.png")

    # Avatar on foot (royal blue cloak, gold trim, silver ankh)
    save_sprite("avatar_foot", [
        "......bbbb......",
        ".....bBBBBb.....",
        "....bBBggBBb....",
        "....bBssssBb....",
        "....bBskksBb....",
        ".....bssssb.....",
        "....bBBggBBb....",
        "...bBBBBBBBBb...",
        "..bBBgBBBBgBBb..",
        "..bBBbBggBbBBb..",
        "...bb.bBBb.bb...",
        ".....bBBBBb.....",
        ".....bB..Bb.....",
        "....bBB..BBb....",
        "....bbb..bbb....",
        "................",
    ], {
        "b": (16, 18, 28, 255),
        "B": (44, 92, 206, 255),
        "g": (246, 204, 62, 255),
        "s": (238, 198, 162, 255),
        "k": (28, 28, 42, 255),
    })

    # Frigate Ship (classic Ultima sails!)
    save_sprite("ship", [
        ".......rr.......",
        ".......rrr......",
        ".......b........",
        ".....bbwbb......",
        "....bwwwwwb.....",
        "...bwwwgwwwb....",
        "...bwwwwwwwb....",
        "...bwwwwwwwb....",
        "....bbbwbbb.....",
        ".bb....b....bb..",
        "bmmbbbbbbbbbmmb.",
        ".bmmmmmmmmmmmb..",
        "..bdddddddbbb...",
        "...bbbbbbbbb....",
        "....cc...cc.....",
        "................",
    ], {
        "b": (24, 18, 14, 255),
        "r": (218, 44, 48, 255),
        "w": (244, 242, 232, 255),
        "g": (244, 196, 54, 255),
        "m": (152, 96, 48, 255),
        "d": (98, 58, 26, 255),
        "c": (168, 226, 252, 255),
    })

    # Chestnut Steed (Horse)
    save_sprite("horse", [
        "..........bb....",
        ".........bmmb...",
        "........bmmkmb..",
        "........bmmmmmb.",
        ".......bdmmbbb..",
        "...bbbbbdmmb....",
        "..bmmBBBBmmb....",
        ".bmmmBggBmmb....",
        ".bmmmmBBmmmb....",
        ".bmmmmmmmmmb....",
        "..bmmbbbbmmb....",
        "..bmb....bmb....",
        "..bmb....bmb....",
        "..bbb....bbb....",
        "................",
        "................",
    ], {
        "b": (22, 16, 14, 255),
        "m": (158, 92, 46, 255),
        "d": (96, 52, 24, 255),
        "k": (20, 20, 24, 255),
        "B": (44, 92, 206, 255),
        "g": (246, 204, 62, 255),
    })

    # Hot-Air Balloon (classic Ultima IV!)
    save_sprite("balloon", [
        ".....bbbbbb.....",
        "...bbryggyrbb...",
        "..bryggryggyrb..",
        ".bryggryggrygrb.",
        ".bryggryggrygrb.",
        ".bryggryggrygrb.",
        "..bryggryggyrb..",
        "...bryggrygrb...",
        "....bbrggyrb....",
        ".....b.bb.b.....",
        "......b..b......",
        ".....bmmmmb.....",
        ".....bmddmb.....",
        ".....bbbbbb.....",
        "................",
        "................",
    ], {
        "b": (22, 18, 26, 255),
        "r": (214, 46, 48, 255),
        "y": (248, 208, 62, 255),
        "g": (52, 118, 218, 255),
        "m": (168, 114, 58, 255),
        "d": (112, 72, 34, 255),
    })

    # Lord British
    save_sprite("lord_british", [
        "....g.g..g.g....",
        "....gggggggg....",
        "....bssssssb....",
        "....bskssksb....",
        ".....bssssb.....",
        "...bbrrrrrrbb...",
        "..brrggggggrrb..",
        "..brrrrrrrrrrb..",
        "..brrgrrrrgrrb..",
        "...bbrrrrrrbb...",
        "....brrrrrrb....",
        "....brr..rrb....",
        "....brr..rrb....",
        "....bbb..bbb....",
        "................",
        "................",
    ], {
        "b": (20, 16, 24, 255),
        "g": (248, 208, 56, 255),
        "s": (240, 202, 168, 255),
        "k": (28, 28, 36, 255),
        "r": (196, 36, 46, 255),
    })

    # Iolo the Bard
    save_sprite("iolo", [
        ".....bbbbbb.....",
        "....bGGGGGGb....",
        "....bssssssb....",
        "....bskssksb....",
        ".....bssssb.....",
        "...bbGGGGGGbb...",
        "..bGGGGGGyyGGb..",
        "..bGGGGGyyyyGb..",
        "..bGGGGGGyyGGb..",
        "...bbGGGGGGbb...",
        "....bGGGGGGb....",
        "....bGG..GGb....",
        "....bmm..mmb....",
        "....bbb..bbb....",
        "................",
        "................",
    ], {
        "b": (20, 20, 24, 255),
        "G": (48, 148, 68, 255),
        "s": (238, 198, 162, 255),
        "k": (28, 28, 36, 255),
        "y": (232, 174, 68, 255),
        "m": (122, 76, 38, 255),
    })

    # Shamino the Ranger
    save_sprite("shamino", [
        ".....bbbbbb.....",
        "....bddddddbb...",
        "....bssssssbmb..",
        "....bskssksbmb..",
        ".....bssssb.mb..",
        "...bbddddddbm...",
        "..bddddggddbm...",
        "..bddddddddbm...",
        "..bddddddddbm...",
        "...bbddddddbb...",
        "....bddddddmb...",
        "....bdd..ddb....",
        "....bmm..mmb....",
        "....bbb..bbb....",
        "................",
        "................",
    ], {
        "b": (18, 22, 18, 255),
        "d": (36, 98, 52, 255),
        "g": (214, 178, 68, 255),
        "s": (236, 196, 160, 255),
        "k": (24, 24, 30, 255),
        "m": (152, 98, 48, 255),
    })

    # Dupre the Paladin
    save_sprite("dupre", [
        ".....bggggb.....",
        "....bccccccb....",
        "....bckcckcb....",
        ".....bccccb.....",
        "...bbccccccbb...",
        "..bccrccccrccb..",
        "..bccrrrrrrccb..",
        "..bcccrccrcccbb.",
        "..bcccccccccrrb.",
        "...bbccccccbrrb.",
        "....bccccccbbb..",
        "....bcc..ccb....",
        "....bcc..ccb....",
        "....bbb..bbb....",
        "................",
        "................",
    ], {
        "b": (22, 24, 32, 255),
        "c": (196, 204, 218, 255),
        "r": (204, 42, 48, 255),
        "g": (246, 204, 62, 255),
        "k": (26, 28, 38, 255),
    })

    # Hawkwind / Druid / Shopkeeper
    save_sprite("hawkwind", [
        ".....bbbbbb.....",
        "....bppppppb....",
        "....bssssssb....",
        "....bskssksb....",
        "....bswwwwsb....",
        "...bbppggppbb...",
        "..bpppggggpppb..",
        "..bppppppppppb..",
        "..bppppggppppb..",
        "...bbppppppbb...",
        "....bppppppb....",
        "....bppppppb....",
        "....bppppppb....",
        "....bbbbbbbb....",
        "................",
        "................",
    ], {
        "b": (20, 16, 30, 255),
        "p": (94, 52, 168, 255),
        "g": (248, 216, 78, 255),
        "s": (236, 198, 168, 255),
        "w": (232, 236, 244, 255),
        "k": (26, 24, 38, 255),
    })

    save_sprite("druid_elder", [
        ".....bbbbbb.....",
        "....bwwwwwwb....",
        "....bssssssb....",
        "....bskssksb....",
        "....bswwwwsb....",
        "...bbwwwwwwbb...",
        "..bwwGGGGGGwwb..",
        "..bwwwwwwwwwwb..",
        "..bwwwGGGGwwwb..",
        "...bbwwwwwwbb...",
        "....bwwwwwwb....",
        "....bwwwwwwb....",
        "....bwwwwwwb....",
        "....bbbbbbbb....",
        "................",
        "................",
    ], {
        "b": (24, 26, 24, 255),
        "w": (226, 224, 212, 255),
        "G": (54, 146, 66, 255),
        "s": (236, 196, 164, 255),
        "k": (28, 28, 34, 255),
    })

    save_sprite("shopkeeper", [
        ".....bbbbbb.....",
        "....bmmmmmmb....",
        "....bssssssb....",
        "....bskssksb....",
        ".....bssssb.....",
        "...bboooooobb...",
        "..boowwwwwwoob..",
        "..boowwwwwwoob..",
        "..boowwwwwwoob..",
        "...bboooooobb...",
        "....bmmmmmmb....",
        "....bmm..mmb....",
        "....bbb..bbb....",
        "................",
        "................",
        "................",
    ], {
        "b": (22, 18, 16, 255),
        "m": (132, 82, 44, 255),
        "o": (196, 126, 46, 255),
        "w": (236, 230, 214, 255),
        "s": (238, 198, 164, 255),
        "k": (26, 26, 32, 255),
    })

    # Glowing Moongate Vortex Prop
    save_sprite("moongate_prop", [
        ".....cccccc.....",
        "...ccbbbbbbcc...",
        "..cbBBccccBBbc..",
        ".cbBccwwwwccBbc.",
        ".cbBcwccccwcBbc.",
        ".cbBcwbbbbwcBbc.",
        ".cbBcwbbbbwcBbc.",
        ".cbBcwbbbbwcBbc.",
        ".cbBcwccccwcBbc.",
        ".cbBccwwwwccBbc.",
        "..cbBBccccBBbc..",
        "...ccbbbbbbcc...",
        "....ssbbbbss....",
        "...ssssssssss...",
        "................",
        "................",
    ], {
        "b": (28, 72, 188, 255),
        "B": (58, 138, 242, 255),
        "c": (138, 222, 255, 255),
        "w": (232, 248, 255, 255),
        "s": (146, 152, 168, 255),
    })

    # Golden Ankh Prop
    save_sprite("shrine_ankh", [
        "......gggg......",
        ".....gG..Gg.....",
        ".....gG..Gg.....",
        "......gGGg......",
        "...gggGGGGggg...",
        "...gGGGGGGGGg...",
        "......gGGg......",
        "......gGGg......",
        "......gGGg......",
        "......gGGg......",
        "....ssgGGgss....",
        "...ssssssssss...",
        "..sdddddddddd...",
        "................",
        "................",
        "................",
    ], {
        "g": (216, 164, 34, 255),
        "G": (255, 236, 128, 255),
        "s": (212, 216, 224, 255),
        "d": (132, 138, 152, 255),
    })

    # Monsters
    save_sprite("orc", [
        ".....bbbbbb.....",
        "....bGGGGGGb....",
        "....bGrGGrGb....",
        "....bGwGGwGb....",
        "...bbmmmmmmbb...",
        "..bGGmmmmmmGGb..",
        "..bGGmmmmmmGGb..",
        "..bGGmmmmmmGGb..",
        "...bbmmmmmmbb...",
        "....bGGGGGGb....",
        "....bGG..GGb....",
        "....bmm..mmb....",
        "....bbb..bbb....",
        "................",
        "................",
        "................",
    ], {
        "b": (20, 22, 18, 255),
        "G": (82, 134, 58, 255),
        "r": (224, 52, 46, 255),
        "w": (238, 236, 218, 255),
        "m": (114, 72, 42, 255),
    })

    save_sprite("skeleton", [
        ".....bbbbbb.....",
        "....bwwwwwwb....",
        "....bwkwwkwb....",
        "....bwwwwwwb....",
        ".....bkwkwb.....",
        "....bbwwwwbb....",
        "..bwwbwbbwbwwb..",
        "..bw.bwwwwb.wb..",
        ".....bwbbwb.....",
        ".....bwwwwb.....",
        ".....bw..wb.....",
        ".....bw..wb.....",
        "....bww..wwb....",
        "....bbb..bbb....",
        "................",
        "................",
    ], {
        "b": (22, 22, 28, 255),
        "w": (234, 232, 220, 255),
        "k": (34, 32, 42, 255),
    })

    save_sprite("headless", [
        "................",
        "................",
        "....bbbbbbbb....",
        "...bssssssssb...",
        "..bssmmssmmssb..",
        "..bssmmmmmmssb..",
        "..bssmmmmmmssb..",
        "..bssssssssssb..",
        "...bbmmmmmmbb...",
        "....bmmmmmmb....",
        "....bss..ssb....",
        "....bss..ssb....",
        "....bbb..bbb....",
        "................",
        "................",
        "................",
    ], {
        "b": (22, 18, 16, 255),
        "s": (208, 152, 118, 255),
        "m": (122, 74, 48, 255),
    })

    save_sprite("troll", [
        "....bbbbbbbb....",
        "...bggggggggb...",
        "...bgrggggrgb...",
        "..bggggggggggb..",
        ".bggddddddddggb.",
        ".bggddddddddggb.",
        ".bggddddddddggb.",
        ".bggddddddddggb.",
        "..bbddddddddbb..",
        "...bggggggggb...",
        "...bggg..gggb...",
        "...bggg..gggb...",
        "..bgggg..ggggb..",
        "..bbbbb..bbbbb..",
        "................",
        "................",
    ], {
        "b": (18, 24, 18, 255),
        "g": (62, 128, 72, 255),
        "d": (86, 62, 42, 255),
        "r": (244, 204, 62, 255),
    })

    save_sprite("ettin", [
        "..bbbb....bbbb..",
        ".bssssb..bssssb.",
        ".bskskb..bskskb.",
        "..bssssssssssb..",
        ".bmmmmmmmmmmmmb.",
        ".bmmmmmmmmmmmmb.",
        ".bmmddddddddmmb.",
        ".bmmddddddddmmb.",
        "..bbddddddddbb..",
        "...bmmmmmmmmb...",
        "...bmmm..mmmb...",
        "...bmmm..mmmb...",
        "..bmmmm..mmmmb..",
        "..bbbbb..bbbbb..",
        "................",
        "................",
    ], {
        "b": (22, 18, 16, 255),
        "s": (212, 164, 126, 255),
        "m": (146, 94, 56, 255),
        "d": (88, 56, 36, 255),
        "k": (24, 22, 26, 255),
    })

    save_sprite("sea_serpent", [
        ".........bbbb...",
        "........bGGGGb..",
        ".......bGyGGGb..",
        "......bGGGGGGb..",
        ".......bbGGGGb..",
        "...bbbb..bGGGb..",
        "..bGGGGbbGGGGb..",
        ".bGGllGGGGGGb...",
        ".bGGllGGGGbb....",
        "..bGGGGGGb..cc..",
        "...bbbbbb..cccc.",
        ".cc....cccc.....",
        "................",
        "................",
        "................",
        "................",
    ], {
        "b": (14, 34, 26, 255),
        "G": (36, 152, 118, 255),
        "l": (118, 224, 178, 255),
        "y": (252, 222, 68, 255),
        "c": (146, 224, 252, 255),
    })

    save_sprite("daemon", [
        ".bb..........bb.",
        "bRRb..bbbb..bRRb",
        "bRRRbbrrrrbbRRRb",
        "bRRRbrryyrbrRRRb",
        "bRRRbrrrrrbrRRRb",
        ".bRRbbrrrrbbRRb.",
        "..bRrrrrrrrrRb..",
        "...brrrrrrrrb...",
        "...brrgggggrb...",
        "....brrrrrrb....",
        "....brr..rrb....",
        "....brr..rrb....",
        "...bRRR..RRRb...",
        "...bbbb..bbbb...",
        "................",
        "................",
    ], {
        "b": (24, 10, 14, 255),
        "r": (204, 34, 42, 255),
        "R": (132, 20, 32, 255),
        "y": (255, 226, 78, 255),
        "g": (244, 168, 42, 255),
    })


def build_dungeon_walls() -> None:
    # 512x128: [0..128 wall] [128..256 door] [256..384 floor] [384..512 ceiling]
    c = Canvas(512, 128, (36, 38, 48, 255))

    # Wall: dark blue-grey Britannia dungeon ashlar bricks
    for y in range(128):
        for x in range(128):
            row = y // 16
            off = 16 if row % 2 else 0
            bx = (x + off) % 32
            by = y % 16
            if bx == 0 or by == 0:
                c.set(x, y, (22, 24, 32, 255))
            elif bx == 1 or by == 1:
                c.set(x, y, (88, 94, 114, 255))
            else:
                shade = ((x * 7 + y * 13) % 11) - 5
                c.set(x, y, (62 + shade, 66 + shade, 82 + shade, 255))

    # Door: stone surround + iron-bound oak arch
    for y in range(128):
        for x in range(128):
            c.set(128 + x, y, c.px[y * 512 + x])
    c.rect(128 + 24, 20, 128 + 104, 128, (38, 24, 14, 255))
    c.rect(128 + 28, 24, 128 + 100, 128, (108, 66, 34, 255))
    for px in range(28, 100, 12):
        c.rect(128 + px, 24, 128 + px + 2, 128, (72, 42, 20, 255))
    for band_y in (42, 92):
        c.rect(128 + 28, band_y, 128 + 100, band_y + 8, (54, 58, 68, 255))
    c.rect(128 + 84, 70, 128 + 94, 80, (236, 194, 58, 255))

    # Floor: slate dungeon flagstones
    for y in range(128):
        for x in range(128):
            if x % 32 == 0 or y % 32 == 0:
                c.set(256 + x, y, (26, 28, 36, 255))
            else:
                shade = ((x * 5 + y * 9) % 9) - 4
                c.set(256 + x, y, (48 + shade, 50 + shade, 62 + shade, 255))

    # Ceiling: deep cavern vault
    for y in range(128):
        for x in range(128):
            shade = ((x * 3 + y * 7) % 7) - 3
            c.set(384 + x, y, (22 + shade, 24 + shade, 34 + shade, 255))

    c.save("walls/hythloth_stone.png")


def build_skin_art() -> None:
    # Panel tile (32x32 deep midnight blue with subtle weave)
    panel = Canvas(32, 32, (16, 24, 52, 240))
    for y in range(32):
        for x in range(32):
            if (x + y) % 8 == 0:
                panel.set(x, y, (22, 34, 70, 240))
    panel.save("skins/britannia_panel.png")

    # Frame (24x24, 8px slice, antique gold border)
    frame = Canvas(24, 24, (0, 0, 0, 0))
    frame.rect(0, 0, 24, 24, (196, 156, 52, 255))
    frame.rect(2, 2, 22, 22, (112, 82, 24, 255))
    frame.rect(4, 4, 20, 20, (242, 206, 86, 255))
    frame.rect(6, 6, 18, 18, (0, 0, 0, 0))
    frame.save("skins/britannia_frame.png")

    # Button (16x16, 4px slice, royal blue with gold edge)
    btn = Canvas(16, 16, (30, 48, 102, 255))
    btn.rect(0, 0, 16, 2, (222, 182, 64, 255))
    btn.rect(0, 14, 16, 16, (146, 112, 36, 255))
    btn.rect(0, 0, 2, 16, (222, 182, 64, 255))
    btn.rect(14, 0, 16, 16, (146, 112, 36, 255))
    btn.save("skins/britannia_button.png")


def main() -> None:
    build_overworld_sheet()
    build_town_sheet()
    build_sprites()
    build_dungeon_walls()
    build_skin_art()
    print("Generated britannia-art assets in", OUT_ROOT)


if __name__ == "__main__":
    main()
