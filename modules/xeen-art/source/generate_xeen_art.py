#!/usr/bin/env python3
"""Deterministic procedural VGA pixel-art generator for modules/xeen-art.

Generates:
  - tiles/xeen_outdoor.png   (256x32, 8 frames of 32x32)
  - walls/dwarven_mine.png   (512x128, 4 regions of 128x128: wall, door, floor, ceiling)
  - sprites/*.png            (32x32 upright 3D billboard props and monsters)
"""
from __future__ import annotations

import os
import struct
import zlib
from pathlib import Path

ART_ROOT = Path(__file__).resolve().parent.parent


def write_png(path: Path, width: int, height: int, pixels: list[list[tuple[int, int, int, int]]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        row = pixels[y]
        for x in range(width):
            r, g, b, a = row[x]
            raw.extend((r, g, b, a))

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    path.write_bytes(png)


class Canvas:
    def __init__(self, w: int, h: int, bg: tuple[int, int, int, int] = (0, 0, 0, 0)):
        self.w = w
        self.h = h
        self.px = [[bg for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[y][x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(min(x0, x1), y, max(x0, x1), y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, min(y0, y1), x, max(y0, y1), col)

    def circle(self, cx: float, cy: float, r: float, col: tuple[int, int, int, int]) -> None:
        r2 = r * r
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.set(x, y, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def outline(self, col: tuple[int, int, int, int] = (20, 18, 24, 255)) -> None:
        to_outline: list[tuple[int, int]] = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[y][x][3] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and self.px[ny][nx][3] > 0:
                            to_outline.append((x, y))
                            break
        for x, y in to_outline:
            self.px[y][x] = col

    def blit(self, src: "Canvas", dx: int, dy: int) -> None:
        for y in range(src.h):
            for x in range(src.w):
                c = src.px[y][x]
                if c[3] > 0:
                    self.set(dx + x, dy + y, c)


def hhash(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return n ^ (n >> 16)


def rgba(r: int, g: int, b: int, a: int = 255) -> tuple[int, int, int, int]:
    return (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)), a)


def build_outdoor_tileset() -> None:
    sheet = Canvas(256, 32, rgba(0, 0, 0, 255))

    # 0: Sunlit Meadow Grass (emerald & wildflowers)
    c = Canvas(32, 32, rgba(64, 152, 58))
    for y in range(32):
        for x in range(32):
            v = hhash(x, y, 1) % 100
            if v < 18:
                c.set(x, y, rgba(46, 126, 44))
            elif v < 36:
                c.set(x, y, rgba(84, 174, 68))
            elif v < 41:
                c.set(x, y, rgba(108, 194, 82))
    # Tiny meadow flowers
    for fx, fy, fc in [(6, 8, rgba(246, 222, 88)), (22, 19, rgba(250, 240, 210)), (14, 26, rgba(124, 188, 248)), (26, 7, rgba(246, 222, 88))]:
        c.set(fx, fy, fc)
        c.set(fx + 1, fy, rgba(84, 174, 68))
    sheet.blit(c, 0, 0)

    # 1: Sunlit Cobble & Ochre Road
    c = Canvas(32, 32, rgba(182, 146, 98))
    for y in range(32):
        for x in range(32):
            v = hhash(x, y, 2) % 100
            if v < 22:
                c.set(x, y, rgba(154, 120, 78))
            elif v < 42:
                c.set(x, y, rgba(204, 168, 118))
            elif v < 52:
                c.set(x, y, rgba(134, 102, 66))
    # Border cobblestones
    for i in range(0, 32, 6):
        c.rect(i + 1, 1, i + 4, 3, rgba(146, 142, 134))
        c.rect(i + 2, 28, i + 5, 30, rgba(146, 142, 134))
    sheet.blit(c, 32, 0)

    # 2: Sparkling Azure River Water
    c = Canvas(32, 32, rgba(32, 108, 192))
    for y in range(32):
        for x in range(32):
            wave = (x + (y // 4) * 5) % 16
            if y % 6 == 1 and wave in (2, 3, 4, 5):
                c.set(x, y, rgba(112, 196, 248))
            elif y % 6 == 2 and wave in (3, 4):
                c.set(x, y, rgba(196, 238, 255))
            elif (hhash(x, y, 3) % 7) == 0:
                c.set(x, y, rgba(24, 86, 162))
            elif (hhash(x, y, 3) % 11) == 0:
                c.set(x, y, rgba(52, 136, 214))
    sheet.blit(c, 64, 0)

    # 3: Wooden Plank Bridge
    c = Canvas(32, 32, rgba(128, 86, 48))
    for y in range(32):
        if y % 4 == 0:
            c.hline(0, 31, y, rgba(72, 46, 24))
        else:
            for x in range(32):
                v = hhash(x, y, 4) % 3
                col = [rgba(142, 98, 56), rgba(124, 82, 46), rgba(156, 112, 66)][v]
                c.set(x, y, col)
    c.rect(0, 0, 2, 31, rgba(92, 60, 32))
    c.rect(29, 0, 31, 31, rgba(92, 60, 32))
    for ny in (3, 11, 19, 27):
        c.set(1, ny, rgba(184, 186, 192))
        c.set(30, ny, rgba(184, 186, 192))
    sheet.blit(c, 96, 0)

    # 4: Alpine Pine Forest Wall (dense evergreen canopy)
    c = Canvas(32, 32, rgba(22, 62, 30))
    # Bark trunk base
    c.rect(12, 23, 19, 31, rgba(84, 52, 30))
    c.rect(14, 23, 17, 31, rgba(108, 68, 40))
    # Layered pine boughs
    for row in range(0, 26):
        span = 4 + ((row % 8) * 2) + (row // 4)
        for x in range(32):
            dx = abs(x - 15.5)
            v = hhash(x, row, 5) % 10
            if dx <= span or row > 4:
                if (x + row) % 5 == 0:
                    c.set(x, row, rgba(52, 128, 56))
                elif v < 4:
                    c.set(x, row, rgba(34, 96, 42))
                elif v < 7:
                    c.set(x, row, rgba(22, 72, 32))
                else:
                    c.set(x, row, rgba(68, 152, 64))
    # Bright sunlight tips on top rows
    for x in range(32):
        if hhash(x, 1, 5) % 3 == 0:
            c.set(x, 1, rgba(92, 176, 78))
            c.set(x, 2, rgba(72, 154, 66))
    sheet.blit(c, 128, 0)

    # 5: Limestone & Alpine Mountain Cliff Wall (with snow-dusted crest)
    c = Canvas(32, 32, rgba(114, 118, 128))
    for y in range(32):
        for x in range(32):
            crest = 4 + ((x * 5 + 3) % 5) // 2
            if y <= crest:
                c.set(x, y, rgba(226, 236, 246) if (x + y) % 3 else rgba(196, 210, 226))
            else:
                v = hhash(x // 2, y // 2, 6) % 12
                if (x + y * 2) % 11 == 0:
                    c.set(x, y, rgba(72, 76, 86))
                elif v < 4:
                    c.set(x, y, rgba(138, 142, 152))
                elif v < 8:
                    c.set(x, y, rgba(104, 108, 118))
                else:
                    c.set(x, y, rgba(86, 90, 100))
    sheet.blit(c, 160, 0)

    # 6: Vertigo Town Flagstone Cobbles
    c = Canvas(32, 32, rgba(148, 144, 136))
    for y in range(32):
        for x in range(32):
            row_idx = y // 8
            sx = (x + (row_idx % 2) * 4) % 8
            sy = y % 8
            if sx == 0 or sy == 0:
                c.set(x, y, rgba(98, 94, 88))
            elif sx == 1 or sy == 1:
                c.set(x, y, rgba(182, 178, 168))
            else:
                v = hhash(x // 4, y // 4, 7) % 3
                c.set(x, y, [rgba(156, 150, 140), rgba(146, 142, 134), rgba(164, 158, 148)][v])
    sheet.blit(c, 192, 0)

    # 7: Vertigo Sandstone & Timber Rampart Wall
    c = Canvas(32, 32, rgba(208, 188, 146))
    # Battlement merlons along top
    c.rect(0, 0, 31, 4, rgba(154, 136, 106))
    for mx in range(0, 32, 8):
        c.rect(mx, 0, mx + 4, 5, rgba(214, 196, 158))
        c.hline(mx, mx + 4, 0, rgba(238, 224, 190))
    # Ashlar stonework courses
    for y in range(6, 32):
        course = (y - 6) // 6
        sy = (y - 6) % 6
        for x in range(32):
            sx = (x + (course % 2) * 5) % 10
            if sy == 0 or sx == 0:
                c.set(x, y, rgba(136, 118, 90))
            elif sy == 1:
                c.set(x, y, rgba(226, 208, 168))
            else:
                v = hhash(x // 3, y // 3, 8) % 3
                c.set(x, y, [rgba(202, 182, 140), rgba(192, 172, 132), rgba(212, 192, 150)][v])
    # Timber accent band + small arched town window
    c.rect(0, 11, 31, 13, rgba(110, 74, 42))
    c.rect(12, 15, 19, 23, rgba(64, 44, 28))
    c.rect(13, 16, 18, 22, rgba(114, 174, 212))
    c.vline(15, 16, 22, rgba(72, 48, 30))
    c.hline(13, 18, 19, rgba(72, 48, 30))
    sheet.blit(c, 224, 0)

    write_png(ART_ROOT / "tiles" / "xeen_outdoor.png", 256, 32, sheet.px)


def build_dwarven_mine_wallset() -> None:
    # 512x128: [0..128]=wall, [128..256]=door, [256..384]=floor, [384..512]=ceiling
    sheet = Canvas(512, 128, rgba(40, 38, 44))

    # 1. Wall: Hewn Dwarven Granite + Copper Ore Veins + Oak Timber Beams
    wall = Canvas(128, 128, rgba(84, 82, 88))
    for y in range(128):
        course = y // 16
        sy = y % 16
        for x in range(128):
            sx = (x + (course % 2) * 16) % 32
            if sy == 0 or sx == 0:
                wall.set(x, y, rgba(44, 42, 48))
            elif sy == 1 or sx == 1:
                wall.set(x, y, rgba(116, 114, 122))
            else:
                v = hhash(x // 2, y // 2, 20) % 9
                base = [rgba(86, 84, 92), rgba(78, 76, 84), rgba(96, 94, 102)][v % 3]
                wall.set(x, y, base)
    # Glittering copper/gold ore seams
    for ox, oy in [(38, 42), (40, 44), (42, 43), (84, 72), (86, 74), (82, 75), (54, 96), (56, 95)]:
        wall.rect(ox, oy, ox + 3, oy + 2, rgba(218, 164, 58))
        wall.set(ox + 1, oy + 1, rgba(252, 224, 118))
    # Heavy bolted oak support pillars on left, right, and top lintel
    for px0, px1 in [(0, 11), (116, 127)]:
        wall.rect(px0, 0, px1, 127, rgba(104, 68, 38))
        wall.vline(px0 + 2, 0, 127, rgba(132, 88, 50))
        wall.vline(px1 - 1, 0, 127, rgba(66, 42, 22))
    wall.rect(0, 0, 127, 11, rgba(96, 62, 34))
    wall.hline(0, 127, 11, rgba(52, 34, 18))
    # Iron corner bolts
    for bx in (4, 120):
        for by in (4, 38, 86, 118):
            wall.rect(bx, by, bx + 3, by + 3, rgba(164, 168, 178))
            wall.set(bx, by, rgba(214, 218, 228))
    sheet.blit(wall, 0, 0)

    # 2. Door: Iron-Banded Dwarven Ore Vault Door
    door = Canvas(128, 128, rgba(84, 82, 88))
    door.blit(wall, 0, 0)
    # Stone arch frame
    door.rect(20, 14, 107, 127, rgba(56, 54, 62))
    door.rect(24, 18, 103, 127, rgba(112, 74, 42))
    # Vertical oak planks
    for x in range(24, 104):
        if (x - 24) % 10 == 0:
            door.vline(x, 18, 127, rgba(62, 38, 20))
        elif (x - 24) % 10 == 1:
            door.vline(x, 18, 127, rgba(138, 92, 54))
    # Iron cross-bands & rivets
    for by in (34, 68, 104):
        door.rect(24, by, 103, by + 7, rgba(86, 92, 104))
        door.hline(24, 103, by, rgba(136, 144, 158))
        door.hline(24, 103, by + 7, rgba(44, 48, 56))
        for rx in range(29, 100, 12):
            door.rect(rx, by + 2, rx + 2, by + 4, rgba(188, 194, 206))
    # Brass dwarven ring handle
    door.circle(86, 72, 6, rgba(218, 174, 62))
    door.circle(86, 72, 3, rgba(112, 74, 42))
    sheet.blit(door, 128, 0)

    # 3. Floor: Hewn Slate Mine Floor + Ore Cart Tracks
    floor = Canvas(128, 128, rgba(68, 68, 74))
    for y in range(128):
        for x in range(128):
            v = hhash(x // 2, y // 2, 21) % 6
            if x % 32 == 0 or y % 32 == 0:
                floor.set(x, y, rgba(48, 48, 54))
            else:
                floor.set(x, y, [rgba(72, 72, 78), rgba(64, 64, 70), rgba(80, 78, 86)][v % 3])
    # Wooden sleepers + steel ore rails
    for sy in range(8, 128, 20):
        floor.rect(34, sy, 93, sy + 5, rgba(96, 66, 40))
    floor.rect(42, 0, 46, 127, rgba(154, 160, 172))
    floor.rect(81, 0, 85, 127, rgba(154, 160, 172))
    floor.vline(43, 0, 127, rgba(206, 212, 224))
    floor.vline(82, 0, 127, rgba(206, 212, 224))
    sheet.blit(floor, 256, 0)

    # 4. Ceiling: Dark Vaulted Granite + Timber Crossbeams
    ceil = Canvas(128, 128, rgba(46, 44, 52))
    for y in range(128):
        for x in range(128):
            v = hhash(x // 3, y // 3, 22) % 4
            ceil.set(x, y, [rgba(48, 46, 54), rgba(42, 40, 48), rgba(54, 52, 60), rgba(38, 36, 44)][v])
    for by in (16, 60, 104):
        ceil.rect(0, by, 127, by + 10, rgba(78, 50, 28))
        ceil.hline(0, 127, by, rgba(102, 66, 38))
        ceil.hline(0, 127, by + 10, rgba(44, 28, 16))
    sheet.blit(ceil, 384, 0)

    write_png(ART_ROOT / "walls" / "dwarven_mine.png", 512, 128, sheet.px)


def build_sprites() -> None:
    # 1. Marble Stat Fountain
    c = Canvas(32, 32)
    # Stone basin
    c.ellipse(15.5, 25, 12, 4.5, rgba(176, 180, 190))
    c.ellipse(15.5, 23, 11, 3.5, rgba(214, 218, 228))
    c.ellipse(15.5, 22.5, 9, 2.5, rgba(58, 168, 238))
    c.ellipse(15.5, 22, 6, 1.5, rgba(146, 224, 255))
    # Pedestal & upper bowl
    c.rect(13, 12, 18, 22, rgba(196, 200, 210))
    c.vline(14, 12, 22, rgba(232, 236, 246))
    c.ellipse(15.5, 13, 7, 2.5, rgba(206, 210, 220))
    c.ellipse(15.5, 12, 5.5, 1.5, rgba(96, 196, 250))
    # Water jets arching out
    for dx, dy in [(-4, -3), (-5, -1), (-6, 2), (-7, 6), (4, -3), (5, -1), (6, 2), (7, 6), (0, -5), (-1, -6), (1, -6), (0, -7)]:
        c.set(16 + dx, 12 + dy, rgba(164, 234, 255))
        c.set(16 + dx, 13 + dy, rgba(78, 182, 246))
    c.outline()
    write_png(ART_ROOT / "sprites" / "fountain.png", 32, 32, c.px)

    # 2. Village Well
    c = Canvas(32, 32)
    # Stone well wall
    c.rect(7, 18, 24, 29, rgba(148, 146, 142))
    for wy in (21, 25):
        c.hline(7, 24, wy, rgba(98, 96, 94))
    for wx in (11, 16, 21):
        c.vline(wx, 18, 29, rgba(98, 96, 94))
    c.rect(8, 17, 23, 18, rgba(192, 188, 182))
    # Timber posts & gable roof
    c.rect(8, 8, 10, 17, rgba(126, 82, 44))
    c.rect(21, 8, 23, 17, rgba(126, 82, 44))
    for ry in range(0, 9):
        c.hline(15 - ry - 3, 16 + ry + 3, 2 + ry, rgba(166, 68, 44) if ry % 2 else rgba(192, 86, 56))
    # Rope & bucket
    c.vline(15, 10, 15, rgba(206, 182, 128))
    c.rect(13, 14, 18, 17, rgba(114, 76, 42))
    c.outline()
    write_png(ART_ROOT / "sprites" / "well.png", 32, 32, c.px)

    # 3. Alpine Pine Tree
    c = Canvas(32, 32)
    c.rect(13, 23, 18, 30, rgba(102, 62, 34))
    c.vline(14, 23, 30, rgba(128, 82, 48))
    tiers = [(2, 10, 1.0), (8, 17, 1.15), (14, 24, 1.25)]
    for y0, y1, slope in tiers:
        for y in range(y0, y1 + 1):
            half = int((y - y0) * slope) + 1
            for x in range(16 - half, 16 + half + 1):
                col = rgba(36, 114, 48)
                if x < 15:
                    col = rgba(58, 148, 66)
                elif x > 18:
                    col = rgba(22, 80, 34)
                c.set(x, y, col)
    c.outline()
    write_png(ART_ROOT / "sprites" / "pine.png", 32, 32, c.px)

    # 4. Directional Trail Signpost
    c = Canvas(32, 32)
    c.rect(14, 6, 17, 30, rgba(126, 84, 46))
    c.vline(15, 6, 30, rgba(154, 106, 62))
    # Upper board pointing right
    c.rect(7, 8, 24, 13, rgba(186, 144, 88))
    c.set(25, 9, rgba(186, 144, 88)); c.set(25, 10, rgba(186, 144, 88)); c.set(26, 10, rgba(186, 144, 88)); c.set(25, 11, rgba(186, 144, 88)); c.set(25, 12, rgba(186, 144, 88))
    c.hline(9, 22, 10, rgba(72, 46, 26))
    c.hline(9, 19, 12, rgba(72, 46, 26))
    # Lower board pointing left
    c.rect(8, 16, 23, 20, rgba(168, 126, 74))
    c.set(7, 17, rgba(168, 126, 74)); c.set(6, 18, rgba(168, 126, 74)); c.set(7, 18, rgba(168, 126, 74)); c.set(7, 19, rgba(168, 126, 74))
    c.hline(10, 21, 18, rgba(72, 46, 26))
    c.outline()
    write_png(ART_ROOT / "sprites" / "signpost.png", 32, 32, c.px)

    # 5. Castle / Mine Gatehouse Arch
    c = Canvas(32, 32)
    c.rect(3, 5, 28, 30, rgba(164, 160, 154))
    # Battlements
    for mx in (3, 10, 17, 24):
        c.rect(mx, 2, mx + 4, 5, rgba(188, 184, 176))
    # Dark cave/arch opening
    c.rect(9, 12, 22, 30, rgba(24, 20, 28))
    c.ellipse(15.5, 13, 6.5, 4.5, rgba(24, 20, 28))
    # Iron portcullis bars
    for bx in (11, 14, 17, 20):
        c.vline(bx, 10, 20, rgba(118, 124, 138))
    c.hline(9, 22, 14, rgba(118, 124, 138))
    c.hline(9, 22, 19, rgba(118, 124, 138))
    # Torch sconces flanking entrance
    for tx in (6, 25):
        c.rect(tx, 16, tx + 1, 20, rgba(110, 74, 40))
        c.rect(tx, 13, tx + 1, 15, rgba(252, 176, 48))
        c.set(tx, 12, rgba(255, 242, 148))
    c.outline()
    write_png(ART_ROOT / "sprites" / "castle_gate.png", 32, 32, c.px)

    # 6. Dwarven Ore Gate Lever
    c = Canvas(32, 32)
    c.rect(9, 20, 22, 30, rgba(132, 136, 146))
    c.rect(10, 19, 21, 21, rgba(182, 186, 198))
    c.line(16, 20, 23, 8, rgba(168, 174, 186))
    c.line(15, 20, 22, 8, rgba(112, 118, 130))
    c.circle(23, 7, 3, rgba(232, 68, 56))
    c.set(22, 6, rgba(255, 172, 148))
    c.outline()
    write_png(ART_ROOT / "sprites" / "lever.png", 32, 32, c.px)

    # 7. Golden Dwarven Sun-Gear Relic Pedestal
    c = Canvas(32, 32)
    c.rect(10, 20, 21, 30, rgba(144, 140, 152))
    c.rect(8, 18, 23, 20, rgba(186, 182, 196))
    # Glowing golden Sun-Gear hovering above plinth
    c.circle(15.5, 10.5, 6, rgba(236, 184, 42))
    c.circle(15.5, 10.5, 4, rgba(255, 226, 98))
    c.circle(15.5, 10.5, 2, rgba(64, 174, 244))
    for tx, ty in [(15, 3), (16, 3), (15, 17), (16, 17), (8, 10), (8, 11), (23, 10), (23, 11), (10, 5), (21, 5), (10, 15), (21, 15)]:
        c.set(tx, ty, rgba(255, 214, 72))
    c.outline()
    write_png(ART_ROOT / "sprites" / "sun_gear.png", 32, 32, c.px)

    # 8. Vertigo Townsfolk / Guildmaster
    c = Canvas(32, 32)
    # Sapphire cloak
    c.rect(10, 12, 21, 27, rgba(46, 86, 176))
    c.rect(13, 12, 18, 27, rgba(66, 116, 212))
    c.hline(10, 21, 26, rgba(234, 190, 62))
    c.rect(11, 28, 14, 30, rgba(84, 52, 34))
    c.rect(17, 28, 20, 30, rgba(84, 52, 34))
    # Head & pointed guild hat
    c.circle(15.5, 9.5, 3.5, rgba(238, 198, 158))
    c.set(14, 9, rgba(32, 28, 36)); c.set(17, 9, rgba(32, 28, 36))
    c.rect(11, 5, 20, 6, rgba(38, 72, 152))
    c.rect(13, 3, 18, 5, rgba(46, 86, 176))
    # Staff
    c.vline(23, 8, 30, rgba(142, 94, 48))
    c.circle(23, 7, 2, rgba(102, 224, 255))
    c.outline()
    write_png(ART_ROOT / "sprites" / "townsfolk.png", 32, 32, c.px)

    # 9. Xeen Goblin (emerald green, pointy ears, leather vest, curved scimitar)
    c = Canvas(32, 32)
    # Legs & boots
    c.rect(11, 22, 14, 29, rgba(86, 156, 62))
    c.rect(17, 22, 20, 29, rgba(86, 156, 62))
    c.rect(10, 28, 14, 30, rgba(96, 60, 34))
    c.rect(17, 28, 21, 30, rgba(96, 60, 34))
    # Tunic torso
    c.rect(10, 14, 21, 23, rgba(132, 82, 42))
    c.rect(12, 15, 19, 21, rgba(158, 102, 54))
    c.hline(10, 21, 20, rgba(66, 40, 22))
    # Head & pointy ears
    c.circle(15.5, 10, 4.2, rgba(92, 172, 66))
    c.rect(7, 9, 11, 11, rgba(92, 172, 66))
    c.rect(20, 9, 24, 11, rgba(92, 172, 66))
    c.set(13, 9, rgba(248, 224, 52)); c.set(18, 9, rgba(248, 224, 52))
    c.hline(13, 18, 12, rgba(42, 28, 24))
    # Arms + jagged scimitar raised left
    c.rect(6, 15, 10, 19, rgba(92, 172, 66))
    c.rect(21, 15, 24, 20, rgba(92, 172, 66))
    c.line(7, 15, 3, 6, rgba(212, 218, 228))
    c.line(8, 15, 4, 7, rgba(154, 162, 176))
    c.outline()
    write_png(ART_ROOT / "sprites" / "goblin.png", 32, 32, c.px)

    # 10. Orc Archer (olive-bronze, tusks, recurve warbow + arrow)
    c = Canvas(32, 32)
    # Boots & greaves
    c.rect(11, 21, 15, 30, rgba(92, 64, 42))
    c.rect(17, 21, 21, 30, rgba(92, 64, 42))
    # Bronze breastplate
    c.rect(9, 12, 22, 22, rgba(156, 104, 54))
    c.rect(11, 13, 20, 20, rgba(188, 132, 68))
    c.hline(9, 22, 19, rgba(78, 48, 26))
    # Head, iron helm, tusks
    c.circle(16, 8.5, 4.2, rgba(96, 138, 64))
    c.rect(11, 4, 21, 7, rgba(114, 120, 132))
    c.set(14, 8, rgba(246, 72, 54)); c.set(18, 8, rgba(246, 72, 54))
    c.set(13, 11, rgba(248, 244, 224)); c.set(19, 11, rgba(248, 244, 224))
    # Drawn recurve warbow on left
    c.line(7, 7, 4, 15, rgba(146, 94, 46))
    c.line(4, 15, 7, 23, rgba(146, 94, 46))
    c.vline(8, 7, 23, rgba(218, 214, 198))
    # Red-fletched arrow notched
    c.hline(3, 14, 15, rgba(212, 178, 118))
    c.set(2, 15, rgba(226, 232, 242))
    c.set(14, 14, rgba(224, 58, 48)); c.set(14, 16, rgba(224, 58, 48))
    c.outline()
    write_png(ART_ROOT / "sprites" / "orc_archer.png", 32, 32, c.px)

    # 11. Dwarven Mine Skeleton (ivory bones, rusted miner helm, iron pickaxe)
    c = Canvas(32, 32)
    # Leg bones
    c.rect(12, 21, 14, 29, rgba(226, 220, 202))
    c.rect(18, 21, 20, 29, rgba(226, 220, 202))
    c.rect(11, 29, 15, 30, rgba(196, 188, 168))
    c.rect(17, 29, 21, 30, rgba(196, 188, 168))
    # Ribcage & spine
    c.rect(14, 12, 18, 21, rgba(206, 198, 180))
    for ry in (13, 15, 17, 19):
        c.hline(11, 21, ry, rgba(236, 230, 212))
    # Skull & rusted iron miner cap
    c.circle(16, 8.5, 4, rgba(238, 232, 214))
    c.rect(11, 4, 21, 6, rgba(126, 86, 62))
    c.set(14, 8, rgba(28, 22, 32)); c.set(18, 8, rgba(28, 22, 32))
    c.set(16, 10, rgba(28, 22, 32))
    # Mining pickaxe
    c.line(10, 16, 5, 8, rgba(136, 88, 48))
    c.line(2, 10, 9, 5, rgba(168, 176, 190))
    c.line(2, 11, 8, 6, rgba(114, 120, 134))
    c.outline()
    write_png(ART_ROOT / "sprites" / "skeleton.png", 32, 32, c.px)

    # 12. Mine Minotaur Boss (towering horned bull-warrior with double greataxe)
    c = Canvas(32, 32)
    # Massive muscular legs & hooves
    c.rect(9, 20, 14, 28, rgba(128, 76, 46))
    c.rect(18, 20, 23, 28, rgba(128, 76, 46))
    c.rect(9, 28, 14, 30, rgba(48, 36, 32))
    c.rect(18, 28, 23, 30, rgba(48, 36, 32))
    # Broad chest & crimson war-belt
    c.rect(7, 10, 24, 21, rgba(146, 88, 54))
    c.rect(9, 11, 22, 18, rgba(168, 104, 66))
    c.rect(8, 18, 23, 21, rgba(182, 42, 38))
    c.rect(14, 18, 17, 21, rgba(234, 190, 58))
    # Bull head, blazing eyes, nose ring, curved ivory horns
    c.ellipse(15.5, 7.5, 5, 4, rgba(118, 68, 40))
    c.set(13, 7, rgba(255, 84, 48)); c.set(18, 7, rgba(255, 84, 48))
    c.circle(15.5, 10, 1.3, rgba(242, 202, 64))
    # Horns curving outward & up
    c.line(10, 6, 5, 3, rgba(242, 234, 206)); c.line(5, 3, 6, 1, rgba(242, 234, 206))
    c.line(21, 6, 26, 3, rgba(242, 234, 206)); c.line(26, 3, 25, 1, rgba(242, 234, 206))
    # Double-bladed steel greataxe held on left
    c.vline(5, 5, 29, rgba(124, 80, 42))
    c.rect(1, 7, 4, 14, rgba(196, 204, 218))
    c.rect(6, 7, 9, 14, rgba(196, 204, 218))
    c.vline(1, 8, 13, rgba(242, 246, 255))
    c.vline(9, 8, 13, rgba(242, 246, 255))
    c.outline()
    write_png(ART_ROOT / "sprites" / "minotaur.png", 32, 32, c.px)


def main() -> None:
    build_outdoor_tileset()
    build_dwarven_mine_wallset()
    build_sprites()
    print(f"Generated xeen-art assets in {ART_ROOT}")


if __name__ == "__main__":
    main()
