#!/usr/bin/env python3
"""Generate clean-room 16-bit industrial CRT art for Signal Zero (captive-art)."""
from pathlib import Path
from PIL import Image, ImageDraw
import random

ROOT = Path(__file__).resolve().parent.parent


def ensure_dirs():
    for d in ("surfaces", "portraits", "sprites", "pictures", "skins"):
        (ROOT / d).mkdir(parents=True, exist_ok=True)


def add_noise(img, seed, strength=6):
    rng = random.Random(seed)
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            d = rng.randint(-strength, strength)
            px[x, y] = (
                max(0, min(255, r + d)),
                max(0, min(255, g + d)),
                max(0, min(255, b + d)),
                a,
            )


def make_bulkhead_wall():
    img = Image.new("RGBA", (128, 128), (52, 62, 68, 255))
    d = ImageDraw.Draw(img)
    # Recessed horizontal steel plates
    for y0, y1, col in [(0, 26, (42, 50, 56)), (28, 98, (60, 72, 78)), (100, 127, (38, 46, 52))]:
        d.rectangle([0, y0, 127, y1], fill=col + (255,))
        d.line([0, y0, 127, y0], fill=(86, 102, 110, 255))
        d.line([0, y1, 127, y1], fill=(22, 28, 32, 255))
    # Vertical seam & ribs
    for x in (0, 64, 127):
        d.line([x, 0, x, 127], fill=(26, 32, 36, 255))
    for x in (1, 65):
        d.line([x, 0, x, 127], fill=(88, 104, 112, 255))
    # Recessed inspection hatch + cyan telemetry slit
    d.rectangle([14, 38, 52, 88], fill=(44, 54, 60, 255), outline=(24, 30, 34, 255))
    d.rectangle([18, 42, 48, 50], fill=(16, 26, 26, 255))
    d.rectangle([20, 44, 38, 48], fill=(44, 215, 165, 255))
    d.rectangle([42, 44, 46, 48], fill=(235, 165, 48, 255))
    # Louvers on right panel
    d.rectangle([76, 40, 114, 86], fill=(46, 56, 62, 255), outline=(24, 30, 34, 255))
    for ly in range(46, 82, 6):
        d.line([80, ly, 110, ly], fill=(22, 28, 32, 255), width=2)
        d.line([80, ly + 2, 110, ly + 2], fill=(78, 92, 98, 255))
    # Subtle hazard band along base
    for x in range(-16, 144, 16):
        d.polygon([(x, 106), (x + 8, 106), (x + 2, 118), (x - 6, 118)], fill=(182, 140, 38, 255))
    # Rivets
    for rx in (8, 56, 72, 120):
        for ry in (10, 34, 92, 122):
            d.ellipse([rx - 2, ry - 2, rx + 2, ry + 2], fill=(92, 108, 116, 255), outline=(26, 32, 36, 255))
    add_noise(img, 101, 5)
    img.save(ROOT / "surfaces/bulkhead_wall.png")


def make_grating_floor():
    img = Image.new("RGBA", (128, 128), (30, 36, 40, 255))
    d = ImageDraw.Draw(img)
    # Subfloor pipes visible faintly beneath grating
    d.rectangle([22, 0, 34, 127], fill=(22, 44, 42, 255))
    d.rectangle([90, 0, 104, 127], fill=(44, 34, 24, 255))
    # Steel cross-grating grid
    for x in range(0, 128, 16):
        d.rectangle([x, 0, x + 3, 127], fill=(56, 66, 72, 255))
        d.line([x, 0, x, 127], fill=(78, 92, 98, 255))
    for y in range(0, 128, 16):
        d.rectangle([0, y, 127, y + 3], fill=(52, 62, 68, 255))
        d.line([0, y, 127, y], fill=(74, 88, 94, 255))
    # Center plate border
    d.rectangle([0, 0, 127, 127], outline=(84, 98, 106, 255), width=2)
    add_noise(img, 102, 5)
    img.save(ROOT / "surfaces/grating_floor.png")


def make_catwalk_floor():
    img = Image.new("RGBA", (128, 128), (44, 52, 56, 255))
    d = ImageDraw.Draw(img)
    # Diamond plate deck with amber safety trim
    for y in range(8, 120, 16):
        for x in range(8, 120, 16):
            d.line([x - 3, y, x + 3, y], fill=(76, 88, 94, 255), width=2)
            d.line([x, y - 3, x, y + 3], fill=(64, 76, 82, 255), width=2)
    d.rectangle([0, 0, 127, 10], fill=(186, 138, 34, 255))
    d.rectangle([0, 117, 127, 127], fill=(186, 138, 34, 255))
    for x in range(-8, 136, 16):
        d.polygon([(x, 0), (x + 7, 0), (x + 2, 10), (x - 5, 10)], fill=(28, 30, 32, 255))
        d.polygon([(x, 117), (x + 7, 117), (x + 2, 127), (x - 5, 127)], fill=(28, 30, 32, 255))
    add_noise(img, 103, 5)
    img.save(ROOT / "surfaces/catwalk_floor.png")


def make_conduit_ceiling():
    img = Image.new("RGBA", (128, 128), (26, 32, 36, 255))
    d = ImageDraw.Draw(img)
    # Heavy ceiling ribs
    for y in range(0, 128, 32):
        d.rectangle([0, y, 127, y + 7], fill=(46, 54, 60, 255))
        d.line([0, y + 7, 127, y + 7], fill=(16, 20, 24, 255))
    # Glowing phosphor-cyan overhead strip light
    d.rectangle([20, 52, 108, 74], fill=(18, 34, 34, 255), outline=(66, 82, 86, 255))
    d.rectangle([26, 58, 102, 68], fill=(120, 240, 206, 255))
    d.rectangle([30, 61, 98, 65], fill=(215, 255, 242, 255))
    add_noise(img, 104, 4)
    img.save(ROOT / "surfaces/conduit_ceiling.png")


def make_airlock_door():
    img = Image.new("RGBA", (128, 128), (50, 56, 60, 255))
    d = ImageDraw.Draw(img)
    # Heavy outer door frame
    d.rectangle([0, 0, 127, 127], outline=(24, 28, 32, 255), width=6)
    d.rectangle([8, 8, 119, 119], fill=(64, 74, 80, 255), outline=(92, 106, 114, 255), width=2)
    # Center split seam
    d.rectangle([61, 8, 66, 119], fill=(24, 28, 32, 255))
    # Yellow/black hazard chevrons across middle
    d.rectangle([10, 48, 117, 78], fill=(204, 152, 32, 255))
    for x in range(-16, 136, 18):
        d.polygon([(x, 48), (x + 9, 48), (x - 3, 78), (x - 12, 78)], fill=(26, 28, 30, 255))
    # Center lock wheel + glowing amber/red security indicator
    d.ellipse([48, 48, 79, 79], fill=(38, 44, 48, 255), outline=(104, 118, 126, 255), width=2)
    d.ellipse([56, 56, 71, 71], fill=(235, 86, 52, 255))
    d.ellipse([60, 60, 67, 67], fill=(255, 198, 120, 255))
    add_noise(img, 105, 5)
    img.save(ROOT / "surfaces/airlock_door.png")


def make_core_wall():
    img = Image.new("RGBA", (128, 128), (22, 38, 34, 255))
    d = ImageDraw.Draw(img)
    # Vertical plasma containment ribs
    for x in range(8, 124, 24):
        d.rectangle([x, 6, x + 14, 121], fill=(34, 138, 98, 255), outline=(16, 24, 22, 255))
        d.rectangle([x + 3, 12, x + 11, 115], fill=(82, 244, 178, 255))
        d.rectangle([x + 6, 16, x + 8, 111], fill=(208, 255, 232, 255))
    # Horizontal armor braces
    for y in (0, 56, 116):
        d.rectangle([0, y, 127, y + 12], fill=(46, 56, 60, 255), outline=(22, 28, 30, 255))
    add_noise(img, 106, 4)
    img.save(ROOT / "surfaces/core_wall.png")


def draw_droid_portrait(filename, chassis_col, visor_col, trim_col, style):
    img = Image.new("RGBA", (64, 64), (10, 20, 18, 255))
    d = ImageDraw.Draw(img)
    # Subtle CRT scanline background
    for y in range(0, 64, 2):
        d.line([0, y, 63, y], fill=(14, 28, 24, 255))
    # Shoulders
    d.rounded_rectangle([8, 44, 56, 63], radius=6, fill=chassis_col, outline=(24, 30, 32, 255), width=2)
    d.rectangle([22, 48, 42, 60], fill=trim_col, outline=(20, 26, 28, 255))
    # Neck
    d.rectangle([25, 36, 39, 46], fill=(36, 44, 48, 255))
    if style == "vanguard":
        # Wide heavy riot helmet
        d.rounded_rectangle([14, 10, 50, 40], radius=5, fill=chassis_col, outline=(24, 30, 34, 255), width=2)
        d.rectangle([18, 20, 46, 28], fill=(16, 20, 22, 255))
        d.rectangle([20, 22, 44, 26], fill=visor_col)
        d.line([32, 10, 32, 18], fill=trim_col, width=3)
    elif style == "lancer":
        # Angular pointed visor head
        d.polygon([(32, 8), (50, 18), (46, 38), (18, 38), (14, 18)], fill=chassis_col, outline=(22, 28, 32, 255))
        d.polygon([(19, 22), (45, 22), (41, 29), (23, 29)], fill=visor_col)
        d.line([32, 8, 32, 20], fill=trim_col, width=2)
    elif style == "volt":
        # Twin optical lenses + antenna
        d.line([46, 4, 46, 16], fill=trim_col, width=2)
        d.ellipse([44, 2, 48, 6], fill=visor_col)
        d.rounded_rectangle([16, 12, 48, 38], radius=6, fill=chassis_col, outline=(22, 28, 32, 255), width=2)
        d.ellipse([20, 18, 31, 29], fill=(14, 20, 22, 255), outline=trim_col, width=2)
        d.ellipse([33, 18, 44, 29], fill=(14, 20, 22, 255), outline=trim_col, width=2)
        d.ellipse([23, 21, 28, 26], fill=visor_col)
        d.ellipse([36, 21, 41, 26], fill=visor_col)
    elif style == "mend":
        # Rounded medic/tech dome with emerald cross & welding visor
        d.ellipse([15, 10, 49, 40], fill=chassis_col, outline=(22, 28, 32, 255), width=2)
        d.rectangle([20, 21, 44, 29], fill=visor_col, outline=(16, 28, 24, 255))
        d.rectangle([30, 12, 34, 19], fill=trim_col)
        d.rectangle([27, 14, 37, 17], fill=trim_col)
    else:
        # Floating central ABCC Uplink Relay Drone
        d.rectangle([0, 44, 63, 63], fill=(10, 20, 18, 255))
        d.line([32, 6, 32, 20], fill=trim_col, width=2)
        d.ellipse([28, 3, 36, 11], fill=visor_col)
        d.ellipse([16, 18, 48, 50], fill=chassis_col, outline=trim_col, width=2)
        d.ellipse([23, 25, 41, 43], fill=(12, 26, 22, 255), outline=visor_col, width=2)
        d.ellipse([28, 30, 36, 38], fill=visor_col)
        d.arc([8, 24, 56, 44], 0, 180, fill=trim_col, width=2)
    # CRT border
    d.rectangle([0, 0, 63, 63], outline=(42, 138, 102, 255), width=2)
    img.save(ROOT / "portraits" / filename)


def draw_enemy_sprite(filename, style):
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if style == "sentry":
        # Hovering spherical security drone
        d.ellipse([18, 54, 46, 61], fill=(10, 14, 16, 120))
        d.ellipse([16, 14, 48, 46], fill=(82, 92, 100, 255), outline=(22, 26, 30, 255), width=2)
        d.rectangle([16, 26, 48, 34], fill=(46, 54, 60, 255))
        # Red scanner eye
        d.ellipse([24, 22, 40, 38], fill=(28, 18, 20, 255), outline=(140, 152, 160, 255), width=2)
        d.ellipse([28, 26, 36, 34], fill=(255, 58, 46, 255))
        d.ellipse([30, 28, 34, 32], fill=(255, 204, 160, 255))
        # Side blasters
        d.rectangle([8, 26, 16, 34], fill=(56, 64, 70, 255), outline=(20, 24, 28, 255))
        d.rectangle([48, 26, 56, 34], fill=(56, 64, 70, 255), outline=(20, 24, 28, 255))
        # Hover thruster glow
        d.polygon([(25, 46), (39, 46), (32, 56)], fill=(64, 220, 255, 220))
    elif style == "turret":
        # Tripod laser rail turret
        d.line([32, 36, 12, 60], fill=(64, 72, 78, 255), width=4)
        d.line([32, 36, 52, 60], fill=(64, 72, 78, 255), width=4)
        d.line([32, 36, 32, 61], fill=(48, 54, 60, 255), width=4)
        d.rounded_rectangle([14, 14, 50, 38], radius=4, fill=(96, 84, 68, 255), outline=(24, 24, 26, 255), width=2)
        d.rectangle([20, 20, 44, 32], fill=(32, 36, 40, 255))
        d.ellipse([26, 21, 38, 31], fill=(255, 52, 52, 255))
        d.rectangle([29, 24, 35, 28], fill=(255, 232, 180, 255))
        d.rectangle([22, 8, 42, 15], fill=(184, 142, 42, 255), outline=(24, 24, 26, 255))
    elif style == "flamer":
        # Bulky tracked thermal incinerator bot
        d.rounded_rectangle([10, 48, 54, 61], radius=5, fill=(40, 44, 48, 255), outline=(18, 20, 22, 255), width=2)
        for wx in (16, 26, 36, 46):
            d.ellipse([wx - 3, 51, wx + 3, 58], fill=(90, 98, 104, 255))
        # Armored furnace torso
        d.rounded_rectangle([14, 14, 50, 49], radius=6, fill=(142, 64, 38, 255), outline=(26, 18, 16, 255), width=2)
        # Dual fuel canisters
        d.rounded_rectangle([6, 18, 15, 44], radius=3, fill=(208, 146, 36, 255), outline=(26, 20, 16, 255))
        d.rounded_rectangle([49, 18, 58, 44], radius=3, fill=(208, 146, 36, 255), outline=(26, 20, 16, 255))
        # Glowing plasma grille + eye
        d.rectangle([20, 20, 44, 28], fill=(24, 18, 16, 255))
        d.rectangle([23, 22, 41, 26], fill=(255, 168, 42, 255))
        d.ellipse([25, 32, 39, 44], fill=(255, 92, 28, 255), outline=(30, 18, 14, 255), width=2)
        d.ellipse([29, 36, 35, 40], fill=(255, 240, 150, 255))
    elif style == "enforcer":
        # Bipedal corporate riot-enforcer mech
        d.rectangle([20, 44, 28, 61], fill=(58, 68, 78, 255), outline=(20, 24, 28, 255))
        d.rectangle([36, 44, 44, 61], fill=(58, 68, 78, 255), outline=(20, 24, 28, 255))
        d.rounded_rectangle([16, 18, 48, 45], radius=4, fill=(72, 86, 102, 255), outline=(20, 24, 28, 255), width=2)
        d.rounded_rectangle([22, 6, 42, 20], radius=3, fill=(88, 102, 118, 255), outline=(20, 24, 28, 255), width=2)
        d.rectangle([25, 11, 39, 15], fill=(255, 68, 68, 255))
        # Riot shield left & arc baton right
        d.rounded_rectangle([6, 18, 18, 46], radius=2, fill=(44, 54, 64, 255), outline=(188, 148, 44, 255), width=2)
        d.line([52, 14, 52, 44], fill=(120, 140, 156, 255), width=4)
        d.ellipse([48, 10, 56, 22], fill=(78, 232, 255, 230))
    else:
        # Fusion Power Generator Core
        d.rectangle([12, 52, 52, 62], fill=(52, 60, 66, 255), outline=(20, 24, 28, 255), width=2)
        d.rectangle([12, 4, 52, 14], fill=(52, 60, 66, 255), outline=(20, 24, 28, 255), width=2)
        d.rectangle([18, 14, 46, 52], fill=(20, 74, 58, 255), outline=(92, 110, 116, 255), width=2)
        d.rectangle([23, 16, 41, 50], fill=(52, 236, 164, 255))
        d.rectangle([28, 18, 36, 48], fill=(214, 255, 236, 255))
        for ry in (22, 32, 42):
            d.rectangle([16, ry, 48, ry + 3], fill=(42, 50, 56, 255))
    img.save(ROOT / "sprites" / filename)


def make_vignettes():
    # Intro: Orbital Brig & ABCC Briefcase
    img = Image.new("RGBA", (256, 160), (10, 16, 18, 255))
    d = ImageDraw.Draw(img)
    # Starfield porthole
    d.rectangle([14, 14, 110, 74], fill=(6, 10, 18, 255), outline=(66, 82, 88, 255), width=3)
    rng = random.Random(77)
    for _ in range(36):
        sx, sy = rng.randint(18, 106), rng.randint(18, 70)
        d.point((sx, sy), fill=(190, 220, 240, 255))
    # Detention planet in porthole
    d.ellipse([48, 28, 86, 66], fill=(54, 104, 88, 255), outline=(92, 176, 142, 255))
    # ABCC Briefcase CRT console on foreground desk
    d.rounded_rectangle([90, 44, 244, 148], radius=6, fill=(46, 56, 62, 255), outline=(96, 112, 120, 255), width=2)
    d.rectangle([100, 54, 234, 122], fill=(8, 24, 20, 255), outline=(42, 148, 108, 255), width=2)
    # 4 droid feed boxes on CRT
    for i, col in enumerate([(235, 170, 56), (72, 228, 240), (88, 240, 152), (242, 242, 242)]):
        bx = 108 + (i % 2) * 60
        by = 62 + (i // 2) * 28
        d.rectangle([bx, by, bx + 52, by + 22], fill=(14, 42, 34, 255), outline=col + (255,))
        d.rectangle([bx + 6, by + 6, bx + 20, by + 16], fill=col + (255,))
        d.line([bx + 25, by + 9, bx + 46, by + 9], fill=(92, 240, 178, 255))
        d.line([bx + 25, by + 14, bx + 42, by + 14], fill=(62, 168, 128, 255))
    # Keyboard keys
    for kx in range(104, 228, 12):
        d.rectangle([kx, 128, kx + 8, 138], fill=(28, 36, 40, 255), outline=(74, 92, 98, 255))
    img.save(ROOT / "pictures/intro_brig.png")

    # Victory: Shuttle Escape from Sabotaged Base
    img2 = Image.new("RGBA", (256, 160), (6, 10, 16, 255))
    d2 = ImageDraw.Draw(img2)
    for _ in range(70):
        sx, sy = rng.randint(4, 252), rng.randint(4, 156)
        d2.point((sx, sy), fill=(195, 220, 238, 255))
    # Exploding base below-left
    d2.ellipse([26, 74, 118, 154], fill=(42, 54, 62, 255), outline=(88, 104, 112, 255), width=2)
    d2.ellipse([48, 86, 106, 136], fill=(242, 116, 36, 255))
    d2.ellipse([60, 96, 94, 124], fill=(255, 224, 112, 255))
    # Escaping shuttle upper-right
    d2.polygon([(146, 62), (218, 36), (206, 64), (154, 76)], fill=(176, 194, 206, 255), outline=(42, 52, 60, 255))
    d2.polygon([(130, 74), (152, 64), (154, 74)], fill=(64, 242, 192, 255))
    d2.rectangle([178, 46, 198, 54], fill=(64, 242, 186, 255))
    img2.save(ROOT / "pictures/victory_extract.png")


def make_skin_slices():
    # Dark gunmetal CRT panel
    panel = Image.new("RGBA", (32, 32), (10, 22, 19, 242))
    dp = ImageDraw.Draw(panel)
    for y in range(0, 32, 2):
        dp.line([0, y, 31, y], fill=(13, 28, 24, 242))
    panel.save(ROOT / "skins/abcc_panel.png")

    # 9-slice metallic phosphor frame
    frame = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    df = ImageDraw.Draw(frame)
    df.rectangle([0, 0, 23, 23], outline=(42, 148, 108, 255), width=2)
    df.rectangle([2, 2, 21, 21], outline=(16, 48, 38, 255), width=2)
    for cx, cy in [(0, 0), (20, 0), (0, 20), (20, 20)]:
        df.rectangle([cx, cy, cx + 3, cy + 3], fill=(92, 242, 182, 255))
    frame.save(ROOT / "skins/abcc_frame.png")

    # 9-slice tactile CRT button
    btn = Image.new("RGBA", (16, 16), (18, 44, 36, 255))
    db = ImageDraw.Draw(btn)
    db.rectangle([0, 0, 15, 15], outline=(56, 178, 132, 255), width=1)
    db.line([1, 1, 14, 1], fill=(88, 218, 168, 255))
    db.line([1, 14, 14, 14], fill=(10, 26, 22, 255))
    btn.save(ROOT / "skins/abcc_button.png")


def main():
    ensure_dirs()
    make_bulkhead_wall()
    make_grating_floor()
    make_catwalk_floor()
    make_conduit_ceiling()
    make_airlock_door()
    make_core_wall()
    draw_droid_portrait("portrait_vanguard.png", (98, 110, 120), (245, 182, 52), (168, 128, 48), "vanguard")
    draw_droid_portrait("portrait_lancer.png", (76, 98, 118), (68, 236, 255), (120, 176, 204), "lancer")
    draw_droid_portrait("portrait_volt.png", (74, 84, 90), (74, 245, 162), (124, 144, 152), "volt")
    draw_droid_portrait("portrait_mend.png", (196, 212, 208), (58, 232, 152), (48, 184, 124), "mend")
    draw_droid_portrait("portrait_uplink.png", (142, 126, 86), (72, 255, 184), (208, 182, 108), "uplink")
    draw_enemy_sprite("drone_sentry.png", "sentry")
    draw_enemy_sprite("drone_turret.png", "turret")
    draw_enemy_sprite("drone_flamer.png", "flamer")
    draw_enemy_sprite("drone_enforcer.png", "enforcer")
    draw_enemy_sprite("obj_generator.png", "generator")
    make_vignettes()
    make_skin_slices()
    print("Generated captive-art assets successfully.")


if __name__ == "__main__":
    main()
