# Provenance & Attribution

`classic-tales` is a free, non-commercial open-source collection of **gaming covers** authored in the [Rusty Tales](https://github.com/FuzzySlipper/rusty-tales) module format.

## Creative-Cover Scope
- Each cover riffs on the *mechanical structures and design vagaries* of classic CRPGs (maze layouts, spell slots, item economies, monster rosters, town/dungeon loops) translated into Rusty Tales' data-driven format.
- Modules are original creative re-arrangements written for fun, experimentation, and engine capability testing—not source ports, literal remakes, or replacements for commercial games.
- **No commercial binaries, proprietary artwork, sound files, or verbatim commercial prose are distributed here.** Visual presentation reuses open first-party Rusty Tales art modules (`wizardry-art`, original artwork created for Rusty Tales).

## Open-Source Reference Projects

### `proving-rules` & `proving-cover`
- **Reference project:** [`davemoore22/sorcery`](https://github.com/davemoore22/sorcery) by Dave Moore, licensed under **GNU GPL v2**.
- **What was referenced:**
  - `dat/maps.json` — Grid Cartographer maze wall/door/landmark topology for Floors -1 and -2, converted into Rusty Tales ASCII `AreaMap` grids via `scripts/convert_sorcery_maps.py` and re-voiced as *Proving Grounds in a Minor Key*.
  - `dat/items.json` — Structural reference for classic dungeon-crawler weapon, armour, shield, helm, gauntlet, consumable, and quest-key progressions.
  - `dat/monsters.json` — Structural reference for early-to-mid dungeon monster archetypes, HP dice, armour classes, attack counts, spellcasting tiers, and XP curves.
  - `inc/magic/enum.hpp`, `inc/common/enum.hpp`, `inc/engine/enum.hpp` — Structural reference for arcane/divine spell tiers, races, classes, status conditions, and castle/maze loop features.
- **Licence:** Because the map topology converter and data adaptations draw directly on `davemoore22/sorcery` (GPL-2.0), this repository carries the GNU GPL v2 licence (`LICENSE`).
- **Approximations & capability gaps:** See `modules/proving-cover/COVER_NOTES.md` for a detailed list of what runs natively in Rusty Tales today vs. mechanics queued in Rusty Tales Core (`rusty-goldbox` Den campaign `#11293`).

### `britannia-rules`, `britannia-art` & `britannia-cover`
- **Reference inspirations:** Open-source Ultima IV references (`xu4`, GPL-2.0; `MagerValp/u4talk`) for the 8-Virtue, 8-class (`Mage`–`Shepherd`), 8-reagent spell-mixing, overworld transport/hazard, twin-moon Moongate, keyword town-dialogue, and 3D-dungeon-to-2D-tactical-room design structure.
- **Content & artwork:** All maps, dialogue prose, formulas, and pixel art (`modules/britannia-art/source/generate_britannia_art.py`) are 100% original cover content authored for Rusty Tales.
- **Cover notes:** See `modules/britannia-cover/COVER_NOTES.md`.

### `britannia-5-rules`, `britannia-5-art` & `britannia-5`
- **Reference inspirations:** Classic *Ultima V: Warriors of Destiny* living-world structure (day/night watches with raising castle drawbridges, scheduled townsfolk working/socializing/sleeping, night curfew guard patrols, roaming Shadowlord dread and Shard-into-Flame banishment, Frigate/Skiff/Grapple/Carpet exploration, Word of Power dungeon seal, and dark torch-lit overhead LOS Underworld with reversible portcullis levers).
- **Content & artwork:** All maps, scenes, Codex notes, extension rules, and procedural pixel art (`modules/britannia-5-art/source/generate_britannia5_art.py`) are 100% original cover content authored for Rusty Tales.
- **Cover notes:** See `modules/britannia-5/COVER_NOTES.md`.

### `xeen-rules`, `xeen-art` & `xeen-cover`
- **Reference inspirations:** Classic *Might and Magic IV/V: World of Xeen* outdoor first-person tilemap exploration, stat fountains, elemental resistances, and non-modal grid combat.
- **Content & artwork:** All maps, rules, dialogue, and procedural VGA pixel art (`modules/xeen-art/source/generate_xeen_art.py`) are 100% original cover content authored for Rusty Tales.
- **Cover notes:** See `modules/xeen-cover/COVER_NOTES.md`.

### `eob-rules`, `eob-art` & `eob-cover`
- **Reference inspirations:** Classic *Eye of the Beholder* and *Dungeon Master* first-person real-time grid crawlers (2×2 four-hero formation, per-hero attack/spell cooldowns, dodgeable corridor projectiles, weighted floor pressure plates, wall buttons, illusory masonry walls, keyholes, multi-level vertical pit drops, and ration-gated camp resting).
- **Content & artwork:** 100% clean-room original rules, maps, prose, and procedural VGA pixel art (`modules/eob-art/source/generate_art.py`) with no copied text, artwork, or third-party trademarks.
- **Cover notes:** See `modules/eob-cover/COVER_NOTES.md`.

### `darkpools-rules`, `darkpools-art` & `darkpools-cover`
- **Reference inspirations:** Classic SSI Gold Box tactical RPGs (especially *Pools of Darkness*): turn-based 1st-person sealed citadel exploration paired with hand-crafted 2D tactical grid combat (LOS pillars, rough terrain, memorized spells, elemental resistances/vulnerabilities, combined-arms AI behaviors, and strict camp-ration attrition).
- **Content & artwork:** 100% clean-room original rules, maps, encounters, prose, and procedural VGA pixel art (`modules/darkpools-art/source/generate_art.py`) with no copied text, artwork, or third-party trademarks.
- **Cover notes:** See `modules/darkpools-cover/COVER_NOTES.md`.

### `captive-rules`, `captive-art` & `captive-cover`
- **Reference inspirations:** Classic 1990 Amiga/Atari ST sci-fi droid crawler *Captive* (remote briefcase ABCC droid squad control, modular chassis upgrades, non-resting battery/hull maintenance, Radar Eye tactical minimap tracking, procedural detention-base infiltration, and fusion-generator sabotage countdown + shuttle extraction), combined with Rusty Tales' real-time 3×3 formation screening, `voxels` area rendering, and Tactics domain hooks.
- **Content & artwork:** 100% clean-room original rules, generators, TypeScript scripts, prose, and procedural industrial/CRT pixel art (`modules/captive-art/source/generate_captive_art.py`) with no copied text, artwork, or third-party trademarks.
