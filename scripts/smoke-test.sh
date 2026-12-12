#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TALES_PROJECT="${TALES_PROJECT:-$ROOT/../rusty-tales/src/RustyTales.Cli}"
RUSTY_TALES_MODULES="${RUSTY_TALES_MODULES:-$ROOT/../rusty-tales/modules}"

run_tales() {
  dotnet run --no-build --project "$TALES_PROJECT" -- "$@"
}

# Build once if the CLI binary isn't built yet
if [[ ! -d "$TALES_PROJECT/bin" ]]; then
  dotnet build "$TALES_PROJECT" -v quiet
fi

cd "$ROOT"

echo "==> Validating proving-rules"
run_tales module validate modules/proving-rules

echo "==> Validating proving-cover"
run_tales module validate modules/proving-cover

echo "==> Checking proving-cover module graph diagnostics"
run_tales module graph modules/proving-cover --json | python3 -c '
import json, sys
g = json.load(sys.stdin)
areas = len(g.get("areas", []))
events = len(g.get("events", []))
errors = [d for d in g.get("issues", []) if d.get("severity") == "error"]
print(f"Graph: {areas} areas, {events} events, {len(errors)} errors")
if errors:
    for d in errors:
        print("  ERROR:", d)
    sys.exit(1)
'

check_golden() {
  local name="$1"
  local seed="$2"
  local script="$3"
  local campaign="$4"
  shift 4
  local golden="tests/golden/${name}.golden.txt"
  local tmp
  tmp="$(mktemp)"
  trap 'rm -f "$tmp"' RETURN

  echo "==> Running deterministic playtest: ${name} (seed ${seed})"
  run_tales play \
    --campaign "$campaign" \
    "$@" \
    --seed "$seed" \
    --combat-control auto \
    --script "$script" \
    --fail-on-refusal > "$tmp"

  if [[ "${UPDATE_GOLDEN:-0}" == "1" || ! -f "$golden" ]]; then
    mkdir -p "$(dirname "$golden")"
    cp "$tmp" "$golden"
    echo "    wrote golden: $golden ($(wc -l < "$golden") lines)"
  else
    diff -u "$golden" "$tmp"
    echo "    matched golden: $golden ($(wc -l < "$golden") lines)"
  fi
}

check_golden "proving-grounds-smoke" 42 "tests/proving-grounds-smoke.txt" "modules/proving-cover"
check_golden "proving-grounds-deep" 77 "tests/proving-grounds-deep.txt" "modules/proving-cover"
check_golden "proving-grounds-rescue" 101 "tests/proving-grounds-rescue.txt" "modules/proving-cover"

echo "==> Importing Iron Citadel (Dungeon Craft UAF sample) -> validated modules"
IMPORT_OUT="$ROOT/imported/iron-citadel"
run_tales import uaf "$ROOT/sources/iron-citadel-uaf" \
  --out "$IMPORT_OUT" \
  --id iron-citadel \
  --title "Iron Citadel" \
  --base classic \
  --modules "$RUSTY_TALES_MODULES" \
  --overwrite \
  --json | python3 -c '
import json, sys
r = json.load(sys.stdin)
v, a, e, gd, td = r["valid"], r["graphAreas"], r["graphEvents"], len(r["graphDiagnostics"]), len(r["todos"])
print(f"Import: valid={v}, areas={a}, events={e}, graphDiags={gd}, todos={td}")
assert v, r["validationDiagnostics"]
assert gd == 0, r["graphDiagnostics"]
assert td >= 1, "Expected GPDL script TODO for Ember Ward"
'

check_golden "iron-citadel-smoke" 17 "tests/iron-citadel-smoke.txt" "$IMPORT_OUT/modules/iron-citadel" \
  --modules "$IMPORT_OUT/modules" --modules "$RUSTY_TALES_MODULES"

echo "==> Validating britannia-rules"
run_tales module validate modules/britannia-rules

echo "==> Validating britannia-art"
run_tales module validate modules/britannia-art

echo "==> Validating britannia-cover"
run_tales module validate modules/britannia-cover

echo "==> Checking britannia-cover module graph diagnostics"
run_tales module graph modules/britannia-cover --json | python3 -c '
import json, sys
g = json.load(sys.stdin)
areas = len(g.get("areas", []))
events = len(g.get("events", []))
issues = g.get("issues", [])
print(f"Graph: {areas} areas, {events} events, {len(issues)} issues")
if issues:
    for d in issues:
        print("  ISSUE:", d)
    sys.exit(1)
'

check_golden "britannia-smoke" 42 "tests/britannia-smoke.txt" "modules/britannia-cover"
check_golden "britannia-moongate-balloon" 77 "tests/britannia-moongate-balloon.txt" "modules/britannia-cover"

echo "==> Validating britannia-5-rules"
run_tales module validate modules/britannia-5-rules

echo "==> Validating britannia-5-art"
run_tales module validate modules/britannia-5-art

echo "==> Validating britannia-5"
run_tales module validate modules/britannia-5

echo "==> Checking britannia-5 module graph diagnostics"
run_tales module graph modules/britannia-5 --json | python3 -c '
import json, sys
g = json.load(sys.stdin)
areas = len(g.get("areas", []))
events = len(g.get("events", []))
issues = g.get("issues", [])
print(f"Graph: {areas} areas, {events} events, {len(issues)} issues")
if issues:
    for d in issues:
        print("  ISSUE:", d)
    sys.exit(1)
'

check_golden "britannia5-schedules-curfew" 42 "tests/britannia5-schedules-curfew.txt" "modules/britannia-5"
check_golden "britannia5-underworld-banish" 77 "tests/britannia5-underworld-banish.txt" "modules/britannia-5"

echo "==> Validating xeen-rules"
run_tales module validate modules/xeen-rules

echo "==> Validating xeen-art"
run_tales module validate modules/xeen-art

echo "==> Validating xeen-cover"
run_tales module validate modules/xeen-cover

echo "==> Checking xeen-cover module graph diagnostics"
run_tales module graph modules/xeen-cover --json | python3 -c '
import json, sys
g = json.load(sys.stdin)
areas = len(g.get("areas", []))
events = len(g.get("events", []))
issues = g.get("issues", [])
print(f"Graph: {areas} areas, {events} events, {len(issues)} issues")
if issues:
    for d in issues:
        print("  ISSUE:", d)
    sys.exit(1)
'

check_golden "xeen-town-and-plains" 42 "tests/xeen-town-and-plains.txt" "modules/xeen-cover"
check_golden "xeen-dwarven-mine" 77 "tests/xeen-dwarven-mine.txt" "modules/xeen-cover"

echo "==> Verifying xeen-cover monster critical damage and Walk on Water spell gating/expiry"
python3 - "$TALES_PROJECT" <<'PY'
import subprocess, sys, tempfile

tales_project = sys.argv[1]

def run_play(seed: int, script_path: str) -> str:
    r = subprocess.run(
        [
            "dotnet", "run", "--no-build", "--project", tales_project, "--",
            "play", "--campaign", "modules/xeen-cover",
            "--seed", str(seed), "--combat-control", "auto",
            "--script", script_path,
        ],
        capture_output=True, text=True, check=True,
    )
    return r.stdout

# 1. Monster natural-20 critical hits deal damage (both ranged monster_arrow on seed 4 and melee monster_melee on seed 5).
for seed, monster in [(4, "Orc Archers"), (5, "Goblin Raiders")]:
    lines = run_play(seed, "tests/xeen-town-and-plains.txt").splitlines()
    crits = [i for i, l in enumerate(lines) if monster in l and "critical." in l]
    assert crits, f"Expected a {monster} critical roll on seed {seed}"
    for idx in crits:
        assert idx + 1 < len(lines) and "loses " in lines[idx + 1], (
            f"{monster} critical roll did not deal damage: {lines[idx:idx+2]}"
        )
print("    verified monster critical damage (Orc Archers ranged + Goblin Raiders melee)")

# 2. Walk on Water spell gates Vertigo River passability and re-blocks after 14-step expiry.
water_script = """\
north
east
east
east
south
east
east
east
east
cast 4 fireball goblin_raiders
shoot 2 goblin_raiders
cast 4 magic_arrow goblin_raiders
east
east
east
east
north
north
east
cast 3 walk_on_water
east
west
north
south
north
south
north
south
north
south
north
south
north
south
east
"""
with tempfile.NamedTemporaryFile("w", suffix=".txt") as f:
    f.write(water_script)
    f.flush()
    out = run_play(42, f.name)

refusals = [l for l in out.splitlines() if "Vertigo River" in l and "Can't:" in l]
assert len(refusals) == 2, f"Expected river refusal before cast and after expiry, got {len(refusals)}: {refusals}"
assert "The party moves to [5, 2], facing east." in out, "Expected crossing onto river [5, 2] while Walk on Water active"
assert "Sir Roland is no longer Walk on Water." in out, "Expected Walk on Water condition expiry after 14 steps"
print("    verified Walk on Water spell river crossing and 14-step expiry refusal")
PY

echo "==> Validating eob-rules"
run_tales module validate modules/eob-rules

echo "==> Validating eob-art"
run_tales module validate modules/eob-art

echo "==> Validating eob-cover"
run_tales module validate modules/eob-cover

echo "==> Checking eob-cover module graph diagnostics"
run_tales module graph modules/eob-cover --json | python3 -c '
import json, sys
g = json.load(sys.stdin)
areas = len(g.get("areas", []))
events = len(g.get("events", []))
issues = g.get("issues", [])
print(f"Graph: {areas} areas, {events} events, {len(issues)} issues")
if issues:
    for d in issues:
        print("  ISSUE:", d)
    sys.exit(1)
'

check_golden "eob-sewers-puzzles" 42 "tests/eob-sewers-puzzles.txt" "modules/eob-cover"
check_golden "eob-sanctum-boss" 77 "tests/eob-sanctum-boss.txt" "modules/eob-cover"

echo "==> Verifying eob-cover memorized spell depletion/camp preparation and Detect Secrets gating"
python3 - "$TALES_PROJECT" <<'PY'
import subprocess, sys, tempfile

tales_project = sys.argv[1]

def run_play(seed: int, script: str) -> str:
    with tempfile.NamedTemporaryFile("w", suffix=".txt") as f:
        f.write(script)
        f.flush()
        r = subprocess.run(
            [
                "dotnet", "run", "--no-build", "--project", tales_project, "--",
                "play", "--campaign", "modules/eob-cover",
                "--seed", str(seed), "--combat-control", "auto",
                "--script", f.name,
            ],
            capture_output=True, text=True, check=True,
        )
        return r.stdout

# 1. Memorized spell copy depletion + replenishment via Make Camp (prepare: true).
prep_out = run_play(42, """\
cast 4 detect_secrets
cast 4 detect_secrets
act make_camp
cast 4 detect_secrets
""")
assert "has no prepared copy of Detect Secrets left." in prep_out, (
    f"Expected second cast before rest to fail due to spent prepared copy:\n{prep_out}"
)
cast_lines = [l for l in prep_out.splitlines() if "Vesper casts Detect Secrets" in l]
assert len(cast_lines) == 2, f"Expected 2 successful casts (initial + after camp), got {len(cast_lines)}:\n{prep_out}"
print("    verified memorized spell depletion refusal and Make Camp (prepare: true) replenishment")

# 2. Detect Secrets reveals the shimmering illusory masonry hint at [4, 1] east before crossing.
detect_out = run_play(42, """\
look
take heavy_stone
take throwing_dagger
east
south
west
interact
east
throw 1 heavy_stone north
north
east
east
inspect 4 0
cast 3 bless
cast 4 magic_missile kobold_pack
shoot 3 kobold_pack
tick 2
attack 1 kobold_pack
attack 2 sewer_slime_1
shoot 4 sewer_slime_1
tick 2
east
south
look
interact
cast 4 detect_secrets
look
interact
east
""")
before_part, after_part = detect_out.split("> cast 4 detect_secrets", 1)
assert "Sense Shimmering Masonry" not in before_part, "Hint should not appear before Detect Secrets"
assert "Can't: there is nothing to interact with" in before_part, f"Expected interact refusal before Detect Secrets:\n{before_part}"
assert "Here: Sense Shimmering Masonry (East)" in after_part, f"Expected look hint after Detect Secrets:\n{after_part}"
assert "illusion_sensed is now true." in after_part, f"Expected illusion_sensed flag after interacting:\n{after_part}"
assert "You pass straight through an illusory wall!" in after_part, "Expected passing through illusory wall"
print("    verified Detect Secrets reveals Sense Shimmering Masonry at [4, 1] east before crossing")
PY

echo "==> Validating darkpools-rules"
run_tales module validate modules/darkpools-rules

echo "==> Validating darkpools-art"
run_tales module validate modules/darkpools-art

echo "==> Validating darkpools-cover"
run_tales module validate modules/darkpools-cover

echo "==> Checking darkpools-cover module graph diagnostics"
run_tales module graph modules/darkpools-cover --json | python3 -c '
import json, sys
g = json.load(sys.stdin)
areas = len(g.get("areas", []))
events = len(g.get("events", []))
bad = [d for d in g.get("issues", []) if d.get("severity") in ("error", "warning")]
print(f"Graph: {areas} areas, {events} events, {len(bad)} errors/warnings")
if bad:
    for d in bad:
        print("  ISSUE:", d)
    sys.exit(1)
'

check_golden "darkpools-full-clear" 42 "tests/darkpools-full-clear.txt" "modules/darkpools-cover"
check_golden "darkpools-naive-wipe" 42 "tests/darkpools-naive-wipe.txt" "modules/darkpools-cover"

echo "==> Validating qfg-rules"
run_tales module validate modules/qfg-rules

echo "==> Validating qfg-art"
run_tales module validate modules/qfg-art

echo "==> Validating qfg-cover"
run_tales module validate modules/qfg-cover

echo "==> Checking qfg-cover module graph diagnostics"
run_tales module graph modules/qfg-cover --json | python3 -c '
import json, sys
g = json.load(sys.stdin)
areas = len(g.get("areas", []))
events = len(g.get("events", []))
bad = [d for d in g.get("issues", []) if d.get("severity") in ("error", "warning")]
print(f"Graph: {areas} areas, {events} events, {len(bad)} errors/warnings")
if bad:
    for d in bad:
        print("  ISSUE:", d)
    sys.exit(1)
'

check_golden "qfg-fighter" 7 "tests/qfg-fighter.txt" "modules/qfg-cover"
check_golden "qfg-mage" 7 "tests/qfg-mage.txt" "modules/qfg-cover"
check_golden "qfg-thief" 7 "tests/qfg-thief.txt" "modules/qfg-cover"

echo "==> Validating captive-rules"
run_tales module validate modules/captive-rules

echo "==> Validating captive-art"
run_tales module validate modules/captive-art

echo "==> Validating captive-cover"
run_tales module validate modules/captive-cover

echo "==> Checking captive-cover module graph diagnostics"
run_tales module graph modules/captive-cover --json | python3 -c '
import json, sys
g = json.load(sys.stdin)
areas = len(g.get("areas", []))
events = len(g.get("events", []))
bad = [d for d in g.get("issues", []) if d.get("severity") in ("error", "warning")]
print(f"Graph: {areas} areas, {events} events, {len(bad)} errors/warnings")
if bad:
    for d in bad:
        print("  ISSUE:", d)
    sys.exit(1)
'

check_golden "captive-tactical-run" 42 "tests/captive-tactical-run.txt" "modules/captive-cover"

echo "==> Verifying captive-cover tactics.may_move drive-lock during re-form and party.defeat ABCC respawn"
python3 - "$TALES_PROJECT" <<'PY'
import subprocess, sys, tempfile

tales_project = sys.argv[1]

def run_play(seed: int, script: str) -> str:
    with tempfile.NamedTemporaryFile("w", suffix=".txt") as f:
        f.write(script)
        f.flush()
        r = subprocess.run(
            [
                "dotnet", "run", "--no-build", "--project", tales_project, "--",
                "play", "--campaign", "modules/captive-cover",
                "--seed", str(seed), "--script", f.name,
            ],
            capture_output=True, text=True, check=True,
        )
        return r.stdout

# 1. tactics.may_move locks movement while re-forming formation
lock_out = run_play(42, """\
formation place Mend 1,0
formation execute
forward
wait 900ms
forward
wait 400ms
""")
assert "Chassis formation shift in progress — drive motors locked." in lock_out, f"Expected tactics.may_move lock during re-form:\n{lock_out}"
assert "The party moves to [1, 1], facing east." in lock_out, f"Expected step to succeed once re-form completes:\n{lock_out}"
print("    verified tactics.may_move locks movement during timed re-form and releases on completion")

# 2. party.defeat hook intercepts squad wipe and redeploys to Shuttle Airlock Bay
respawn_script = """\
forward
wait 400ms
forward
wait 400ms
interact
wait 50000ms
"""
respawn_out = run_play(42, respawn_script)
assert "ABCC EMERGENCY RECALL #1: Fresh droid chassis bay deployed at Shuttle Airlock Bay." in respawn_out, (
    f"Expected party.defeat ABCC redeploy message:\n{respawn_out[-1200:]}"
)
assert "The party is in Shuttle Airlock Bay at [0, 1], facing east." in respawn_out.split("ABCC EMERGENCY RECALL #1", 1)[1], (
    f"Expected respawn transfer back to Shuttle Airlock Bay:\n{respawn_out[-1200:]}"
)
assert "The adventure ends." not in respawn_out, "Respawn hook should prevent game-over end"
print("    verified party.defeat hook intercepts squad wipe and redeploys at airlock/bay")
PY

echo "==> All classic-tales checks passed."
