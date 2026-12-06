# Regenerating `britannia-5-art`

All runtime PNG tilesets and sprites in `modules/britannia-5-art/` are generated deterministically from `generate_britannia5_art.py` using Python's standard library (`zlib`, `struct`):

```bash
python3 modules/britannia-5-art/source/generate_britannia5_art.py
```

Outputs:
- `tiles/britain_keep.png` (16 frames, 16x16: cobble, lawn, castle brick, oak door, moat, lowered drawbridge, raised drawbridge, royal carpet, counter, timber floor, wooden cot, tavern hearth, marble altar plinth, oak tree, Blackthorn banner stone, cellar trapdoor)
- `tiles/underworld.png` (10 frames, 16x16: obsidian flagstone, basalt wall, magma chasm, closed portcullis, open portcullis arch, gate lever, runic threshold, stairs up, obsidian vault plinth, underground stream)
- `sprites/*.png` (9 16x16 RGBA sprites: `shadowlord`, `blackthorn_guard`, `gargoyle`, `sleeping_npc`, `skiff`, `carpet`, `resistance_agent`, `shard_prop`, `flame_prop`)
