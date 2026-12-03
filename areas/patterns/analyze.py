"""Cluster the census output, dedupe symmetric classes, look every distinct sequence up in the local OEIS snapshot."""
import sys, json, itertools, re
from pathlib import Path
from collections import defaultdict
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from hunter.detect import match, recur
from hunter.prior_art import oeis
D = Path(__file__).parent / "data"

def parse_pat(s):
    vals, adj, gap = [], [], False
    for ch in s:
        if ch == "-": gap = True; continue
        if vals: adj.append(not gap)
        vals.append(int(ch)); gap = False
    return tuple(vals), tuple(adj)
def norm(vals):
    srt = sorted(set(vals)); return tuple(srt.index(v) for v in vals)
def p_rev(p): return (norm(p[0][::-1]), p[1][::-1])
def p_comp(p):
    m = max(p[0]); return (norm(tuple(m - v for v in p[0])), p[1])
def p_inv(p):
    v = norm(p[0]); out = [0] * len(v)
    for i, x in enumerate(v): out[x] = i
    return (tuple(out), p[1])
def fmt(p):
    s = str(p[0][0])
    for v, a in zip(p[0][1:], p[1]): s += ("" if a else "-") + str(v)
    return s
INV_OK = {"all","cyc","der","invol","fix1","cyc2","sq","inv","totfix","totcyc","pow",
          "sq2","cube3","sq2cyc","sq2der","sq2cube3","cube3cyc"}
def canon(typ, pats, filt):
    """canonical representative of the symmetry orbit of a class (same counts for an obvious reason)"""
    ps = [ (norm(parse_pat(x)[0]), parse_pat(x)[1]) for x in pats.split(",") ]
    classical = all(not any(a) for _, a in ps)
    maps = [lambda p: p]
    if typ in "PQ":
        maps.append(lambda p: p_rev(p_comp(p)))
        if classical and filt in INV_OK:
            maps += [p_inv, lambda p: p_inv(p_rev(p_comp(p)))]
        if typ == "P" and filt == "all":
            maps += [p_rev, p_comp]
            if classical:
                maps += [lambda p: p_inv(p_rev(p)), lambda p: p_inv(p_comp(p))]
    elif typ == "C":
        maps += [p_rev, p_comp, lambda p: p_rev(p_comp(p))]
    best = min(tuple(sorted(fmt(m(p)) for p in ps)) for m in maps)
    return f"{typ}|{','.join(best)}|{filt}"

def load():
    seqs = {}
    for f in sorted(D.glob("raw_*.txt")) + sorted(D.glob("ext_*.txt")):
        for line in f.read_text().splitlines():
            name, t = line.split(": ")
            v = [int(x) for x in t.split(",")]
            if name in seqs: assert seqs[name] == v[:len(seqs[name])], name
            if len(v) > len(seqs.get(name, [])): seqs[name] = v
    return seqs

def main():
    seqs = load()
    orbit = defaultdict(list)
    for name in seqs:
        typ, pats, filt = name.split("|")
        orbit[canon(typ, pats, filt)].append(name)
    # sanity: members of one orbit must agree
    bad = 0
    for k, mem in orbit.items():
        if len({tuple(seqs[m]) for m in mem}) > 1:
            bad += 1; print("ORBIT MISMATCH", k, mem[:4], file=sys.stderr)
    reps = {k: seqs[sorted(mem)[0]] for k, mem in orbit.items()}
    nonboring = {k: s for k, s in reps.items() if not match.is_boring(s) and s[-1] > 30 and s[7] > 0}
    K = 8
    buckets = defaultdict(list)
    for k, s in nonboring.items():
        buckets[tuple(s[:K])].append(k)
    print(f"classes {len(seqs)}, orbits {len(orbit)}, orbit mismatches {bad}, non-boring {len(nonboring)}, distinct 8-prefixes {len(buckets)}", file=sys.stderr)
    # one-pass prescreen against the OEIS snapshot: 7-term windows of ours (start 0..2) vs theirs (start 0..6)
    import gzip
    want = defaultdict(list)
    longest_of = {}
    for pre, mem in buckets.items():
        longest = max((nonboring[m] for m in mem), key=len)
        longest_of[pre] = longest
        for i in range(0, 3):
            w = longest[i:i + 7]
            if len(w) == 7 and len(set(w)) >= 5 and w[-1] >= 30:
                want[",".join(map(str, w))].append(pre)
    hitmap = defaultdict(list)
    with gzip.open(ROOT / "cache" / "oeis" / "stripped.gz", "rt") as f:
        for line in f:
            if not line.startswith("A"): continue
            an, t = line.split(" ", 1)
            t = t.strip().strip(",").split(",")
            for st in range(0, 7):
                w = t[st:st + 7]
                if len(w) < 7: break
                key = ",".join(w)
                if key in want:
                    for pre in want[key]:
                        if an not in hitmap[pre]: hitmap[pre].append(an)
    out = []
    for pre, mem in buckets.items():
        longest = longest_of[pre]
        hits = []
        for an in hitmap.get(pre, [])[:8]:
            ot = oeis.terms(an)
            # verify agreement on the whole overlap for some alignment
            ok = False
            for i in range(0, 3):
                for st in range(0, 7):
                    a_, b_ = longest[i:], ot[st:]
                    k = min(len(a_), len(b_))
                    if k >= 7 and a_[:k] == b_[:k]: ok = True
            if ok: hits.append((an, oeis.name(an)))
        poly = recur.polynomial(longest, margin=3)
        cf = recur.cfinite(longest, margin=2)
        out.append({"prefix": list(pre), "longest": longest, "members": sorted(mem), "hits": hits,
                    "poly": bool(poly), "cfinite": (cf or {}).get("order") if cf else None,
                    "seqs": {m: nonboring[m] for m in mem}})
    json.dump(out, open(D / "clusters.json", "w"))
    print("written", len(out), file=sys.stderr)
if __name__ == "__main__":
    main()
