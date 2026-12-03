"""Write areas/round/sequences.jsonl: every distinct non-boring integer sequence computed in this area."""
import sys, json
from math import comb
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1])); sys.path.insert(0, str(HERE))
import flint
from check_delannoy import delannoy
from zoo import ZOO
from tilings import matchings, aztec
out = []; seen = set()
def emit(name, desc, offset, terms):
    terms = [int(t) for t in terms][:60]
    while len(terms) > 8 and len(json.dumps(terms)) > 6000: terms = terms[:-1]
    key = tuple(terms)
    if len(set(terms)) < 5 or key in seen: return
    seen.add(key); out.append({"name": name, "desc": desc, "offset": offset, "terms": terms})
def det(f, n): return int(flint.fmpz_mat(n, n, [f(i, j) for i in range(n) for j in range(n)]).det())
D = delannoy(140); N = 30
emit("del_TmH1", "det[D(|i-j|)-D(i+j+1)]_{0<=i,j<n}, D = central Delannoy numbers A001850", 1, [det(lambda i, j: D[abs(i-j)] - D[i+j+1], n) for n in range(1, N)])
emit("del_TpH0", "det[D(|i-j|)+D(i+j)]_{0<=i,j<n}, D = central Delannoy numbers", 1, [det(lambda i, j: D[abs(i-j)] + D[i+j], n) for n in range(1, N)])
emit("del_TpH1", "det[D(|i-j|)+D(i+j+1)]_{0<=i,j<n}, D = central Delannoy numbers", 1, [det(lambda i, j: D[abs(i-j)] + D[i+j+1], n) for n in range(1, N)])
emit("del_TmH2", "det[D(|i-j|)-D(i+j+2)]_{0<=i,j<n}, D = central Delannoy numbers", 1, [det(lambda i, j: D[abs(i-j)] - D[i+j+2], n) for n in range(1, N)])
emit("del_T", "det[D(|i-j|)]_{0<=i,j<n}, D = central Delannoy numbers", 1, [det(lambda i, j: D[abs(i-j)], n) for n in range(1, N)])
import math
emit("del_TpH1_sqrt", "sqrt|det[D(|i-j|)+D(i+j+1)]| for odd size n=2m+1, m>=0", 0, [math.isqrt(abs(det(lambda i, j: D[abs(i-j)] + D[i+j+1], 2*m+1))) for m in range(0, 14)])
emit("del_TmH1_red", "|det[D(|i-j|)-D(i+j+1)]_n| / 2^(2n-1) = prod_{k<n} C(4k,2k)/C(2k,k)", 1, [abs(det(lambda i, j: D[abs(i-j)] - D[i+j+1], n)) // 2**(2*n-1) for n in range(1, N)])
emit("del_TpH0_red", "|det[D(|i-j|)+D(i+j)]_n| / 2^(2n-1) (= A059490 shifted)", 1, [abs(det(lambda i, j: D[abs(i-j)] + D[i+j], n)) // 2**(2*n-1) for n in range(1, N)])
emit("del_TmH2_red", "|det[D(|i-j|)-D(i+j+2)]_n| / 4^n", 1, [abs(det(lambda i, j: D[abs(i-j)] - D[i+j+2], n)) // 4**n for n in range(1, N)])
nu = [2**n * comb(n, n//2) if n % 2 == 0 else 2 * comb(2*n, n) for n in range(60)]
emit("nu", "nu(2k) = 4^k C(2k,k), nu(2k+1) = 2 C(4k+2,2k+1)", 0, nu)
emit("nu_hankel0", "det[nu(i+j)]_{0<=i,j<n}", 1, [det(lambda i, j: nu[i+j], n) for n in range(1, 25)])
emit("nu_hankel1", "det[nu(i+j+1)]_{0<=i,j<n}", 1, [det(lambda i, j: nu[i+j+1], n) for n in range(1, 25)])
emit("mu_delannoy", "mu(m) = sum_j C(m,j) D(|m-2j|), D central Delannoy", 0, [sum(comb(m, j) * D[abs(m-2*j)] for j in range(m+1)) for m in range(40)])
# scans
g = json.load(open(HERE / "out/groups.json"))
for k, grp in enumerate(g):
    s, d, m = grp["who"][0]
    emit(f"detscan_{s}_{d}_{m}".replace(" ", ""), f"n x n determinant, matrix type {m} (see detscan.MATS) of derived sequence '{d}' (see detscan.DERIVED) of zoo sequence '{s}' (see zoo.py); tag {grp['tag']}", 1, grp["terms"])
it = json.load(open(HERE / "out/interleave_scan.json"))
for h in it["hits"]:
    emit(f"interleave_{h['b']}_{h['c']}_s{h['s']}t{h['t']}r{h['r']}", f"det[a(2i+j+{h['r']})]_{{0<=i,j<n}}, a(n) = {h['b']}(floor((n+{h['s']})/2)) * {h['c']}(floor((n+{h['t']})/2)) (zoo.py names)", 1, [int(x) for x in h["d"]])
lz = json.load(open(HERE / "out/lozenge_kill.json"))
for k, h in enumerate(lz):
    emit(f"lozenge_bowtie_{k}", f"lozenge tilings of hexagon with sides ({h['shape']}) minus unit triangles U(centre+{tuple(h['U'])}), D(centre+{tuple(h['D'])}) (lozenge_scan.py conventions)", 2, h["vals"])
hs = json.load(open(HERE / "out/holes_scan.json"))
for k, h in enumerate(hs["hits"]):
    emit(f"aztec_holes_{k}", f"domino tilings of {h['base']}(n) minus cells at landmarks {h['removed']} (holes_scan.py conventions)", 3, h["vals"])
emit("aztec_centre_domino", "domino tilings of AD(n) minus the two cells [-1,0]x[-1,0], [0,1]x[-1,0]", 3, [matchings(aztec(n) - {(-1, -1), (0, -1)}) for n in range(3, 20)])
emit("aztec_centre_block", "domino tilings of AD(n) minus the four central cells", 3, [matchings(aztec(n) - {(-1, -1), (0, -1), (-1, 0), (0, 0)}) for n in range(3, 20)])
emit("aztec_rect_defect", "(n+1) 2^(n(n+1)/2): domino tilings of the region of ledger S2-0029", 1, [(n+1) * 2**(n*(n+1)//2) for n in range(1, 30)])
E = ZOO["zigzag"](130); Fb = ZOO["fubini"](100); I = ZOO["invol"](130); C = ZOO["catalan"](130)
emit("zigzag_2i+j", "det[E(2i+j)]_{0<=i,j<n}, E = A000111", 1, [det(lambda i, j: E[2*i+j], n) for n in range(1, 25)])
emit("zigzag_2i+j+1", "det[E(2i+j+1)]_{0<=i,j<n}, E = A000111", 1, [det(lambda i, j: E[2*i+j+1], n) for n in range(1, 25)])
emit("fubini_2i+j+1", "det[Fub(2i+j+1)]_{0<=i,j<n}, Fub = A000670", 1, [det(lambda i, j: Fb[2*i+j+1], n) for n in range(1, 25)])
emit("invol_2i+j", "det[I(2i+j)]_{0<=i,j<n}, I = A000085", 1, [det(lambda i, j: I[2*i+j], n) for n in range(1, 30)])
emit("catalan_2i+j", "det[Cat(2i+j)]_{0<=i,j<n}", 1, [det(lambda i, j: C[2*i+j], n) for n in range(1, 30)])
with open(HERE / "sequences.jsonl", "w") as f:
    for o in out: f.write(json.dumps(o) + "\n")
print(len(out), "sequences written")
