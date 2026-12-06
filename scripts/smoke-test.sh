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

echo "==> All classic-tales checks passed."
