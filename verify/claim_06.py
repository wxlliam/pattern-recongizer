"""Claim 6 (lemma): ascent sequences with no double ascent and no later letter strictly
inside an earlier ascent are counted by standard Young tableaux with at most five rows.
                                                   .venv/bin/python verify/claim_06.py [N]

An ascent sequence is a word w_1 ... w_n of non-negative integers with w_1 = 0 and
w_i <= 1 + (number of ascents among w_1 ... w_{i-1}); an ascent is a place where w_j < w_{j+1}.
Forbidden: (i) w_i < w_{i+1} < w_{i+2};  (ii) w_i < w_k < w_{i+1} for some k >= i+2.
The script lists these words for n = 1..N by depth-first search, counts them by number of
ascents, and separately counts standard Young tableaux with n cells and at most 5 rows by
adding one cell at a time to a shape.  Writes evidence/claim_06.json.
"""
import json
import sys
from math import comb
from pathlib import Path


def sequences(n: int, collect: bool = False):
    by_asc = [0] * (n // 2 + 2)
    words = []
    w = []
    gaps = []                 # open intervals (lo, hi) of earlier ascents: later letters must stay out

    def rec(asc: int, last_was_ascent: bool):
        if len(w) == n:
            by_asc[asc] += 1
            if collect:
                words.append("".join(map(str, w)))
            return
        prev = w[-1]
        for v in range(0, asc + 2):
            up = v > prev
            if up and last_was_ascent:
                continue                                    # (i): two ascents in a row
            if any(lo < v < hi for lo, hi in gaps):
                continue                                    # (ii)
            w.append(v)
            if up:
                gaps.append((prev, v))
            rec(asc + up, up)
            if up:
                gaps.pop()
            w.pop()

    w.append(0)
    rec(0, False)
    return by_asc, sorted(words)


def tableaux(N: int, rows: int = 5):
    """Number of standard Young tableaux with n cells and at most `rows` rows, n = 1..N,
    by growing shapes one cell at a time.  Also all tableaux with 4 cells, for the figure."""
    level = {(): 1}
    counts = []
    for n in range(1, N + 1):
        nxt = {}
        for shape, c in level.items():
            for i in range(min(len(shape) + 1, rows)):
                grown = list(shape) + ([0] if i == len(shape) else [])
                grown[i] += 1
                if i == 0 or grown[i] <= grown[i - 1]:
                    t = tuple(grown)
                    nxt[t] = nxt.get(t, 0) + c
        level = nxt
        counts.append(sum(level.values()))
    return counts


def tableaux_list(n: int):
    out = []

    def rec(rows_, k):
        if k > n:
            out.append("/".join("".join(map(str, r)) for r in rows_))
            return
        for i in range(len(rows_) + 1):
            if i == len(rows_):
                rows_.append([k])
                rec(rows_, k + 1)
                rows_.pop()
            elif i == 0 or len(rows_[i]) < len(rows_[i - 1]):
                rows_[i].append(k)
                rec(rows_, k + 1)
                rows_[i].pop()

    rec([], 1)
    return sorted(out)


def main(N: int = 15) -> None:
    cat = [comb(2 * k, k) // (k + 1) for k in range(N + 4)]
    counts, by_ascents, formula = [], [], []
    for n in range(1, N + 1):
        b, _ = sequences(n)
        kmax = n // 2
        counts.append(sum(b))
        by_ascents.append(b[:kmax + 1])
        formula.append([comb(n, 2 * k) * (cat[k] * cat[k + 2] - cat[k + 1] ** 2) for k in range(kmax + 1)])
    tab = tableaux(N)
    mism = sum(1 for x, y in zip(counts, tab) if x != y) + sum(1 for x, y in zip(by_ascents, formula) if x != y)
    data = {"N": N, "sequences": counts, "tableaux": tab, "by_ascents": by_ascents, "by_ascents_formula": formula,
            "mismatches": mism, "sequences_n4": sequences(4, True)[1], "tableaux_n4": tableaux_list(4)}
    out = Path(__file__).resolve().parent.parent / "evidence" / "claim_06.json"
    out.write_text(json.dumps({"claim": 6, "data": data}, sort_keys=True) + "\n")
    print(f"claim 6: n = 1..{N}: sequences {counts}")
    print(f"         tableaux  {tab}; {mism} mismatches")
    if mism:
        raise SystemExit("MISMATCH")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 15)
