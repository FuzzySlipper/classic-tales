# Cover Notes — *Citadel of the Dark Pools* (`darkpools-cover`)

A compact, brutally fair, 100% turn-based Gold Box tactical gauntlet designed for both human players and AI-agent evaluation leaderboards:

1. **Deterministic Pre-Delve Prep (`muster_outpost`):**
   - Starts with a balanced 4-hero squad (**Kaelen** Fighter, **Lyra** Cleric, **Toren** Evoker Mage, **Vex** Ranger) plus 2 fixed-stat reserve specialists (**Sera** Paladin with *Protection from Fire* & *Divine Smite*, **Orin** Control Mage with 2× *Hold Person* & 2× *Frost Lance*) in the Muster Roll (`tavern`).
   - A **Scouting Table** (Codex) transparently briefs every wing's enemy roles and elemental counters (zero guesswork).
   - A **Quartermaster** (`shop`) sells targeted counter-gear against a tight pooled gold purse (`240g`), right before a **one-way sealed portal** into the Citadel.
2. **Strict Resource Attrition:**
   - All casters use classic Gold Box spell memorization (`prepares_spells: true` + explicit `memorised` lists).
   - The expedition carries exactly **2 Camp Rations** (`act make_camp`, `prepare: true`) for all 5 encounters — no infinite free resting or XP farming.
3. **5 Escalating 2D Tactical Milestones (`milestones` 0..5):**
   - **M1 — Sunken Gatehouse:** Chokepoint pillars vs Blackguards + kiting Venom Crossbowmen.
   - **M2 — Forged Reliquary:** Physical-resistant Wraiths guarding a searchable secret masonry wall (`S`) hiding the *Sunblade of Dawn*, *Wand of Frost Lance*, and *Ring of Iron Will*.
   - **M3 — The Cinder Nave:** Rough cinder terrain (`~`) vs Bane-Priest healer + twin Cinder Pyromancers (AoE *Fireball*).
   - **M4 — The Golem Foundry:** Fire-immune *Obsidian Golem* (1.5× weak to blunt & cold) backed by twin *Forge Repair Conduits* — punishes tunnelling the golem before killing its healers.
   - **M5 — Throne of the Dark Pool:** *Sovereign Malakor* (*Hold* + *Dark Pool Inferno* + pillar kiting) + *Dread Knight Champion* + *Bane-Priest* + *Shadow Crossbowman*.
4. **Leaderboard Telemetry:**
   - Campaign variables `milestones` (`0..5`), `rests_used` (`0..2`), `cache_claimed`, and `victory` provide exact progress and cleanliness metrics whether a run clears or wipes.
