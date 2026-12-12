# classic-tales

**Gaming covers of classic CRPGs, written in [Rusty Tales](https://github.com/FuzzySlipper/rusty-tales).**

## What is a "gaming cover"?

`classic-tales` is not a collection of source ports, literal remakes, or faithful homages. Think of it like a musical cover: strumming the structure and vagaries of classic CRPGs—their mazes, spellbooks, item tables, monster quirks, traps, and town loops—in a different key to see how they sound, using **Rusty Tales** as a **CRPG intermediate language**.

Beyond being fun free open-source exploration, each cover serves as a living stress test for Rusty Tales Core. Leaning on real, idiosyncratic classic CRPG data exposes genuine cross-genre capabilities (out-of-combat spellcasting, item instance state and decay, step-based maze hazards, combat ranks and groups, trapped chests, town rosters) far better than synthetic micro-demos ever could.

## Covers

| Modules | Key / Inspiration | Reference Source | Status |
| --- | --- | --- | --- |
| `proving-rules` + `proving-cover` | *Proving Grounds in a Minor Key* — Wizardry-keyed first-person dungeon crawler | [`davemoore22/sorcery`](https://github.com/davemoore22/sorcery) (GPL-2.0) | Complete (20×20 Floors 1–2, Castle hub, field spells, item state, maze hazards, ranks/groups, trapped chests, tavern/rescue) |
| `sources/iron-citadel-uaf/` → `iron-citadel` | *Iron Citadel* — Original Gold Box / Dungeon Craft (UAF) flat-text mini-dungeon | Original sample (MIT) | Complete (`tales import uaf --base classic` proof: Who Pays, Vault, Shop/Temple/Tavern/Camp, Logic Block, Iron Sentinel combat + loot table, 2D overland transition, golden transcript) |
| `britannia-rules` + `britannia-art` + `britannia-cover` | *Quest of the Avatar (in a Minor Key)* — Ultima IV-keyed overhead/3D/tactical RPG cover | `xu4` (GPL-2.0) & `MagerValp/u4talk` conventions + original procedural pixel art | Complete (8 Virtues, 8 classes, reagent `mix` spell crafting, toroidal 20×16 Britannia overworld with Ship/Horse/Balloon `passable_when` & `party_sprites`, swamp/lava `on_step`, periodic food `step_events`, twin-moon Moongates, wandering town `actors` + `scene.ask` dialogue, Shrine of Compassion, 3D Dungeon Hythloth → 2D tactical puzzle room with floor `triggers`) |
| `britannia-rules` + `britannia-5-rules` + `britannia-art` + `britannia-5-art` + `britannia-5` | *Warriors of Destiny (in a Minor Key)* — Ultima V-keyed living-world RPG cover | Classic Ultima V structural inspiration + original procedural pixel art | Complete (Dawn/Day/Dusk/Night cycle with `area.lighting` tint/ambient & raising castle drawbridge `tile_when`, scheduled townsfolk `schedule` + sleeping sprite swap, Blackthorn curfew guard `patrol` → `chase`/`on_contact`, Shadowlord Faulinei dread & banishment, `campaign.codex` drawer & CLI, Climbing Grapple + Frigate/Skiff `move_actor` + Magic Carpet, pitch-dark `los: true` Underworld with Pitch Torch halo & reversible `toggle_cells` portcullis) |
| `xeen-rules` + `xeen-art` + `xeen-cover` | *Clouds of Xeen (in a Minor Key)* — World of Xeen-keyed first-person outdoor & non-modal combat cover | Classic Might and Magic IV/V structural inspiration + original procedural VGA pixel art | Complete (7 attributes, 5 races, 6 classes, 6 elemental resistances, exploration skills, Gems + Gold, dual melee+bow slots, 5 Xeen spells, rest-cleared stat fountains `clear_on_rest`, open-sky `first_person` `tilemap` sectors with day/dusk/night `area.sky`, seamless `area.exits` crossing between Vertigo Town and Sector A1, directional `facing`/`interact` signs & ore lever, `Walk on Water` spell river crossing via `party_count(self.condition.water_walk) > 0`, and roaming non-modal on-map combat vs Goblins, Orc Archers, Mine Skeletons & Mine Minotaur boss) |
| `eob-rules` + `eob-art` + `eob-cover` | *Beneath the Floating Eye* — Eye of the Beholder / Dungeon Master-keyed phased real-time puzzle-dungeon cover | Classic EoB/DM structural inspiration (clean-room) + original procedural VGA pixel art | Complete (4-hero 2×2 front/back formation, phased real-time `combat.mode: "phased_realtime"` per-hero `cooldown_ticks` & corridor `projectiles` you can sidestep, multi-actor sewer squares with minimap tooltips, throwable/droppable floor items holding stone `pressure_plates`, wall buttons, `illusory` masonry walls, carved keyholes, recessed 3D vertical `pit` chutes dropping from *Upper Cistern Sewers — Level 1* into *Sanctum of the Floating Eye — Level 2*, ration-tracked `camp` resting, and the *Floating Eye Tyrant* boss + *Scepter of the Deep* finale) |
| `darkpools-rules` + `darkpools-art` + `darkpools-cover` | *Citadel of the Dark Pools* — Gold Box / *Pools of Darkness*-keyed brutal turn-based tactical gauntlet | Classic SSI Gold Box structural inspiration (clean-room) + original procedural VGA pixel art | Complete (Hard-tier 100% turn-based benchmark: deterministic 4-active + 2-bench Muster Roll swap, transparent Scouting Brief Codex, tight-budget Quartermaster counter-gear, one-way sealed obsidian portal, 2 Camp Rations & `prepares_spells`, 5 escalating 11×7 2D tactical grid encounters with LOS pillars `#`, cinder rubble `~`, elemental immunities/vulnerabilities, combined-arms `combat-behavior` AI kiters/healers/pyromancers/conduits, searchable Reliquary secret counter-cache, and *Sovereign Malakor* finale with built-in milestone leaderboard telemetry) |
| `qfg-rules` + `qfg-art` + `qfg-cover` | *So You Want to Be a Hero (in a Minor Key)* — Quest for Glory-keyed text-parser adventure-RPG cover | Classic Sierra adventure-RPG structural inspiration (clean-room) + original procedural EGA/VGA storybook pixel art | Complete (0–100 immediate practice-based skills via `advancement.improvement.immediate` + `on_failure` + `max: 100` + `spell.skill`, declarative `area.objects` verb-noun puzzles with `look at`, `read`, `sign`, `spar`, `climb`, `throw ... at`, `cast fetch/calm/flame_dart/open at`, `duel`, `sneak`, `pick`, `force`, `give ... to`, and one-shot `ask <npc> about <topic>`, day/night scheduled Aldervale Town Square + Guild Hall + Healer's Glade + Brigand Ridge, Hero Points HUD & Codex, and 3 zero-refusal class-divergent goldens for Fighter, Magic User, and Thief) |
| `captive-rules` + `captive-art` + `captive-cover` | *Signal Zero* — Captive (1990)-keyed real-time tactical droid-crawler cover | Classic Amiga/ST sci-fi droid crawler structural inspiration (clean-room) + original procedural CRT/industrial pixel art | Complete (4 combat droids + fixed central `Uplink` relay in a 3×3 `abcc_ring` formation where unscreened gaps expose `Uplink`, `tactics.may_move` drive-lock during re-form & Breach Rush, `Pulse Carbine` auto-vent follow-up, `Scatter Blast` (`shape: "area"`) vs multi-unit Enforcer squads, `Field Weld` (`shape: "ally"`), `hearing`-radius patrolling foes, `voxels` rendered sloped catwalks + seed-generated `base_foundry` with `emit.tactics` and `door_fields`, Radar-tag minimap tracking, non-blocking `placement: "hud"` ABCC telemetry & 45s core-detonation countdown panels, clickable HUD tactical action strip, and `party.defeat` ABCC chassis redeploy) |

More covers (e.g. Ultima-keyed overworld/towns, Gold Box tactical adventures) are planned as Rusty Tales grows.

## Provenance & Licence

This repository is free, non-commercial open-source work created for exploration and testing. See [PROVENANCE.md](PROVENANCE.md) for source attributions, licence notices, and notes on how reference structures are adapted. No proprietary game binaries, artwork, or verbatim commercial text are included.

## Running & Validating

`classic-tales` expects a sibling checkout of `rusty-tales` (`../rusty-tales`, configured in `tales.json`) for shared art modules (`wizardry-art`) and the `tales` CLI:

```bash
# Validate every module and run the deterministic smoke playtest
./scripts/smoke-test.sh

# Validate individually
dotnet run --project ../rusty-tales/src/RustyTales.Cli -- module validate modules/proving-rules
dotnet run --project ../rusty-tales/src/RustyTales.Cli -- module validate modules/proving-cover

# Inspect maps as ASCII
dotnet run --project ../rusty-tales/src/RustyTales.Cli -- map render proving-cover:floor1 --module modules/proving-cover

# Open the Rusty Tales Workbench (2D maps, event graphs, streamed playtest)
dotnet run --project ../rusty-tales/src/RustyTales.Cli -- workbench --modules modules --modules ../rusty-tales/modules
```

Art modules (`modules/*-art`) are also discovered automatically by the standalone **Asset Studio Hub** (`scanDirs` in `~/.config/asset-studio/hub.json`), with the Rusty Tales Playtest plugin bridging to the multi-root Workbench.
