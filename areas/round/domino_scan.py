"""Prong A scan: domino tilings of one-parameter polygon families from a boundary-word grammar.

Region(n): rows y = 0..H-1, row y is the interval [L(y), R(y)].  L(0)=0, R(0)=w0(n)-1.
Left/right boundaries are words of blocks (step, count) with step in {-1,0,+1} and count in {1, n-1, n}:
L(y+1) = L(y) + step.  Left and right words must have the same total length (as a function of n).

    .venv/bin/python areas/round/domino_scan.py            # writes out/domino_scan.json
"""
import sys, json, itertools, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).parent))
from tilings import matchings
from detscan import lpf

COUNTS = {"1": lambda n: 1, "n-1": lambda n: n - 1, "n": lambda n: n}
CLEN = {"1": (0, 1), "n-1": (1, -1), "n": (1, 0)}
WIDTHS = {"1": lambda n: 1, "2": lambda n: 2, "n": lambda n: n, "n+1": lambda n: n + 1, "2n": lambda n: 2 * n}

def words(maxblocks=3):
    out = []
    for k in range(1, maxblocks + 1):
        for steps in itertools.product((-1, 0, 1), repeat=k):
            if any(steps[i] == steps[i + 1] for i in range(k - 1)): continue
            for cs in itertools.product(COUNTS, repeat=k):
                out.append(tuple(zip(steps, cs)))
    return out

def wlen(w):
    return (sum(CLEN[c][0] for _, c in w), sum(CLEN[c][1] for _, c in w))

def expand(w, n):
    s = []
    for st, c in w: s += [st] * COUNTS[c](n)
    return s

def region(lw, rw, w0, n):
    ls, rs = expand(lw, n), expand(rw, n)
    if len(ls) != len(rs): return None
    L, R = 0, WIDTHS[w0](n) - 1
    cells = set()
    y = 0
    while True:
        if R < L: return None
        for x in range(L, R + 1): cells.add((x, y))
        if y == len(ls): break
        L += ls[y]; R += rs[y]; y += 1
    return cells

def canon(cells):
    best = None
    for sx, sy, sw in itertools.product((1, -1), (1, -1), (0, 1)):
        pts = [((y, x) if sw else (x, y)) for x, y in cells]
        pts = [(sx * x, sy * y) for x, y in pts]
        mx = min(p[0] for p in pts); my = min(p[1] for p in pts)
        key = tuple(sorted((x - mx, y - my) for x, y in pts))
        if best is None or key < best: best = key
    return hash(best)

def balanced(cells):
    return sum(1 if (x + y) % 2 else -1 for x, y in cells) == 0

def symmetric(cells):
    """has a reflection symmetry (some axis/diagonal)?"""
    c = set(cells)
    xs = [p[0] for p in c]; ys = [p[1] for p in c]
    sx = min(xs) + max(xs); sy = min(ys) + max(ys)
    if all((sx - x, y) in c for x, y in c): return "V"
    if all((x, sy - y) in c for x, y in c): return "H"
    for d in set(y - x for x, y in c):
        if all((y - d, x + d) in c for x, y in c): return "D"
    for s in set(y + x for x, y in c):
        if all((s - y, s - x) in c for x, y in c): return "A"
    return ""

def main(maxblocks=3, NS=(2, 3, 4, 5, 6)):
    t0 = time.time()
    W = words(maxblocks)
    bylen = {}
    for w in W: bylen.setdefault(wlen(w), []).append(w)
    seen = set(); hits = []; screened = 0; nonzero = 0
    for ln, ws in bylen.items():
        for lw in ws:
            for rw in ws:
                for w0 in WIDTHS:
                    regs = [region(lw, rw, w0, n) for n in (3, 4)]
                    if any(r is None or not balanced(r) for r in regs): continue
                    key = (canon(regs[0]), canon(regs[1]))
                    if key in seen: continue
                    seen.add(key); screened += 1
                    vals = []
                    ok = True
                    for n in NS:
                        r = region(lw, rw, w0, n)
                        if r is None or not balanced(r): ok = False; break
                        m = matchings(r)
                        if m == 0: ok = False; break
                        vals.append(m)
                    if not ok: continue
                    nonzero += 1
                    if vals[-1].bit_length() < 24: continue
                    lps = [lpf(v, 100) for v in vals]
                    if all(l is not None and l <= 4 * n + 3 for l, n in zip(lps, NS)):
                        hits.append({"lw": lw, "rw": rw, "w0": w0, "vals": vals, "sym": symmetric(regs[1]), "lps": lps})
        print("len", ln, "words", len(ws), "screened", screened, "nonzero", nonzero, "hits", len(hits), "t", round(time.time() - t0), flush=True)
    out = Path(__file__).parent / "out"; out.mkdir(exist_ok=True)
    (out / f"domino_scan{maxblocks}.json").write_text(json.dumps({"screened": screened, "nonzero": nonzero, "hits": hits}))

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 3)
