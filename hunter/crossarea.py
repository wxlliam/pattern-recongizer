"""Cross-area pass: look for the same sequence turning up in two different hunting grounds.

Each area exports areas/<area>/sequences.jsonl with lines
    {"name": ..., "desc": ..., "offset": ..., "terms": [...]}
This module compares every sequence against every sequence from a DIFFERENT area,
directly and through the small transform menu, and reports hits with surplus bits
already corrected for the number of comparisons made.

    python -m hunter.crossarea [min_terms]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from .detect import match

ROOT = Path(__file__).resolve().parent.parent


def load() -> dict[str, dict]:
    seqs: dict[str, dict] = {}
    files = sorted((ROOT / "areas").glob("*/sequences.jsonl")) + sorted((ROOT / "areas").glob("*/*/sequences.jsonl"))
    for p in files:
        area = p.relative_to(ROOT / "areas").parts[0]
        for line in p.read_text().splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                d = json.loads(line)
                terms = [int(t) for t in d["terms"]]
            except (ValueError, KeyError, TypeError):
                continue
            seqs[f"{area}:{d['name']}"] = {"area": area, "desc": d.get("desc", ""), "terms": terms}
    return seqs


def run(min_terms: int = 10) -> list[dict]:
    seqs = load()
    terms = {k: v["terms"] for k, v in seqs.items()}
    hits = []
    n = len(terms)
    tried = max(n * (n - 1) // 2, 1)
    for group in match.cluster_equal(terms, min_terms=min_terms):
        areas = {seqs[g]["area"] for g in group}
        if len(areas) < 2:
            continue
        k = min(len(terms[g]) for g in group)
        hits.append({"type": "equal", "members": group, "terms": k, "areas": sorted(areas),
                     "surplus_bits": round(match.surplus_bits(terms[group[0]][2:k], 0, tried), 1)})
    for h in match.cross_match(terms, min_terms=min_terms):
        if seqs[h["a"]]["area"] != seqs[h["b"]]["area"]:
            h = dict(h, type="transform", surplus_bits=round(h["surplus_bits"], 1))
            hits.append(h)
    hits.sort(key=lambda h: -h["surplus_bits"])
    return hits


if __name__ == "__main__":
    mt = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    seqs = load()
    print(f"{len(seqs)} sequences from {len({v['area'] for v in seqs.values()})} areas")
    for h in run(mt):
        print(json.dumps(h))
