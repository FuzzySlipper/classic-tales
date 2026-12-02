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
dotnet run --project ../rusty-tales/src/RustyTales.Cli -- map render modules/proving-cover:floor1

# Open the interactive Studio Workbench (2D maps, event graphs, streamed playtest)
dotnet run --project ../rusty-tales/src/RustyTales.Cli -- workbench modules/proving-cover
```
