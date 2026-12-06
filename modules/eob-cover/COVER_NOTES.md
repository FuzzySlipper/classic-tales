# Cover Notes — *Beneath the Floating Eye* (`eob-cover`)

This 2-level cover campaign exercises Rusty Tales' Eye of the Beholder /
Dungeon Master capability stack:

1. **Phased real-time grid simulation (`EOB-1`):**
   - `clock: { "mode": "phased", "tick_ms": 650, "party_cooldown_ticks": 2, "hostile_cooldown_ticks": 3 }`
   - 2×2 party formation (`front_row_size: 2`): **Bram** (Fighter) and **Serah** (Paladin) hold the front row for melee strikes while **Aldous** (Cleric) and **Vesper** (Mage) sling stones, shoot bows/darts, and cast corridor spells from the back row (`reorder` swaps ranks at any time).
   - Dodgeable corridor projectiles: the Kobold Slinger on Level 1 and the **Floating Eye Tyrant** on Level 2 launch visible 3D & minimap projectiles that advance 1 tile per tick—step sideways into alcoves to dodge them.
   - Spacebar or the top-bar `▶ Live` / `⏸ Paused` button pauses and resumes the Engine-admitted clock; menus and character sheets auto-pause cleanly.
2. **Vertical puzzle dungeons (`EOB-2`):**
   - **Persistent floor items & `drop`/`take`/`throw`:** Pick up stones, throwing daggers, rations, keys, and gems from the dungeon floor; drop or throw a heavy stone onto the Level 1 weighted pressure plate to keep the iron sewer grate open.
   - **Weighted pressure plates (`weight_triggered: true` + `on_release`):** Depressing `[1, 0]` opens the iron sewer grate; removing the weight slams it shut.
   - **Wall button & keyhole sockets (`requires_item` + `consume_item`):** Press the loose sewer brick in `[0, 1]`, insert the **Carved Stone Gem** into the Level 1 gem socket at `[4, 2]`, and unlock the Level 2 Sanctum seal at `[2, 1]` with the **Brass Sanctum Key**.
   - **Illusory masonry wall (`I`):** Solid-looking brick east of `[4, 1]` on Level 1 hides the Carved Stone Gem cache—walk or throw straight through it.
   - **Recessed 3D vertical pit chute (`pit`):** Stepping into `[6, 2]` on Level 1 drops the party through the shaft into Level 2 (*Sanctum of the Floating Eye*) with fall damage.
3. **Multi-actor squares & Fog of War (`#11439`, `#11445`, `#11446`):**
   - `max_actors_per_cell: 4` with staggered 3D multi-occupant packs (`[4, 0]` on Level 1 and `[1, 2]` on Level 2), dynamic minimap mob icons, and FoW-gated hover tooltips (`inspect` CLI parity).
4. **Ration upkeep & classic dungeon traps:**
   - Periodic `step_events` decrement rations every 8 steps (with `act eat_ration` to replenish), plus a disorienting `spinner` tile at `[0, 0]` on Level 2.
