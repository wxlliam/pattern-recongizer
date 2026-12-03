import json, re, sys
from pathlib import Path
from collections import defaultdict
D = Path(__file__).parent / "data"
cl = json.load(open(D / "clusters.json"))
def kind(m):
    t, p, f = m.split("|"); return t if t not in "PQ" else f"{t}:{f}"
def pats(m): return m.split("|")[1]
AV = re.compile(r"avoid|pattern", re.I)
def refine(c):
    """split a discovery cluster (equal on n<=8) into groups equal on the full common prefix"""
    groups = []
    for m in c["members"]:
        s = c["seqs"][m]
        for g in groups:
            if all(s[:min(len(s), len(c["seqs"][x]))] == c["seqs"][x][:min(len(s), len(c["seqs"][x]))] for x in g):
                g.append(m); break
        else: groups.append([m])
    return groups
def xkinds(g):
    """number of genuinely different (type, pattern set) sources, ignoring A|S = R|S same-set pairs"""
    ks = set()
    for m in g:
        k = kind(m)
        ks.add(k)
    return ks
if __name__ == "__main__":
    mode = sys.argv[1]
    ndisc = sum(len(c["members"]) > 1 for c in cl)
    nbroken = sum(len(refine(c)) > 1 for c in cl)
    print("discovery clusters with >1 member:", ndisc, " of which split on extension:", nbroken)
    rows = []
    for c in cl:
        for g in refine(c):
            L = max((c["seqs"][m] for m in g), key=len)
            rows.append((g, L, c))
    want = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
    for g, L, c in (rows if mode.startswith('kind') else []):
        ks = xkinds(g)
        if mode == "kinds" and not (ks & want and len(ks) > 1): continue
        if mode == "kindhit" and not (ks & want and c["hits"]): continue
        if mode == "kindany" and not (ks & want and (c["hits"] or len(ks) > 1)): continue
        print(L, "poly" if c["poly"] else "", f"cf{c['cfinite']}" if c["cfinite"] else "")
        bykind = defaultdict(list)
        for m in g: bykind[kind(m)].append(pats(m))
        for k, v in sorted(bykind.items()): print("    ", k, len(v), " ; ".join(v[:6]))
        for a, n in c["hits"][:3]: print("   >>", a, n[:100])

def tg(m):
    t = m[0]
    return {"I": "I", "A": "AR", "R": "AR", "C": "C", "P": "P", "Q": "P"}[t]
def cross(mode2="nohit"):
    rows = []
    for c in cl:
        for g in refine(c):
            L = max((c["seqs"][m] for m in g), key=len)
            tgs = {tg(m) for m in g}
            if len(tgs) < 2: continue
            rows.append((g, L, c))
    print("cross-type groups:", len(rows), "with hits:", sum(bool(r[2]["hits"]) for r in rows))
    for g, L, c in rows:
        if mode2 == "nohit" and c["hits"]: continue
        if mode2 == "hit" and not c["hits"]: continue
        if c["poly"] or (c["cfinite"] and c["cfinite"] <= 2): continue
        print(L, f"cf{c['cfinite']}" if c["cfinite"] else "")
        bykind = defaultdict(list)
        for m in g: bykind[kind(m)].append(pats(m))
        for k, v in sorted(bykind.items()): print("    ", k, len(v), " ; ".join(v[:7]))
        for a, n in c["hits"][:3]: print("   >>", a, n[:100])
if __name__ == "__main__" and sys.argv[1] in ("xnohit", "xhit"):
    cross(sys.argv[1][1:])
