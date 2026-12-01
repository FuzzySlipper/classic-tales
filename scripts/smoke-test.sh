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

echo "==> Running deterministic smoke playtest (seed 42)"
run_tales play \
  --campaign modules/proving-cover \
  --seed 42 \
  --combat-control auto \
  --script tests/proving-grounds-smoke.txt \
  --fail-on-refusal

echo "==> All classic-tales checks passed."
