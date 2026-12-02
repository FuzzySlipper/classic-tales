#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TALES_PROJECT="${TALES_PROJECT:-$ROOT/../rusty-tales/src/RustyTales.Cli}"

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

echo "==> Checking module graph diagnostics"
run_tales module graph modules/proving-cover --json | python3 -c '
import json, sys
g = json.load(sys.stdin)
areas = len(g.get("areas", []))
events = len(g.get("events", []))
diags = g.get("diagnostics", [])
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
  local golden="tests/golden/${name}.golden.txt"
  local tmp
  tmp="$(mktemp)"
  trap 'rm -f "$tmp"' RETURN

  echo "==> Running deterministic playtest: ${name} (seed ${seed})"
  run_tales play \
    --campaign modules/proving-cover \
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

check_golden "proving-grounds-smoke" 42 "tests/proving-grounds-smoke.txt"
check_golden "proving-grounds-deep" 77 "tests/proving-grounds-deep.txt"

echo "==> All classic-tales checks passed."
