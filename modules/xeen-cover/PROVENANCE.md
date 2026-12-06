# Provenance — `xeen-cover`

`xeen-cover` (*Clouds of Xeen (in a Minor Key)*) is an original Rusty Tales campaign module written as a small, faithful mechanical cover in the spirit of *Might and Magic IV/V: World of Xeen* (New World Computing, 1992–1993).

- **What it showcases:**
  - Open-sky first-person outdoor sectors (`area.sky` day/dusk/night + `tilemap` ground + extruded opaque terrain + flat rivers + upright 3D billboard props & monsters).
  - Seamless N/E/S/W sector border crossings (`area.exits` with `preserve: true`) between **Vertigo Town** and **Sector A1 (Vertigo Plains)**.
  - Directional face interactions (`facing`, `interact`, `label`) for town signposts, stat fountains, town services, mine gate, and Dwarven Mine lever.
  - Temporary rest-cleared fountain buffs (`condition.clear_on_rest: true`) that boost stats until the party rests at the Clouded Flagon Inn or camps.
  - Non-modal on-map turn-based combat (`attack`, `shoot`, `cast`, `quick`) across outdoor roads and torch-lit mine corridors against Goblins, Orc Archers, Mine Skeletons, and the Mine Minotaur.
- **Content provenance:** All prose, maps, events, NPCs, and procedural artwork are 100% original work created for Rusty Tales.
