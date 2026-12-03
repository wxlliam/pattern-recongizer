import sys, json; sys.path.insert(0,'.'); sys.path.insert(0,'areas/automata')
from collections import defaultdict
from hunter.detect import match, recur
from hunter.prior_art import oeis
from common import *
COLS = ["goe","cyc","ncycles","ndistinct","longest","maxtrans","seedtrans","seedperiod","fixed"]
def load():
    D = defaultdict(dict)
    for fn in ("ring_22.txt","ring_ext.txt"):
        try:
            for line in open("areas/automata/data/"+fn):
                v = list(map(int, line.split()))
                D[v[0]][v[1]] = v[2:]
        except FileNotFoundError: pass
    S = {}
    for r, d in D.items():
        ns = sorted(d)
        # keep contiguous prefix
        ns = [n for i, n in enumerate(ns) if n == 3 + i]
        for j, c in enumerate(COLS):
            S[f"ring{r}.{c}"] = [d[n][j] for n in ns]
    return S
if __name__ == "__main__":
    S = load()
    do_lookup = "--lookup" in sys.argv
    distinct = defaultdict(list)
    for k, s in S.items():
        distinct[tuple(s[:20])].append(k)
    print(len(S), "seqs", len(distinct), "distinct on n=3..22")
    for s, ks in distinct.items():
        full = S[ks[0]]
        if match.is_boring(list(s)): 
            continue
        tags = []
        p = recur.polynomial(full, margin=4)
        c = recur.cfinite(full, margin=4)
        if p: tags.append(f"poly{p['degree']}")
        elif c: tags.append(f"cfin{c['order']}")
        hits = oeis.lookup_local(full[:22], candidate="S6-scan", note=ks[0])['hits'] if do_lookup else []
        print(ks[0], tags, [h[0]+":"+h[2] for h in hits[:4]], full)
        if len(ks) > 1: print("    same:", ks[1:])
