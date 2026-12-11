# Provenance — `qfg-rules`

Original clean-room 0–100 practice-based skill ruleset authored for Rusty Tales
(`classic-tales`), inspired by the spirit of classic adventure-RPGs (*Quest for
Glory I: So You Want to Be a Hero*).

- Five core attributes (`strength`, `intelligence`, `agility`, `vitality`,
  `luck`) and eight practiced 0–100 skills (`weapon_use`, `parry`, `dodge`,
  `climbing`, `lockpicking`, `stealth`, `throwing`, `magic`).
- Uses `advancement.kind: "improvement"` with `immediate: true`,
  `on_failure: true`, and `max: "100"`, so both successful and failed attempts
  immediately train skills through use.
- Three iconic hero classes (`fighter`, `magic_user`, `thief`), adventure spells
  (`fetch`, `calm`, `open`, `flame_dart`, `zap`) that practice `magic`, and
  side-view duel combat.
- Contains zero copied Sierra Entertainment text, trademarks, formulas, or
  assets.
