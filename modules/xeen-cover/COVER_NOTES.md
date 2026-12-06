# Cover Notes — Clouds of Xeen (in a Minor Key)

## Structure
Three seamlessly connected first-person sectors recreate the opening rhythm of *Clouds of Xeen*:

1. **Vertigo Town (`vertigo_town`)** — Open-sky walled starter town (`9×9` `first_person` `tilemap` + day/dusk/night `sky`):
   - **Blacksmith**, **Temple of Vertigo**, **Vertigo Guild**, **Training Hall**, **Clouded Flagon Tavern**, and **Clouded Flagon Inn** (full HP/SP rest clearing temporary fountain buffs).
   - **Fountain of Might** (`+10 Might` until rest) & **Well of Iron** (`+5 AC` until rest).
   - **Directional Town Signpost** (`facing: east` for the Sector A1 road notice; `facing: west` for the town directory).
   - Seamless `east` sector border exit (`preserve: true`) straight onto the Vertigo Plains road.
2. **Sector A1 — Vertigo Plains (`sector_a1`)** — Open-sky wilderness (`11×9` `first_person` `tilemap` + `sky`):
   - Winding **Vertigo River** (`blocks_sight: false` flat water, passable across the wooden bridge or via `cast 3 walk_on_water` using `party_count(self.condition.water_walk) > 0` for 14 steps).
   - **Well of Precision** (`+10 Accuracy` until rest) east of the river.
   - Roaming non-modal on-map encounters: patrolling **Goblin Raiders** (pack of 2) that charge down the western road into melee and patrolling **Orc Archers** (pack of 2) loosing arrows east of the bridge.
   - **Dwarven Mine Gate** leading underground.
3. **Dwarven Mine (`dwarven_mine`)** — Torch-lit dungeon (`9×7` `first_person` `map` + `xeen-art:dwarven_mine_wall` + `lighting`):
   - Illuminated by `cast 3 torch_light` or using a `Pitch Torch`.
   - Non-modal corridor firefights against **Mine Skeletons** (pack of 2) and the **Mine Minotaur** boss.
   - **Directional Ore Gate Lever** (`facing: north`) unsealing the **Dwarven Sun-Gear** shrine in the south vault.

## Walkthrough Highlights
- Drink from the **Fountain of Might** in Vertigo Town (`interact` / `drink`), read the east-facing road signpost (`read`), and walk east through the town gate seamlessly into **Sector A1**.
- Fight the roaming **Goblin Raiders** and **Orc Archers** in non-modal first-person combat (`shoot`, `cast 4 fireball`, `cast 4 magic_arrow`, `attack`, `quick`).
- Cast **Walk on Water** (`cast 3 walk_on_water`) to cross the river directly to the **Well of Precision** before the 14-step enchantment expires.
- Enter the **Dwarven Mine**, cast `torch_light`, clear the **Mine Skeletons**, pull the north-facing **Ore Gate Lever**, slay the **Mine Minotaur**, claim the **Dwarven Sun-Gear**, and return to the **Vertigo Guild** — then rest at the **Clouded Flagon Inn** to observe temporary fountain buffs clearing cleanly.
