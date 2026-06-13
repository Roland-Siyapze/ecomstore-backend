#!/usr/bin/env python3
"""Fix corrupted Saleor base64 IDs in flashshop product CSVs.

Usage:
    python3 tools/fix-csv-ids.py input.csv [output.csv]

If output.csv is omitted, writes to input.csv.fixed.csv next to the input.
"""
import sys
from pathlib import Path

# Map of corrupted IDs found in the CSV -> real Saleor IDs.
CATEGORY_FIXES = {
    "Q2FOZWdvenkENjE=": "Q2F0ZWdvcnk6NjE=",  # Telephones & Tablettes
    "Q2FOZWdvenkENjU=": "Q2F0ZWdvcnk6NjU=",  # Montres Homme
    "Q2FeZWdvenkENjY=": "Q2F0ZWdvcnk6NjY=",  # Montres Femme
    "Q2FeZWdvenk6NzE=": "Q2F0ZWdvcnk6NzE=",  # Bijoux Homme
    "Q2FeZWdvenk6NZA=": "Q2F0ZWdvcnk6NzA=",  # Bijoux Femme
    "Q2FOZWdvenkENTg=": "Q2F0ZWdvcnk6NTg=",  # Parfums & Mode
    "Q2FOZWdvenkENjI=": "Q2F0ZWdvcnk6NjI=",  # Electronique
}

PRODUCT_TYPE_FIXES = {
    "UHOVZHVjgFRScGUGMjU=": "UHJvZHVjdFR5cGU6MjU=",  # Montres
    "UHJvZHVjdFRScGUGMjc=": "UHJvZHVjdFR5cGU6Mjc=",  # Parfums / Bijoux
    "UHJvZHVjdFRScGUGMzI=": "UHJvZHVjdFR5cGU6MzI=",  # Telephones
    "UHJvZHVjdFRScGUGMzM=": "UHJvZHVjdFR5cGU6MzM=",  # Tablettes
    "UHJvZHVjdFRScGUGMzU=": "UHJvZHVjdFR5cGU6MzU=",  # Electronique
}

ALL_FIXES = {**CATEGORY_FIXES, **PRODUCT_TYPE_FIXES}


def fix(text: str) -> tuple[str, dict[str, int]]:
    counts: dict[str, int] = {}
    for bad, good in ALL_FIXES.items():
        n = text.count(bad)
        if n:
            text = text.replace(bad, good)
            counts[bad] = n
    return text, counts


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2

    in_path = Path(sys.argv[1])
    if not in_path.is_file():
        print(f"error: file not found: {in_path}", file=sys.stderr)
        return 1

    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else in_path.with_suffix(".fixed.csv")

    original = in_path.read_text(encoding="utf-8")
    fixed, counts = fix(original)
    out_path.write_text(fixed, encoding="utf-8")

    total = sum(counts.values())
    print(f"Wrote {out_path} ({total} substitution(s))")
    for bad, n in sorted(counts.items(), key=lambda kv: -kv[1]):
        print(f"  {n:>4}  {bad}  ->  {ALL_FIXES[bad]}")

    unfixed_cats = [v for v in extract_column(fixed, "category_id") if v not in CATEGORY_FIXES.values()]
    unfixed_types = [v for v in extract_column(fixed, "product_type_id") if v not in PRODUCT_TYPE_FIXES.values()]
    if unfixed_cats:
        print(f"\nwarning: {len(unfixed_cats)} row(s) still have an unknown category_id", file=sys.stderr)
        for v in sorted(set(unfixed_cats)):
            print(f"  {v}", file=sys.stderr)
    if unfixed_types:
        print(f"\nwarning: {len(unfixed_types)} row(s) still have an unknown product_type_id", file=sys.stderr)
        for v in sorted(set(unfixed_types)):
            print(f"  {v}", file=sys.stderr)

    return 0


def extract_column(csv_text: str, name: str) -> list[str]:
    lines = csv_text.splitlines()
    if not lines:
        return []
    header = [c.strip() for c in lines[0].split(",")]
    if name not in header:
        return []
    idx = header.index(name)
    out: list[str] = []
    for line in lines[1:]:
        if not line.strip():
            continue
        cells = line.split(",")
        if idx < len(cells):
            out.append(cells[idx].strip())
    return out


if __name__ == "__main__":
    raise SystemExit(main())
