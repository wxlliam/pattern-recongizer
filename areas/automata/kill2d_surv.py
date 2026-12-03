"""Kill test: for which birth sets B is the evolution of B/S=empty from one cell identical to B/S=B?
Equivalent: in the B/S=empty run no live cell ever has a live-neighbour count in B.
Prints for each (lattice, B) the first step t at which a live cell has count in B (or 'none up to T'),
and the set of live-neighbour counts of live cells seen over the whole run."""
import sys, json
import numpy as np
from gen2d import NB, shift, subsets
T = int(sys.argv[1]) if len(sys.argv) > 1 else 400
only = sys.argv[2:]  # optional list like moore:16
def test(lat, B, T):
    W = 2*T + 7
    a = np.zeros((W, W), dtype=np.int8); c = W//2; a[c, c] = 1
    k = len(NB[lat]); bt = np.zeros(k+1, dtype=np.int8)
    for b in B: bt[b] = 1
    seen = set(); first = None
    for t in range(T):
        lo, hi = c-t-2, c+t+3
        v = a[lo:hi, lo:hi]
        s = sum(shift(v, di, dj) for di, dj in NB[lat])
        live = v == 1
        cnts = set(np.unique(s[live]).tolist()); seen |= cnts
        if first is None and cnts & set(B): first = t
        a[lo:hi, lo:hi] = np.where(live, 0, bt[s])
        if first is not None and t > first: break
    return first, sorted(seen)
if __name__ == "__main__":
    S = json.load(open("data/seq2d_130.json"))
    res = {}
    for lat, k in (("moore", 8), ("hex", 6)):
        for B in subsets(1, k):
            if 1 not in B: continue
            nm = "".join(map(str, B))
            if only and f"{lat}:{nm}" not in only: continue
            if S[f"{lat}.B{nm}.S"] != S[f"{lat}.B{nm}.S{nm}"] and not only: continue
            first, seen = test(lat, B, T)
            print(lat, "B" + nm, "first step with a live cell having count in B:", first if first is not None else f"none up to {T}", "counts seen:", seen, flush=True)
