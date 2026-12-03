"""Detector helpers local to this area: 2-regularity rank test, eventually-linear etc."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import flint
from hunter.detect import recur

def kregular_rank(seq, k=2, levels=3):
    """Rank over Q of the k-kernel {a(k^e n + r)} for e <= levels-1 versus e <= levels (plus constants).
    Returns (rank_low, rank_high, L).  rank_low == rank_high (and small vs L) suggests k-regular."""
    L = len(seq) // k ** levels
    def rows(maxe):
        out = [[1] * L]
        for e in range(maxe + 1):
            for r in range(k ** e):
                out.append([seq[k ** e * n + r] for n in range(L)])
        return out
    def rank(rs):
        return flint.fmpz_mat(len(rs), L, [x for r in rs for x in r]).rank()
    return rank(rows(levels - 1)), rank(rows(levels)), L

def summarize(seq):
    tags = []
    p = recur.polynomial(seq[5:])
    if p: tags.append(f"poly{p['degree']}")
    else:
        c = recur.cfinite(seq[5:])
        if c: tags.append(f"cfin{c['order']}")
    if not tags:
        for k in (2, 3):
            lv = 4 if k == 2 else 2
            if len(seq) >= k ** lv * 12:
                a, b, L = kregular_rank(seq, k, lv)
                if a == b and a + 4 <= L: tags.append(f"{k}reg(rank{a},L{L})")
    return tags
