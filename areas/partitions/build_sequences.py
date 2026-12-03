"""Builds areas/partitions/sequences.jsonl for the cross-area matching pass.
Usage (repo root): .venv/bin/python areas/partitions/build_sequences.py [scratch_dir_with_seqs_*.jsonl]"""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import gapdp
from hunter.detect import match

DEFN = {"G1": "distinct parts; forbidden differences to the next part listed per residue of the smaller part mod m (X = residue banned); grid.py g1",
        "G2": "multiplicities <= 2 with window-3 sum bounds per residue (and adjacency atoms); grid.py g2/g2b",
        "G3": "multiplicities <= 3 with weighted bounds on adjacent multiplicities and parity atoms; grid.py g3",
        "G4": "two-coloured distinct parts with forbidden coloured differences 1 and 2; grid.py g4",
        "C": "all sizes i..i+w-1 multiplicity windows restricted to the allowed-window set T (bitmask per residue of the window start mod m), multiplicities <= K; census.py",
        "G6": "gap to the next part >= g[position mod p][part mod m], counted from the smallest (S) or largest (L) part, smallest part >= s; g6.py",
        "G7": "consecutive parts x <= y satisfy y - x >= D[x mod m][y mod m] (repeats allowed iff D[r][r] = 0), smallest part >= s; g7.py"}
def desc(name, extra=""):
    key = re.match(r"[A-Z]+\d?", name).group(0)
    key = "C" if key.startswith("C") else key[:2]
    return f"number of partitions of n obeying rule {name}: {DEFN.get(key, 'see areas/partitions')}{extra}"
out, seen = [], set()
def put(name, d, terms, offset=0):
    t = [int(x) for x in terms[:60]]
    key = tuple(t[:31])
    if key in seen or match.is_boring(t):
        return
    seen.add(key); out.append({"name": name, "desc": d, "offset": offset, "terms": t})
# 1. families
for m in range(3, 6):
    for k in range(2, 4):
        D = [[(b - a) % (m * k) if a != b else 0 for b in range(m)] for a in range(m)]
        put(f"S1:GEN(m={m},k={k})", f"partitions of n in which a descent of the residue mod {m} between consecutive distinct parts forces a gap > {m*(k-1)}; conjecturally = partitions into parts = 0 mod {m} or = 1..{m-1} mod {m*k} (ledger S1-0001)", gapdp.count(D, m, 60))
for m in range(2, 6):
    for K in range(1, 4):
        if (m, K) == (2, 1): continue
        D = [[(m * K - 1) * a + b for b in range(m)] for a in range(m)]
        put(f"S1:LIN(m={m},K={K})", f"partitions of n with consecutive parts x<=y satisfying y-x >= {m*K-1}*(x mod {m}) + (y mod {m}); conjecturally = partitions into multiples of {m} and parts = 1 mod {m*K} used at most {m-1} times (ledger S1-0002)", gapdp.count(D, m, 60))
for k in range(2, 6):
    for a in range(k):
        b = k - 1 - a
        put(f"S1:PS(a={a},b={b})", f"partitions of n with consecutive parts even->odd differing by >= {2*a+1}, odd->even by >= {2*b+1}, smallest odd part >= {2*a+1}; = partitions with odd parts = {2*a+1} mod {2*k} (ledger S1-0003, proved)", gapdp.count([[0, 2 * a + 1], [2 * b + 1, 0]], 2, 60))
# 2. product hits and kills of every grid
for f in sorted(glob.glob(HERE + "/out/*.json")):
    d = json.load(open(f))
    if not isinstance(d, dict): continue
    for p in d.get("products", []):
        res = [(i + 1, e) for i, e in enumerate(p["exponents"]) if e]
        put("S1:" + p["names"][0], desc(p["names"][0], f"; Euler product mod {p['modulus']} with (residue, exponent) = {res}, checked to n = 100"), p["terms"])
    for k in d.get("killed", []):
        put("S1:" + k["names"][0], desc(k["names"][0], f"; NOT an Euler product (guess mod {k['modulus']} fails at n = {k['fails_at']})"), k["terms"])
n_core = len(out)
# 3. an even sample of the other distinct sequences (31 terms each)
scratch = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("S1_SCRATCH", "")
for f in sorted(glob.glob(os.path.join(scratch, "seqs_*.jsonl"))) if scratch else []:
    lines = open(f).read().splitlines()
    step = max(1, len(lines) // 45)
    for ln in lines[::step][:45]:
        r = json.loads(ln)
        put("S1:" + r["n"][0], desc(r["n"][0]), r["t"])
with open(HERE + "/sequences.jsonl", "w") as fh:
    for r in out:
        fh.write(json.dumps(r) + "\n")
names = [r["name"] for r in out]
assert len(names) == len(set(names)), "duplicate names"
print(len(out), "sequences written;", n_core, "family/product/kill sequences,", len(out) - n_core, "sampled others")
