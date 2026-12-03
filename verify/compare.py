"""Compare the primary and the independent evidence for every paper claim.

Each implementation writes JSON with a top-level "data" object. The two "data"
objects must be equal after normalising every integer to a decimal string.
Exit status 1 on any mismatch.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def norm(x):
    if isinstance(x, bool):
        return x
    if isinstance(x, int):
        return str(x)
    if isinstance(x, float):
        raise TypeError("floating point value in evidence")
    if isinstance(x, list):
        return [norm(v) for v in x]
    if isinstance(x, dict):
        return {str(k): norm(v) for k, v in sorted(x.items())}
    return x


def diff(a, b, path="data"):
    if type(a) is not type(b):
        return f"{path}: type {type(a).__name__} vs {type(b).__name__}"
    if isinstance(a, dict):
        if a.keys() != b.keys():
            return f"{path}: keys differ: only primary {sorted(a.keys() - b.keys())}, only independent {sorted(b.keys() - a.keys())}"
        for k in a:
            d = diff(a[k], b[k], f"{path}.{k}")
            if d:
                return d
    elif isinstance(a, list):
        if len(a) != len(b):
            return f"{path}: length {len(a)} vs {len(b)}"
        for i, (x, y) in enumerate(zip(a, b)):
            d = diff(x, y, f"{path}[{i}]")
            if d:
                return d
    elif a != b:
        return f"{path}: {str(a)[:60]} vs {str(b)[:60]}"
    return None


def leaves(x) -> int:
    if isinstance(x, dict):
        return sum(leaves(v) for v in x.values())
    if isinstance(x, list):
        return sum(leaves(v) for v in x)
    return 1


def main() -> int:
    claims = json.loads((ROOT / "paper" / "claims.json").read_text())
    bad = 0
    for cl in claims:
        p, q = ROOT / cl["evidence"], ROOT / cl["independent_evidence"]
        if not p.exists() or not q.exists():
            print(f"claim {cl['n']:02d}: MISSING evidence file")
            bad += 1
            continue
        a, b = norm(json.loads(p.read_text())["data"]), norm(json.loads(q.read_text())["data"])
        d = diff(a, b)
        count = leaves(a)
        if d:
            print(f"claim {cl['n']:02d}: MISMATCH  {d}")
            bad += 1
        else:
            print(f"claim {cl['n']:02d}: two implementations agree on {count} values  ({cl['title']})")
    # the graveyard (refuted guesses shown in the paper) is compared the same way
    p, q = ROOT / "evidence" / "graveyard.json", ROOT / "evidence" / "graveyard.independent.json"
    if p.exists() and q.exists():
        d = diff(norm(json.loads(p.read_text())["data"]), norm(json.loads(q.read_text())["data"]))
        print("graveyard: MISMATCH  " + d if d else "graveyard: two implementations agree on all twelve refuted guesses")
        bad += bool(d)
    else:
        print("graveyard: MISSING evidence file")
        bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
