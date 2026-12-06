# Regenerating `xeen-art` Runtime Assets

All runtime PNG files under `tiles/`, `walls/`, and `sprites/` are deterministically generated from `generate_xeen_art.py`:

```bash
python3 modules/xeen-art/source/generate_xeen_art.py
```

The generator writes:
- `tiles/xeen_outdoor.png` — 256×32 outdoor/town tileset strip (8 frames of 32×32: grass, road, river, bridge, pine woods, mountain cliff, town cobbles, town rampart wall).
- `walls/dwarven_mine.png` — 512×128 first-person wall set (`wall`, `door`, `floor`, `ceiling` at 128×128 each).
- `sprites/*.png` — 32×32 upright 3D billboard props (`fountain`, `well`, `pine`, `signpost`, `castle_gate`, `lever`, `sun_gear`, `townsfolk`) and monsters (`goblin`, `orc_archer`, `skeleton`, `minotaur`).
