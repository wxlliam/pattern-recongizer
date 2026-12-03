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
            lv = (4 if len(seq) >= 192 else 3) if k == 2 else 2
            if len(seq) >= k ** lv * 12:
                a, b, L = kregular_rank(seq, k, lv)
                if a == b and a + 4 <= L: tags.append(f"{k}reg(rank{a},L{L})")
    return tags

def kregular_kill(seq, k=2, levels=3, L0=None):
    """Fit: every a(k^levels n + r) is a Q-combination of {1, a(k^e n + r'): e < levels}, using only the
    first L0 values of n (discovery); then test the same relations on all later n (holdout).
    Returns dict(ok, rank, L0, L, fail) ; fail = (r, n) of first failing holdout point."""
    L = len(seq) // k ** levels
    if L0 is None: L0 = L // 3
    basis = [[1] * L]
    for e in range(levels):
        for r in range(k ** e):
            basis.append([seq[k ** e * n + r] for n in range(L)])
    nb = len(basis)
    for r in range(k ** levels):
        tgt = [seq[k ** levels * n + r] for n in range(L)]
        M = flint.fmpz_mat(L0, nb + 1, [(basis[j][n] if j < nb else tgt[n]) for n in range(L0) for j in range(nb + 1)])
        X, nul = M.nullspace()
        vec = None
        for c in range(nul):
            if int(X[nb, c]) != 0:
                vec = [int(X[j, c]) for j in range(nb + 1)]; break
        if vec is None:
            return dict(ok=False, rank=None, L0=L0, L=L, fail=("no relation on discovery range", r))
        for n in range(L):
            if sum(vec[j] * basis[j][n] for j in range(nb)) + vec[nb] * tgt[n] != 0:
                return dict(ok=False, L0=L0, L=L, fail=(r, n))
    rk = flint.fmpz_mat(nb, L, [x for b in basis for x in b]).rank()
    return dict(ok=True, rank=rk, L0=L0, L=L, fail=None)
