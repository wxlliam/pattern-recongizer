"""Write areas/patterns/sequences.jsonl: every distinct non-boring sequence of the census (one line each)."""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1]))
import record
from triage import cl, refine
TYPES = {"I": "inversion sequences of length n (0<=e_i<i)", "A": "ascent sequences of length n", "R": "restricted growth functions (set partitions) of length n",
         "C": "Cayley permutations of length n"}
FILT = {"all": "number of permutations of [n] avoiding S", "cyc": "number of n-cycles (one-line notation) avoiding S", "der": "number of derangements avoiding S",
        "invol": "number of involutions avoiding S", "fix1": "number of permutations avoiding S with exactly one fixed point",
        "cyc2": "number of permutations avoiding S with exactly two cycles", "sq": "number of sigma with sigma and sigma^2 both avoiding S",
        "inv": "number of sigma with sigma and sigma^-1 both avoiding S", "totfix": "total number of fixed points over permutations avoiding S",
        "totcyc": "total number of cycles over permutations avoiding S", "totdes": "total number of descents over permutations avoiding S",
        "pow": "number of sigma all of whose powers sigma^k (k>=1) avoid S", "sq2": "number of permutations sigma of [n] with sigma^2 avoiding S",
        "cube3": "number of permutations sigma of [n] with sigma^3 avoiding S", "sq2cyc": "number of n-cycles sigma with sigma^2 avoiding S",
        "sq2der": "number of derangements sigma with sigma^2 avoiding S", "sq2cube3": "number of sigma with sigma^2 and sigma^3 avoiding S",
        "cube3cyc": "number of n-cycles sigma with sigma^3 avoiding S"}
def desc(name):
    t, p, f = name.split("|")
    S = "{" + ", ".join(p.split(",")) + "}"
    tail = " (vincular patterns, letters 0-based, dash = letters need not be adjacent)"
    if t in TYPES: return f"number of {TYPES[t]} avoiding S = {S}" + tail
    return FILT[f] + f", S = {S}" + tail
seqs = record.load_all()
bykey = {}
for k, v in seqs.items():
    kk = record.norm_key(k)
    if len(v) > len(bykey.get(kk, [])): bykey[kk] = v
n = 0
with open(HERE / "sequences.jsonl", "w") as f:
    for c in cl:
        for g in refine(c):
            best = max((c["seqs"][m] for m in g), key=len)
            for m in g:
                v = bykey.get(record.norm_key(m), [])
                if len(v) > len(best) and v[:len(best)] == best: best = v
            name = sorted(g, key=lambda m: (len(m), m))[0]
            f.write(json.dumps({"name": "S3:" + name, "desc": desc(name) + (f"; same terms for {len(g)-1} other census classes" if len(g) > 1 else ""),
                                "offset": 1, "terms": best[:60]}) + "\n")
            n += 1
print("sequences written:", n)
# ---- parking functions (separate small census, not in clusters.json)
from collections import defaultdict
kb = defaultdict(list)
for k, v in seqs.items():
    if k.startswith("K|") and len(v) >= 8 and v[7] > 30 and len(set(v)) >= 6: kb[tuple(v[:8])].append(k)
with open(HERE / "sequences.jsonl", "a") as f:
    for pre, g in sorted(kb.items()):
        best = max((seqs[m] for m in g), key=len)
        name = sorted(g, key=lambda m: (len(m), m))[0]
        S = "{" + ", ".join(name.split("|")[1].split(",")) + "}"
        f.write(json.dumps({"name": "S3:" + name, "desc": f"number of parking functions of length n (words over 0..n-1 whose i-th smallest letter is < i) avoiding S = {S} (vincular patterns, letters 0-based, dash = letters need not be adjacent)" + (f"; same terms for {len(g)-1} other census classes" if len(g) > 1 else ""), "offset": 1, "terms": best[:60]}) + "\n")
        n += 1
print("with parking functions:", n)
