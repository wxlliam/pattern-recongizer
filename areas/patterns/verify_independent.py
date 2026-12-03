"""Independent re-count (pure Python, no code shared with census.c) of every class used by a survivor, n <= NMAX.
Run from the repo root:  .venv/bin/python areas/patterns/verify_independent.py [NMAX]
Compares with the stored census output (data/raw_*, ext_*, deep/*)."""
import sys, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1]))
import record, candidates, candidates3
NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 8
def parse(p):
    vals, adj, gap = [], [], False
    for ch in p:
        if ch == "-": gap = True; continue
        if vals: adj.append(not gap)
        vals.append(int(ch)); gap = False
    return vals, adj
def contains(w, pat):
    vals, adj = pat; n, k = len(w), len(vals)
    def ext(pos):
        t = len(pos)
        if t == k: return True
        cand = [pos[-1] + 1] if (t and adj[t - 1]) else range(pos[-1] + 1 if t else 0, n)
        for q in cand:
            if q >= n: continue
            if all(((w[pos[s]] > w[q]) - (w[pos[s]] < w[q])) == ((vals[s] > vals[t]) - (vals[s] < vals[t])) for s in range(t)):
                if ext(pos + [q]): return True
        return False
    return ext([])
def words(typ, n):
    if typ == "P":
        yield from itertools.permutations(range(1, n + 1)); return
    def rec(w, asc, mx):
        if len(w) == n: yield tuple(w); return
        i = len(w)
        hi = i if typ == "I" else (asc + 1 if typ == "A" else mx + 1)
        if i == 0: hi = 0
        for v in range(hi + 1):
            yield from rec(w + [v], asc + (1 if i and v > w[-1] else 0), max(mx, v))
    yield from rec([], 0, -1)
def weight(filt, w):
    if filt == "all": return 1
    n = len(w); fix = sum(1 for i, v in enumerate(w) if v == i + 1)
    if filt == "totfix": return fix
    if filt == "der": return int(fix == 0)
    if filt == "fix1": return int(fix == 1)
    if filt == "invol": return int(all(w[w[i] - 1] == i + 1 for i in range(n)))
    if filt == "cyc":
        j, c = 0, 0
        while True:
            j = w[j] - 1; c += 1
            if j == 0: break
        return int(c == n)
    return None
def main():
    seqs = record.load_all()
    names = []
    for c in candidates3.C if len(candidates3.C) > len(candidates.C) else candidates.C: pass
    allc = candidates.C + candidates3.C[len(candidates3.C) - 13:]
    for c in allc:
        if c["status"] != "survivor": continue
        for nm, _ in c.get("seqs", []):
            if nm not in names: names.append(nm)
    bad = 0; done = 0
    for nm in names:
        typ, pats, filt = nm.split("|")
        if typ not in "PIAR" or weight(filt, (1,)) is None:
            print("skip", nm); continue
        ps = [parse(p) for p in pats.split(",")]
        mine = []
        nmax = min(NMAX, 8 if typ in "PI" else NMAX)
        for n in range(1, nmax + 1):
            mine.append(sum(weight(filt, w) for w in words(typ, n) if not any(contains(w, p) for p in ps)))
        ref = seqs[nm][:nmax]
        ok = mine == ref; bad += not ok; done += 1
        print("ok  " if ok else "MISMATCH", nm, mine if not ok else mine[-3:], "" if ok else ref)
    print(f"{done} classes re-counted independently to n <= {NMAX}; mismatches: {bad}")
    sys.exit(1 if bad else 0)
main()
