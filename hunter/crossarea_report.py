"""Filter cross-area hits: drop matches between sequences that are trivial in themselves
(polynomial, or constant-coefficient recurrence of order <= 3), and group the rest by pair of areas.

    python -m hunter.crossarea_report [min_terms]
"""
import json
import sys
from collections import defaultdict

from . import crossarea
from .detect import recur


def trivial(terms):
    if recur.polynomial(terms, margin=3):
        return True
    cf = recur.cfinite(terms, margin=3)
    return bool(cf and cf["order"] <= 3)


def main(min_terms=12):
    seqs = crossarea.load()
    hits = crossarea.run(min_terms)
    groups = defaultdict(list)
    seen = set()
    for h in hits:
        names = h["members"] if h["type"] == "equal" else [h["a"], h["b"]]
        key = frozenset(names)
        if key in seen:
            continue
        seen.add(key)
        if any(trivial(seqs[n]["terms"]) for n in names):
            continue
        areas = tuple(sorted({seqs[n]["area"] for n in names}))
        groups[areas].append((h, names))
    print(f"{len(seqs)} sequences; {len(hits)} raw hits; {sum(len(v) for v in groups.values())} non-trivial distinct hits")
    for areas, hs in sorted(groups.items()):
        print(f"\n== {' x '.join(areas)}: {len(hs)} hits")
        for h, names in hs[:12]:
            print(f"  [{h['type']}{'/' + h.get('transform', '') if h['type'] != 'equal' else ''}, {h['terms']} terms, {h['surplus_bits']} bits]")
            for n in names[:4]:
                print(f"     {n}: {seqs[n]['desc'][:110]} :: {seqs[n]['terms'][:10]}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 12)
