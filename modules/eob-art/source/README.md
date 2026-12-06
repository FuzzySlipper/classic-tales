# Regenerating `eob-art`

All runtime PNG files (`walls/*.png`, `sprites/*.png`) are generated
deterministically by `generate_art.py` (fixed seed, pure Pillow):

```bash
python3 modules/eob-art/source/generate_art.py
```
