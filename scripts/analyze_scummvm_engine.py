#!/usr/bin/env python3
"""
Reusable source-level analyzer for ScummVM game engines (`engines/<engine>` and
optional `devtools/create_*`).

Given a ScummVM engine path (e.g. `mm/xeen`, `kyra`, `dm`, `sci`, `ultima`),
optionally fetches a lightweight sparse checkout from github.com/scummvm/scummvm
into a local cache directory (never modifying this repo) and extracts:
  - Subsystem file overview (maps, scripts, combat, spells, items, actors)
  - Categorized C++ enums (opcodes, map/wall flags, spells, conditions, stats, items)
  - Key data structs/classes and their fields
  - Optional summary diff hints against Rusty Tales (`tales schema`)

Usage:
  python3 scripts/analyze_scummvm_engine.py mm/xeen
  python3 scripts/analyze_scummvm_engine.py kyra --devtools create_kyradat --format json
  python3 scripts/analyze_scummvm_engine.py dm --scummvm-dir /tmp/scummvm-sparse
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

DEFAULT_CACHE = "/tmp/scummvm-sparse-cache"
SCUMMVM_REPO = "https://github.com/scummvm/scummvm.git"

# Heuristic buckets for categorizing C++ enums into CRPG domain lanes
ENUM_CATEGORIES: list[tuple[str, re.Pattern[str]]] = [
    ("Script Opcodes & Events", re.compile(r"opcode|script|cmd|command|event|action|trigger|actuator|verb", re.I)),
    ("Map, Walls & Surfaces", re.compile(r"wall|surface|cell|tile|map|dir|facing|door|floor|sky|outdoor|indoor|ground|side|flag", re.I)),
    ("Combat & Monsters", re.compile(r"combat|attack|monster|enemy|damage|projectile|range|hit|miss|target|ai", re.I)),
    ("Spells & Magic", re.compile(r"spell|magic|rune|syllable|school|cast|element|resist", re.I)),
    ("Conditions & Status", re.compile(r"condition|status|ailment|effect|buff|curse|poison|disease", re.I)),
    ("Classes, Races & Stats", re.compile(r"class|race|skill|stat|attrib|char|guild|align|sex|gender|award", re.I)),
    ("Items & Equipment", re.compile(r"item|weapon|armou?r|equip|slot|material|bonus|prefix|suffix|accessory|misc|inv", re.I)),
]

SUBSYSTEM_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Maps & World", re.compile(r"map|maze|world|level|dungeon|outdoor|indoor|surface|wall", re.I)),
    ("Scripts & Events", re.compile(r"script|event|dialog|talk|trigger|actuator|usecode", re.I)),
    ("Combat & Monsters", re.compile(r"combat|battle|monster|fight|projectile|missile", re.I)),
    ("Spells & Magic", re.compile(r"spell|magic|cast|rune", re.I)),
    ("Party, Stats & Items", re.compile(r"party|char|item|inv|equip|shop|guild|tavern|temple|train|bank|inn", re.I)),
]

ENUM_RE = re.compile(
    r"\benum(?:\s+class)?\s+([A-Za-z_][A-Za-z0-9_]*)?\s*(?::\s*[A-Za-z0-9_:\s]+)?\{([^}]*)\}",
    re.S,
)
STRUCT_RE = re.compile(
    r"\b(?:struct|class)\s+([A-Za-z_][A-Za-z0-9_]*)\s*(?::[^{;]+)?\{([^}]*)\}",
    re.S,
)
COMMENT_BLOCK_RE = re.compile(r"/\*.*?\*/", re.S)
COMMENT_LINE_RE = re.compile(r"//[^\n]*")


def ensure_sparse_checkout(cache_dir: Path, engine_subpath: str, devtools: list[str]) -> Path:
    engine_rel = f"engines/{engine_subpath.strip('/')}"
    want_paths = [engine_rel] + [f"devtools/{d.strip('/')}" for d in devtools]

    if not (cache_dir / ".git").exists():
        cache_dir.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse", SCUMMVM_REPO, str(cache_dir)],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    subprocess.run(
        ["git", "-C", str(cache_dir), "sparse-checkout", "add", *want_paths],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return cache_dir


def strip_comments(text: str) -> str:
    text = COMMENT_BLOCK_RE.sub("", text)
    text = COMMENT_LINE_RE.sub("", text)
    return text


def parse_enum_values(body: str) -> list[str]:
    clean = strip_comments(body)
    values: list[str] = []
    for raw in clean.split(","):
        entry = raw.strip()
        if not entry or entry.startswith("#"):
            continue
        name = entry.split("=")[0].strip()
        # Filter preprocessor leftovers
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", name):
            values.append(name)
    return values


def categorize_enum(name: str, rel_file: str, values: list[str]) -> str:
    sample = f"{name} {rel_file} " + " ".join(values[:12])
    for cat, pat in ENUM_CATEGORIES:
        if pat.search(sample):
            return cat
    return "Other"


def extract_struct_fields(body: str) -> list[str]:
    clean = strip_comments(body)
    fields: list[str] = []
    for line in clean.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "(" in s or s.endswith(":") or s.startswith("friend") or s.startswith("typedef") or s.startswith("using"):
            continue
        if s.endswith(";"):
            fields.append(re.sub(r"\s+", " ", s[:-1]).strip())
    return fields


def analyze_directory(root: Path, engine_subpath: str, devtools: list[str], include_ui: bool = False) -> dict:
    engine_dir = root / "engines" / engine_subpath.strip("/")
    if not engine_dir.exists():
        raise FileNotFoundError(f"Engine directory not found: {engine_dir}")

    scan_dirs: list[Path] = [engine_dir]
    for d in devtools:
        dd = root / "devtools" / d.strip("/")
        if dd.exists():
            scan_dirs.append(dd)

    files: list[Path] = []
    for d in scan_dirs:
        for p in sorted(d.rglob("*")):
            if p.is_file() and p.suffix in {".h", ".hpp", ".cpp", ".c"}:
                files.append(p)

    subsystems: dict[str, list[str]] = defaultdict(list)
    enums_by_cat: dict[str, list[dict]] = defaultdict(list)
    structs: list[dict] = []

    for f in files:
        rel = str(f.relative_to(root))
        for sub_name, pat in SUBSYSTEM_PATTERNS:
            if pat.search(f.name):
                subsystems[sub_name].append(rel)

        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue

        # Parse enums
        for m in ENUM_RE.finditer(text):
            ename = m.group(1) or f"<anon@{f.stem}>"
            if not include_ui and re.search(r"TTSTextIndex|ButtonIndex", ename):
                continue
            vals = parse_enum_values(m.group(2))
            if len(vals) < 3:
                continue
            cat = categorize_enum(ename, rel, vals)
            enums_by_cat[cat].append({
                "name": ename,
                "file": rel,
                "count": len(vals),
                "values": vals,
            })

        # Parse data structs in headers only (keeps output focused on schemas, not helpers)
        if f.suffix in {".h", ".hpp"}:
            for m in STRUCT_RE.finditer(text):
                sname = m.group(1)
                fields = extract_struct_fields(m.group(2))
                if len(fields) >= 4:
                    structs.append({
                        "name": sname,
                        "file": rel,
                        "field_count": len(fields),
                        "fields": fields[:24],
                    })

    # Sort enums by count descending inside each category
    for cat in enums_by_cat:
        enums_by_cat[cat].sort(key=lambda e: (-e["count"], e["name"]))

    structs.sort(key=lambda s: (-s["field_count"], s["name"]))

    return {
        "engine": engine_subpath,
        "devtools": devtools,
        "file_count": len(files),
        "subsystems": {k: sorted(v) for k, v in subsystems.items()},
        "enums": dict(enums_by_cat),
        "top_structs": structs[:40],
    }


def format_markdown(report: dict, max_enum_vals: int = 30) -> str:
    lines: list[str] = []
    lines.append(f"# ScummVM Engine Analysis: `{report['engine']}`")
    lines.append("")
    lines.append(f"- **Scanned C/C++ files:** {report['file_count']}")
    if report["devtools"]:
        lines.append(f"- **Included devtools:** {', '.join(report['devtools'])}")
    lines.append("")

    lines.append("## Subsystems")
    for sub, flist in report["subsystems"].items():
        preview = ", ".join(f"`{Path(x).name}`" for x in flist[:14])
        extra = f" (+{len(flist) - 14} more)" if len(flist) > 14 else ""
        lines.append(f"- **{sub} ({len(flist)}):** {preview}{extra}")
    lines.append("")

    lines.append("## Key Enumerations by CRPG Domain")
    for cat, _ in ENUM_CATEGORIES + [("Other", re.compile(""))]:
        items = report["enums"].get(cat, [])
        if not items:
            continue
        lines.append(f"### {cat} ({len(items)} enums)")
        for e in items[:12]:
            vals = e["values"][:max_enum_vals]
            more = f", ... (+{e['count'] - len(vals)} more)" if e["count"] > len(vals) else ""
            lines.append(f"- **`{e['name']}`** ({e['count']} values, `{e['file']}`): " + ", ".join(f"`{v}`" for v in vals) + more)
        lines.append("")

    lines.append("## Top Header Data Structs / Classes")
    for s in report["top_structs"][:20]:
        fprev = "; ".join(s["fields"][:8])
        more = f" (+{s['field_count'] - 8} more)" if s["field_count"] > 8 else ""
        lines.append(f"- **`{s['name']}`** ({s['field_count']} fields, `{s['file']}`): `{fprev}`{more}")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Analyze a ScummVM engine's C++ source for Rusty Tales cover planning.")
    ap.add_argument("engine", help="Engine subpath under scummvm/engines/ (e.g. mm/xeen, kyra, dm, sci, ultima)")
    ap.add_argument("--devtools", nargs="*", default=[], help="Optional devtools subdirectories (e.g. create_mm create_kyradat)")
    ap.add_argument("--scummvm-dir", default=DEFAULT_CACHE, help=f"Path to ScummVM checkout/cache (default: {DEFAULT_CACHE})")
    ap.add_argument("--no-fetch", action="store_true", help="Do not clone/sparse-checkout from GitHub; use existing --scummvm-dir")
    ap.add_argument("--format", choices=["md", "json"], default="md", help="Output format")
    ap.add_argument("--max-vals", type=int, default=30, help="Max enum values printed per enum in Markdown")
    ap.add_argument("--include-ui", action="store_true", help="Include UI button/TTS index enums")
    ap.add_argument("--out", help="Optional output file path")
    args = ap.parse_args()

    cache_path = Path(args.scummvm_dir)
    if not args.no_fetch:
        ensure_sparse_checkout(cache_path, args.engine, args.devtools)

    report = analyze_directory(cache_path, args.engine, args.devtools, include_ui=args.include_ui)
    output = json.dumps(report, indent=2) if args.format == "json" else format_markdown(report, args.max_vals)

    if args.out:
        Path(args.out).write_text(output, encoding="utf-8")
        print(f"Wrote {args.out} ({len(output)} bytes)", file=sys.stderr)
    else:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
