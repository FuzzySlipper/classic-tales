# Warriors of Destiny (in a Minor Key) — Cover Notes

`britannia-5` translates the signature living-world pillars of *Ultima V* into pure declarative Rusty Tales data (zero C# module code):

1. **Living Britain & Blackthorn's Regime (`britain_keep`):**
   - A 4-watch day/night cycle (`Dawn`, `Day`, `Dusk`, `Night`) driven by `floor((campaign.steps + campaign.var.clock_offset) / 12) % 4`, surfaced in the top HUD (`Time`, `Shadow`, `Travel`) and `area.lighting` (`ambient`, conditional Dawn/Dusk/Night tints, haunted violet night while Faulinei lives, `light_radius: 2`, `torch_radius: 5`, `los: true`).
   - Britain's castle drawbridge uses `tile_when` + `passable_when` to raise at Night and lower at Dawn/Day/Dusk.
   - **Gwenno** follows a 3-slot `schedule`: tending her provision counter by Dawn/Day, visiting the Wayfarer Tavern at Dusk (`wander` with `radius: 1`), and walking home to her wooden cot at Night (swapping to `britannia-5-art:sleeping_npc`).
   - The **Blackthorn Curfew Guard** patrols a daytime square (`movement: "patrol"`, `waypoints`) and switches to LOS-aware pursuit (`movement: "chase"`, `chase_range: 4`, `chase_sight: true`, `on_contact`) at Night.
   - **Sentri** of the Resistance appears in the Wayfarer Tavern under cover of Night.

2. **Shadowlord Threat & Codex Detective Loop (`campaign.codex`):**
   - **Faulinei, Shadowlord of Falsehood** stalks Castle Britain's inner east hall (`chase` + `on_contact`), inflicting `shadow_curse` (*Shadowlord's Dread*) until banished.
   - Keyword `ask` dialogues with **Iolo**, **Sentri**, and the **Castle Archivist** automatically record discovered lore in the `campaign.codex` drawer and CLI (`codex [category]`) under **Words of Power**, **Shadowlords**, and **Resistance Clues**.

3. **Multi-Transport Overworld (`britannia5_overworld`, `wrap: true`):**
   - **Climbing Grapple** (`carried(item.tag.climb) > 0`) opens High Mountain passes (`^`) to reach the northern Resistance cache holding the **Magic Carpet** and **Shamino**.
   - **Frigate + Deployable Skiff** (`move_actor` parking): sail the Frigate across Deep Ocean (`~`), then **Launch Skiff** (`act deploy_skiff`) to cross Shallow Reefs (`=`) onto Deceit Isle.
   - **Magic Carpet** (`act fly_carpet`) glides freely across mountains, sea, reefs, and swamps.

4. **Dark Overhead LOS Underworld (`underworld_deceit`):**
   - Speaking the discovered Word of Power **FALLAX** unseals Dungeon Deceit.
   - Inside, `area.lighting` (`ambient: 0.14`, `#334477` gloom, `light_radius: 2`, `torch_radius: 5`, `los: true`) makes lighting a **Pitch Torch** or **Light Mixture** essential to pierce cavern shadows.
   - Pulling the **Iron Gate Lever** triggers reversible `toggle_cells` (synchronized with `tile_when`) on the Vault's **Iron Portcullis**, unlocking the gargoyle-guarded **Shard of Falsehood** to cast into Britain's **Flame of Truth** and banish Faulinei.
