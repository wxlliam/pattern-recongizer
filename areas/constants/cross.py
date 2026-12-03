"""Prong 3: cross-match every term sequence of the zoo, look all of them up in the OEIS snapshot,
and write sequences.jsonl.   python areas/constants/cross.py data/zoo_2000.jsonl [--oeis]"""
import sys, json, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hunter.detect import match
from hunter.prior_art import oeis
import zoo

HERE = Path(__file__).resolve().parent
rows = [json.loads(l) for l in open(sys.argv[1])]
KIND = {"cf": "simple continued fraction partial quotients a(0); a(1), ...", "engel": "Engel expansion of the fractional part",
        "pierce": "Pierce expansion of the fractional part", "sylv": "Sylvester (greedy Egyptian) expansion of the fractional part",
        "altsylv": "alternating Sylvester expansion of the fractional part", "lueroth": "Lueroth expansion of the fractional part",
        "cantor": "Cantor product expansion of 1 + fractional part"}
seqs, desc, val = {}, {}, {}
for r in rows:
    if "error" in r:
        continue
    lo, hi = zoo.ZOO[r["name"]][1](80)
    val[r["name"]] = float(lo)
    for k, v in r["exp"].items():
        t = v[1:] if k == "cf" else v        # drop the integer part of the CF
        t = t[:60]
        if len(t) >= 8 and not match.is_boring(t):
            seqs[f"{k}:{r['name']}"] = t
            desc[f"{k}:{r['name']}"] = f"{KIND[k]} of {r['desc']}"
print("sequences", len(seqs))
# ---- equal clusters
cl = match.cluster_equal(seqs, min_terms=8)
out = []
for g in cl:
    kinds = {n.split(":", 1)[0] for n in g}
    vals = {round(val[n.split(":", 1)[1]] % 1, 9) for n in g}
    if len(kinds) > 1 or len(vals) > 1:
        out.append({"names": g, "kinds": sorted(kinds), "n_values": len(vals), "terms": [str(x) for x in seqs[g[0]][:12]]})
json.dump(out, open(HERE / "data" / "clusters.json", "w"), indent=0)
print("clusters with different kinds or different constants:", len(out), "of", len(cl))
hits = match.cross_match(seqs, min_terms=8, transforms=("id", "shift1", "shift2", "diff", "psum"))
json.dump([{**h, "surplus_bits": round(h["surplus_bits"], 1)} for h in hits], open(HERE / "data" / "cross_hits.json", "w"), indent=0)
print("cross_match hits:", len(hits))
# ---- sequences.jsonl (distinct)
seen = {}
with open(HERE / "sequences.jsonl", "w") as fh:
    for n, t in seqs.items():
        key = tuple(t)
        if key in seen:
            continue
        seen[key] = n
        fh.write(json.dumps({"name": "S7:" + n, "desc": desc[n], "offset": 1, "terms": t}) + "\n")
print("distinct sequences written:", len(seen))
if "--oeis" in sys.argv:
    res = {}
    for key, n in seen.items():
        r = oeis.lookup_local(list(key[:14]), candidate="S7-zoo", min_terms=7, note=n)
        if r["hits"]:
            res[n] = {"qid": r["qid"], "hits": [(a, nm[:100], v) for a, nm, v in r["hits"][:5]]}
    json.dump(res, open(HERE / "data" / "oeis_hits.json", "w"), indent=0)
    print("sequences with OEIS hits:", len(res))
