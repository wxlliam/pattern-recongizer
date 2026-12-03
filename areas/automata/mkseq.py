"""Write areas/automata/sequences.jsonl : every distinct non-boring integer sequence of the census (<= 60 terms).
Run from the repo root:  .venv/bin/python areas/automata/mkseq.py"""
import sys, json, re
sys.path.insert(0, '.'); sys.path.insert(0, 'areas/automata')
from hunter.detect import match
from scan_ring import load
from goe_tm import goe_counts
from common import REPS88
D = "areas/automata/data/"
out = []; seen = set()
def emit(name, desc, offset, terms):
    terms = [int(x) for x in terms[:60]]
    key = tuple(terms)
    if len(terms) < 8 or key in seen or match.is_boring(terms): return
    d = [y - x for x, y in zip(terms, terms[1:])]
    # also drop linear / quasi-linear sequences (first differences eventually periodic with period <= 6)
    if any(all(d[i] == d[i + p] for i in range(len(d) // 3, len(d) - p)) for p in range(1, 7)): return
    seen.add(key); out.append({"name": name, "desc": desc, "offset": offset, "terms": terms})

ECA = {"pop": "number of live cells at step n", "tot": "total number of live cells in steps 0..n", "ever": "number of cells that have been live at some step in 0..n",
       "centre": "number of steps t in 0..n at which the centre cell is live", "width": "distance between leftmost and rightmost live cell plus 1 at step n"}
S1 = json.load(open(D + "seq1d_400.json"))
for k, v in S1.items():
    m = re.fullmatch(r"eca(\d+)\.(\w+)", k)
    if m:
        emit(k, f"Elementary CA rule {m[1]} (Wolfram numbering) on Z from a single live cell: {ECA[m[2]]}.", 0, v); continue
    m = re.fullmatch(r"tot3c(\d+)\.(\w+)", k)
    if m:
        what = "number of non-zero cells" if m[2] == "nonzero" else "sum of all cell values"
        emit(k, f"3-colour totalistic CA, radius 1, Wolfram code {m[1]} (new cell = base-3 digit number (left+centre+right) of the code), single cell of value 1: {what} at step n.", 0, v); continue
    m = re.fullmatch(r"tot2r2c(\d+)\.pop", k)
    if m:
        emit(k, f"2-colour totalistic CA of radius 2, code {m[1]} (new cell = bit number (sum of the 5-cell window) of the code), single live cell: number of live cells at step n.", 0, v); continue
    m = re.fullmatch(r"lin(\d)_(\d)(\d)(\d)\.(\w+)", k)
    if m:
        what = {"nonzero": "number of non-zero cells", "total": "sum of the residues of all cells", "ones": "number of cells equal to 1"}[m[5]]
        emit(k, f"Additive CA over Z_{m[1]}: new[i] = {m[2]}*old[i-1] + {m[3]}*old[i] + {m[4]}*old[i+1] mod {m[1]}, single cell 1: {what} at step n.", 0, v)
LAT = {"vn": "square lattice, 4 neighbours", "moore": "square lattice, 8 neighbours", "hex": "triangular lattice, 6 neighbours", "tri": "triangular cells (honeycomb-dual), 3 edge neighbours"}
S2 = json.load(open(D + "seq2d_130.json"))
for k, v in S2.items():
    p = k.split(".")
    if p[1].startswith("T"):
        emit(k, f"Totalistic 2D CA on the {LAT[p[0]]}: a cell is ON at the next step iff (number of ON cells among itself and its neighbours) is in {{{','.join(p[1][1:])}}}; single ON cell: number of ON cells at step n.", 0, v)
    else:
        B = ",".join(p[1][1:]); S = "all counts (cells never die)" if p[2] == "acc" else ("no count (live cells always die)" if p[2] == "S" else "{" + ",".join(p[2][1:]) + "}")
        emit(k, f"Outer-totalistic 2D CA on the {LAT[p[0]]}: birth on {{{B}}} live neighbours, survival on {S}; single live cell: number of live cells at step n.", 0, v)
G = {"Z": "the integers Z", "Z2": "the square lattice Z^2", "hexl": "the triangular lattice (degree 6)", "honey": "the honeycomb lattice (degree 3)", "ladder": "the ladder Z x {0,1}",
     "comb": "the comb lattice (backbone Z with a copy of Z attached at each vertex)", "halfcomb": "the one-sided comb (backbone Z with a ray N attached at each vertex)", "tree3": "the infinite 3-regular tree"}
PS = {"topp": "total number of topplings", "supp": "number of sites holding at least one chip in the stable configuration", "vis": "number of sites that ever held a chip", "orig": "number of chips left at the origin", "otop": "number of topplings of the origin"}
SP = json.load(open(D + "seqpile.json"))
for k, v in SP.items():
    p = k.split(".")
    if p[0] == "pile":
        emit(k, f"Abelian sandpile on {G[p[1]]} (a vertex with at least deg chips sends one to each neighbour): {PS[p[2]]} when n chips placed at one vertex are stabilised.", 0, v)
    else:
        what = "total number of moves made by the first n particles" if p[2] == "steps" else "number of moves made by particle n"
        emit(k, f"Rotor-router aggregation on {G[p[1]]} (fixed cyclic neighbour order, rotors start at the first neighbour, particles start at the origin and stop at the first empty site): {what}.", 0, v)
RC = {"goe": "number of states with no preimage (Gardens of Eden)", "cyc": "number of states lying on a cycle", "ncycles": "number of cycles (including fixed points)", "ndistinct": "number of distinct cycle lengths",
      "longest": "length of the longest cycle", "maxtrans": "longest transient (maximal distance of a state from its cycle)", "seedtrans": "transient length of the orbit of the single-live-cell state",
      "seedperiod": "eventual period of the orbit of the single-live-cell state", "fixed": "number of fixed points"}
R = load()
for r in REPS88:
    g, s = goe_counts(r, 62)
    emit(f"ring{r}.goe", f"Elementary CA rule {r} on a ring of n cells: {RC['goe']} among the 2^n states (exact, transfer monoid).", 3, g[3:63])
for k, v in R.items():
    m = re.fullmatch(r"ring(\d+)\.(\w+)", k)
    if m[2] == "goe": continue
    emit(k, f"Elementary CA rule {m[1]} on a ring of n cells (periodic boundary): {RC[m[2]]} of the map on the 2^n states.", 3, v)
# toggle maps
CV = {}
for f in ("coven_all_16.txt", "coven_all_23.txt", "coven_all_26.txt", "coven_all_r78.txt", "coven_all_r9.txt", "coven_all_r9b.txt", "coven_all_r10.txt"):
    try:
        for ln in open(D + f):
            p = ln.split()
            if len(p) == 9 and p[1].isdigit(): CV.setdefault(p[0], {})[int(p[1])] = [int(x) for x in p[2:8]]
    except FileNotFoundError: pass
CC = ["goe", "cyc", "ncycles", "longest", "maxtrans", "fixed"]
for B, d in sorted(CV.items(), key=lambda t: (len(t[0]), t[0])):
    ns = sorted(d); ns = [n for i, n in enumerate(ns) if n == ns[0] + i]
    for j, c in enumerate(CC):
        emit(f"toggle{B}.{c}", f"Toggle map on a ring of n cells: cell i flips iff cells i+1..i+{len(B)} read {B}; {RC[c]} of the map on the 2^n states.", ns[0], [d[n][j] for n in ns])
with open("areas/automata/sequences.jsonl", "w") as f:
    for o in out: f.write(json.dumps(o) + "\n")
print(len(out), "sequences written")
