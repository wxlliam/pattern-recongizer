"""Length-5 (and 6, selected) consecutive patterns inside Av(321): which give total fixed points == class size?"""
import sys
from itertools import permutations
sys.argv = [sys.argv[0], "1"]
import importlib.util, io, contextlib
spec = importlib.util.spec_from_file_location("sib", __file__.rsplit("/", 1)[0] + "/siblings.py")
sib = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(sib)
NMAX = 12
classes = {n: sib.av321(n) for n in range(1, NMAX + 1)}
fps = {n: [sum(1 for i, v in enumerate(p) if v == i + 1) for p in classes[n]] for n in classes}
pats = [q for q in permutations(range(1, 6)) if not sib.contains_classical(q, (3, 2, 1))] + [(1,3,4,5,6,2), (4,1,2,3,5,6), (5,1,2,3,4,6), (1,2,4,5,6,3)]
eqs = []
for pat in pats:
    has = sib.matcher(pat); ok = True; first = None
    for n in range(1, NMAX + 1):
        c = f = 0
        for p, k in zip(classes[n], fps[n]):
            if not has(p): c += 1; f += k
        if c != f: ok = False; first = (n, c, f); break
    if ok: eqs.append(pat)
    print("".join(map(str, pat)), "EQUAL n<=%d" % NMAX if ok else "fails at n=%d (count %d, fixed %d)" % first, flush=True)
print("equal:", ["".join(map(str, p)) for p in eqs])
