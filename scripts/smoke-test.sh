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
diags = g.get("issues", g.get("diagnostics", []))
print(f"Graph: {areas} areas, {events} events, {len(diags)} diagnostics")
if diags:
    for d in diags:
        print("  DIAG:", d)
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
print(f"Import: valid={r[\"valid\"]}, areas={r[\"graphAreas\"]}, events={r[\"graphEvents\"]}, graphDiags={len(r[\"graphDiagnostics\"])}, todos={len(r[\"todos\"])}")
assert r["valid"], r["validationDiagnostics"]
assert len(r["graphDiagnostics"]) == 0, r["graphDiagnostics"]
assert len(r["todos"]) >= 1, "Expected GPDL script TODO for Ember Ward"
'

check_golden "iron-citadel-smoke" 17 "tests/iron-citadel-smoke.txt" "$IMPORT_OUT/modules/iron-citadel" \
  --modules "$IMPORT_OUT/modules" --modules "$RUSTY_TALES_MODULES"

echo "==> All classic-tales checks passed."
