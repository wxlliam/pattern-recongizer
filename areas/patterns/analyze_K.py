"""Parking functions (as words over {0..n-1}; w is a parking function iff its sorted version s has s_i <= i-1... i.e. s_i < i, 1-based)
avoiding singles/pairs of length-3 vincular patterns: reverse-symmetry classes, OEIS prescreen, cross-type matches."""
import sys, gzip
from pathlib import Path
from collections import defaultdict
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(HERE))
from hunter.prior_art import oeis
import analyze, record
raw = {}
for line in (HERE / "data" / "raw_K.txt").read_text().splitlines():
    name, t = line.split(": "); raw[name] = [int(x) for x in t.split(",")]
for f in sorted((HERE / "data").glob("ext_K*.txt")):
    for line in f.read_text().splitlines():
        name, t = line.split(": "); v = [int(x) for x in t.split(",")]
        if len(v) > len(raw[name]): raw[name] = v
def key(name):
    pats = [analyze.parse_pat(p) for p in name.split("|")[1].split(",")]
    a = tuple(sorted(analyze.fmt(p) for p in pats)); b = tuple(sorted(analyze.fmt(analyze.p_rev(p)) for p in pats))
    return min(a, b)
orb = defaultdict(list)
for n, s in raw.items(): orb[key(n)].append(n)
bad = sum(1 for m in orb.values() if len({tuple(raw[x][:8]) for x in m}) > 1)
reps = {m[0]: max((raw[x] for x in m), key=len) for m in orb.values()}
nb = {k: s for k, s in reps.items() if s[7] > 30 and len(set(s)) >= 6}
buckets = defaultdict(list)
for k, s in nb.items(): buckets[tuple(s[:8])].append(k)
print(f"K classes {len(raw)}, orbits {len(orb)}, orbit mismatches {bad}, non-boring {len(nb)}, distinct {len(buckets)}")
want = defaultdict(list)
for pre in buckets:
    for i in (0, 1):
        w = pre[i:i + 7]
        if len(set(w)) >= 5: want[",".join(map(str, w))].append(pre)
hit = defaultdict(list)
with gzip.open(ROOT / "cache" / "oeis" / "stripped.gz", "rt") as f:
    for line in f:
        if not line.startswith("A"): continue
        an, t = line.split(" ", 1); t = t.strip().strip(",").split(",")
        for st in range(0, 6):
            w = t[st:st + 7]
            if len(w) < 7: break
            kk = ",".join(w)
            if kk in want:
                for pre in want[kk]:
                    if an not in hit[pre]: hit[pre].append(an)
other = defaultdict(list)
for n, s in record.load_all().items():
    if n[0] != "K" and len(s) >= 8: other[tuple(s[:8])].append(n)
print("== OEIS prescreen hits")
for pre, mem in sorted(buckets.items()):
    if pre in hit:
        full = max((nb[m] for m in mem), key=len)
        print(mem[:4], full, "|", "; ".join(f"{a} {oeis.name(a)[:70]}" for a in hit[pre][:4]))
print("== cross-type (same 8 terms as a class of another object type)")
for pre, mem in sorted(buckets.items()):
    if pre in other: print(mem[:3], list(pre), "<->", other[pre][:5])
print("== multi-member K buckets without hit:", sum(1 for p, m in buckets.items() if len(m) > 1 and p not in hit))
