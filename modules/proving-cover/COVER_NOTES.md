# Cover Notes: Proving Grounds in a Minor Key

This document tracks how `proving-cover` adapts `davemoore22/sorcery` (Wizardry 1) onto Rusty Tales today, and which approximations will be replaced as the `rusty-goldbox` `#11293` capability tasks land.

## Running natively in Rusty Tales today
- **Full 20×20 Floors 1 & 2 edge-wall topology** converted directly from `sorcery`'s `dat/maps.json` (walls, doors, secret doors via `SS`/`S` + `search`, stairs, teleporters, elevator, pit placards, Bronze/Silver/Gold Keys, Bear & Frog Statues, Murphy's Shade shrine).
- **6 attributes, 5 races, 8 classes** (including dual-school Bishop, Samurai, Lord, Ninja) with descending AC (`10` down), separate `arcane_1..7` and `divine_1..7` spell tracks, and 6-member per-character inventory packs with 6 equipment slots.
- **Castle hub** with Boltac's Trading Post (finite stock + buying policy), Temple of Cant (priced heal/cure/revive services), Adventurer's Inn (Stables spell-only rest vs. Royal Suite full rest), and Training Grounds (XP level-up).
- **First-person combat presentation** (`first_person`) using `wizardry-art` puppets, icons, portraits, wall set, and Grimoire skin.
- **Out-of-combat field spellcasting (`#11295`):** `cast <member> <spell> [target]` supports `Dios`, `Dial`, `Latumofis`, `Madi` (healing/curing), `Dumapic` (dungeon coordinate/wall readout), `Maporfic` (party exploration AC ward), and `Loktofeit` (recall to Castle).
- **Declarative tags, typed damage & resistances (`#11296`):** All monsters carry Wizardry category `tags` (`undead`, `dragon`, `were`, `animal`, `enchanted`, etc.) and elemental `damage_type` modifiers (e.g. `Fire Dragon` fire immunity + cold weakness, `Undead` poison immunity + sacred weakness, `Creeping Coin` elemental resistances, `Gargoyle` physical DR); elemental spells and breath weapons emit typed damage (`fire`, `cold`, `magic`, `sacred`, `physical`, `poison`); slayer weapons (`Dragon Slayer`, `Were Slayer`, `Mace of Unlife`) branch on `target.tag.<tag>`; and alignment features (`Good`, `Neutral`, `Evil`) gate alignment-tagged relics (`Plate Mail +2 (Good)`, `Helm +2 (Evil)`, `Shurikens`) via `item.tag.<tag>`.

## Current baseline approximations (queued under Den `#11293`)

| Classic Wizardry Mechanic | Baseline Approximation in `0.1.0` | Upcoming Tales Task |
| --- | --- | --- |
| Coordinate-entry teleport (`MALOR`) & trap-divination (`CALFO`) | `Loktofeit` recalls to Castle; `CALFO` awaits trap loop | `#11301` Trapped-chest loop |
| Unidentified loot, cursed items (`-2`, Ring of Death), in-combat scrolls/staves, probabilistic decay (`Staff of Montino` -> `Staff`) | All items identified on pickup; potions usable out of combat only | `#11297` Item instance state, in-combat item use, curses & decay |
| Toroidal wrap-around (`Floor 1 x=10`, `Floor 2 y=2,3,10`), darkness zones (38 cells on F1, 24 on F2), one-way doors/walls (28 on F1, 9 on F2), spinners, step-based wandering encounters & poison/regen ticks | Wrap edges bridged via facing-gated `teleport` cells; one-way edges mapped to `DD`/`SS`; encounters placed on key room cells | `#11298` Step-based exploration, wandering encounters, step ticks & maze hazards |
| Front 3 / Back 3 formation ranks, party `reorder`, multi-group encounters (`MAHALITO` hits one group), `Call` reinforcements, unknown enemy names/sprites (`LATUMAPIC`) | Fieldless `first_person` combat where area spells hit `all_enemies`; all foes identified | `#11299` Combat groups, front/back ranks, summoning & unknown enemies |
| Monster reward tables (`reward 1`/`2`), member-selected Inspect/Disarm/`CALFO` trapped chests | Static `treasure` + `check` events with fixed `"member"` index | `#11301` Weighted loot tables, member-selected checks & trapped-chest loop |
| Level drain, `Dead -> Ashes -> Lost` resurrection escalation, Wizardry reclassing, Tavern roster swapping & maze corpse recovery | Temple cures `dead`/`stoned`/`paralyzed`/`poisoned`; fixed 6-hero starting party (with custom creation also supported) | `#11300` Structural character mutations, multi-stage death & town roster/rescue loop |
