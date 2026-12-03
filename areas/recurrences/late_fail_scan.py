"""Scan x(n)x(n-4) = x(n-2)(x(n-1)+x(n-3)) + c over small initial values for the latest first non-integer term."""
import sys, itertools, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from division import direct_first_fail
res = []
for c in range(-6, 13):
    for ic in itertools.product((1, 2, 3), repeat=4):
        f, x = direct_first_fail(4, lambda u, v, w, c=c: u * v + v * w + c, list(ic), 64, maxbits=1500000)
        res.append(dict(c=c, ic=ic, fail=f, n_terms=len(x), bits=x[-1].bit_length()))
json.dump(res, open(Path(__file__).parent / "data/late_fail_scan.json", "w"))
ints = [r for r in res if isinstance(r["fail"], int)]
ints.sort(key=lambda r: -r["fail"])
print("runs", len(res), "integral throughout:", sum(1 for r in res if r["fail"] is None))
for r in ints[:25]: print(r)
