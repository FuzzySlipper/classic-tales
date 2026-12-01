#!/usr/bin/env python3
"""
Convert Grid Cartographer floor layouts from davemoore22/sorcery (dat/maps.json)
into Rusty Tales ASCII AreaMap grids plus a landmark/feature report.

Coordinates:
- sorcery uses x in 0..19 (west -> east) and y in 0..19 (south -> north).
- Rusty Tales AreaMap uses x in 0..19 (west -> east) and y in 0..19 (north -> south),
  so tales_y = 19 - sorcery_y.

Native #11298 topology mapping:
- Toroidal wrap-around (`"wrap": true`) keeps open outer-perimeter edges open.
- One-way edges (Grid Cartographer codes 5/6/7 = exiting north/west; 8/9/10 = exiting
  south/east) emit native Rusty Tales directional edges (`^^`, `vv`, `<`, `>`).
- Secret walls/doors (4, 13, 29) emit `SS`/`S`; ordinary/locked doors (2, 3, 12, 33) emit `DD`/`D`.
- Darkness, anti-magic, and spinner coordinates are emitted for area `cells`.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

SORCERY_MAPS_URL = (
    "https://raw.githubusercontent.com/davemoore22/sorcery/main/dat/maps.json"
)

MARKER_NAMES = {
    1: "STAIRS_UP",
    2: "STAIRS_DOWN",
    4: "TELEPORT_FROM",
    5: "TELEPORT_TO",
    7: "PIT",
    10: "PORTAL",
    11: "SPINNER",
    21: "ELEVATOR",
    25: "MESSAGE",
    26: "LADDER_UP",
    27: "LADDER_DOWN",
    50: "CHUTE",
    108: "NOTICE",
}


def load_maps(source: str) -> dict:
    if source.startswith("http://") or source.startswith("https://"):
        with urllib.request.urlopen(source) as resp:
            return json.load(resp)
    return json.loads(Path(source).read_text(encoding="utf-8"))


def edge_code_to_tales(code: int, horizontal: bool) -> str:
    if code == 0:
        return "  " if horizontal else " "
    if code == 1:
        return "--" if horizontal else "|"
    if code in (2, 3, 12, 33):
        return "DD" if horizontal else "D"
    if code in (4, 13, 29):
        return "SS" if horizontal else "S"
    if code in (5, 6, 7):
        return "^^" if horizontal else "<"
    if code in (8, 9, 10):
        return "vv" if horizontal else ">"
    return "--" if horizontal else "|"


def convert_floor(floor: dict) -> dict:
    bounds = floor["tiles"]["bounds"]
    x0 = bounds["x0"]
    y0 = bounds["y0"]

    # Map (sorcery_x, sorcery_y) -> tile dict
    cells: dict[tuple[int, int], dict] = {}
    for row in floor["tiles"]["rows"]:
        sy = row["y"] + y0
        start = row["start"]
        for i, td in enumerate(row["tdata"]):
            sx = x0 + start + i
            cells[(sx, sy)] = td

    def get_b(sx: int, sy: int) -> int:
        return int(cells.get((sx, sy), {}).get("b", 0))

    def get_r(sx: int, sy: int) -> int:
        return int(cells.get((sx, sy), {}).get("r", 0))

    width = 20
    height = 20

    # Build ASCII AreaMap lines (2*height + 1 lines)
    lines: list[str] = []
    stats = {
        "darkness_cells": 0,
        "antimagic_cells": 0,
        "spinner_cells": 0,
        "rock_cells": 0,
        "one_way_edges": 0,
        "wrap_openings": 0,
        "secret_edges": 0,
        "locked_edges": [],
        "darkness": [],
        "antimagic": [],
        "spinners": [],
        "markers": [],
        "notes": [],
    }

    for ty in range(height):
        sy = 19 - ty
        # Top horizontal edge of row ty = south edge of (sx, sy + 1)
        h_parts = ["+"]
        for tx in range(width):
            raw = get_b(tx, sy + 1)
            if ty == 0 and raw != 1:
                stats["wrap_openings"] += 1
            if raw in (5, 6, 7, 8, 9, 10):
                stats["one_way_edges"] += 1
            if raw == 3:
                stats["locked_edges"].append({"at": [tx, ty], "facing": "north"})
            seg = edge_code_to_tales(raw, horizontal=True)
            if seg == "SS":
                stats["secret_edges"] += 1
            h_parts.append(seg + "+")
        lines.append("".join(h_parts))

        # Vertical edges of row ty
        v_parts = []
        for tx in range(width):
            raw_w = get_r(tx - 1, sy)
            if tx == 0 and raw_w != 1:
                stats["wrap_openings"] += 1
            if raw_w in (5, 6, 7, 8, 9, 10):
                stats["one_way_edges"] += 1
            if raw_w == 3:
                stats["locked_edges"].append({"at": [tx, ty], "facing": "west"})
            seg = edge_code_to_tales(raw_w, horizontal=False)
            if seg == "S":
                stats["secret_edges"] += 1
            v_parts.append(seg)
            v_parts.append("  ")
        # Far east boundary
        raw_e = get_r(width - 1, sy)
        if raw_e != 1:
            stats["wrap_openings"] += 1
        v_parts.append(edge_code_to_tales(raw_e, horizontal=False))
        lines.append("".join(v_parts))

        # Inspect cell metadata
        for tx in range(width):
            td = cells.get((tx, sy), {})
            if td.get("d") == "1":
                stats["darkness_cells"] += 1
                stats["darkness"].append([tx, ty])
            t_code = int(td.get("t", 0))
            if t_code == 34:
                stats["antimagic_cells"] += 1
                stats["antimagic"].append([tx, ty])
            elif t_code == 35:
                stats["rock_cells"] += 1
            m_code = int(td.get("m", 0))
            if m_code == 11:
                stats["spinner_cells"] += 1
                stats["spinners"].append([tx, ty])
            if m_code in MARKER_NAMES:
                stats["markers"].append(
                    {
                        "marker": MARKER_NAMES[m_code],
                        "sorcery": [tx, sy],
                        "tales": [tx, ty],
                    }
                )

    # Bottom border (ty = height - 1, sy = 0)
    b_parts = ["+"]
    for tx in range(width):
        raw = get_b(tx, 0)
        if raw != 1:
            stats["wrap_openings"] += 1
        b_parts.append(edge_code_to_tales(raw, horizontal=True) + "+")
    lines.append("".join(b_parts))

    for n in floor.get("notes", []):
        nx, ny = int(n["x"]), int(n["y"])
        if 0 <= nx < 20 and 0 <= ny < 20:
            stats["notes"].append(
                {
                    "sorcery": [nx, ny],
                    "tales": [nx, 19 - ny],
                    "data": n.get("__data", ""),
                }
            )

    return {"index": floor["index"], "map": lines, "stats": stats}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        default=SORCERY_MAPS_URL,
        help="Path or URL to davemoore22/sorcery dat/maps.json",
    )
    parser.add_argument(
        "--floors",
        nargs="+",
        type=int,
        default=[-1, -2],
        help="Floor indices to convert (default: -1 -2)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print structured JSON output",
    )
    args = parser.parse_args()

    data = load_maps(args.source)
    floors_by_idx = {f["index"]: f for f in data["regions"][0]["floors"]}

    results = []
    for idx in args.floors:
        if idx not in floors_by_idx:
            print(f"Floor {idx} not found", file=sys.stderr)
            return 1
        results.append(convert_floor(floors_by_idx[idx]))

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for res in results:
            print(f"=== Floor {res['index']} ===")
            for line in res["map"]:
                print(line)
            st = res["stats"]
            print(
                f"dark={st['darkness_cells']} antimagic={st['antimagic_cells']} "
                f"spinners={st['spinner_cells']} one_way={st['one_way_edges']} "
                f"secret={st['secret_edges']} wrap_open={st['wrap_openings']} "
                f"locked={len(st['locked_edges'])}"
            )
            print("Markers:")
            for m in st["markers"]:
                print(f"  {m['marker']:14s} sorcery={m['sorcery']} -> tales={m['tales']}")
            print("Notes:")
            for n in st["notes"]:
                print(f"  sorcery={n['sorcery']} -> tales={n['tales']} : {n['data']}")
            print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
