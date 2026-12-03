"""Post-processing of far residue files: Lucas congruences modulo prime powers, Thue-Morse rule, kill witnesses."""
import json, sys, glob, os
from pathlib import Path
HERE = Path(__file__).resolve().parent
out = {}
for f in sorted(glob.glob(str(HERE / "data" / "far_small_*.json"))):
    name = os.path.basename(f)[len("far_small_"):-5]
    d = json.load(open(f)); res = d["res"]; N = len(res) - 1
    row = {}
    for p, emax in ((2, 6), (3, 4), (5, 3), (7, 2), (11, 2), (13, 2)):
        best = 0
        for e in range(1, emax + 1):
            m = p ** e
            ok = all((res[p * n + k] - res[n] * res[k]) % m == 0 for n in range(1, N // p) for k in range(p))
            if not ok:
                break
            best = e
        row[p] = best
    out[name] = {"lucas_exponent": row}
    print(name, "max e with a(pn+k)==a(n)a(k) mod p^e (n<=%d):" % (N // 2), row)
def first_n(name, m, targets):
    res = json.load(open(HERE / "data" / f"far_small_{name}.json"))["res"]
    return next((n for n in range(4, len(res)) if res[n] % m in targets), None)
res = json.load(open(HERE / "data" / "far_small_B(2,0,1,-1).json"))["res"]
tm = all((res[n] - (-1) ** bin(n).count("1")) % 16 == 0 for n in range(len(res)))
print("A244973(n) == (-1)^s2(n) mod 16 for all n <=", len(res) - 1, ":", tm)
tm32 = next((n for n in range(len(res)) if (res[n] - (-1) ** bin(n).count("1")) % 32), None)
print("  first n where it fails mod 32:", tm32)
out["thue_morse_mod16"] = tm
k = {"A005258 mod 19 first n with residue in {2,7,8,11,12,17}": first_n("B(2,1,0,1)", 19, {2, 7, 8, 11, 12, 17}),
     "large Schroeder first n with residue 5 mod 25": first_n("large_schroeder", 25, {5}),
     "little Schroeder first n with residue 15 mod 25": first_n("little_schroeder", 25, {15}),
     "Fine first n with residue 10 or 11 mod 27": first_n("fine", 27, {10, 11}),
     "Apery A005259 first n with residue mod 25 outside {0,1,4,5,10,15,16,17,20,23}": first_n("B(2,2,0,1)", 25, set(range(25)) - {0, 1, 4, 5, 10, 15, 16, 17, 20, 23}),
     "central Delannoy first n with residue 21 mod 31": first_n("central_delannoy", 31, {21}),
     "Riordan first n == 16 mod 32": first_n("riordan", 32, {16}),
     "Motzkin first n == 0 mod 8": first_n("motzkin", 8, {0}),
     "Motzkin first n == 0 mod 25": first_n("motzkin", 25, {0}),
     "Motzkin first n == 0 mod 169": first_n("motzkin", 169, {0}),
     "Motzkin first n == 0 mod 49": first_n("motzkin", 49, {0}),
     "Delannoy first n not in {1,3,13,15} mod 16": first_n("central_delannoy", 16, set(range(16)) - {1, 3, 13, 15}),
     "Franel first n>=4 not in {0,4,..,28,26} mod 32": first_n("B(3,0,0,1)", 32, set(range(32)) - {0, 4, 8, 12, 16, 20, 24, 26, 28}),
     "A002893 first n not in {1,3,13,15} mod 16": first_n("B(2,0,1,1)", 16, set(range(16)) - {1, 3, 13, 15}),
     "Catalan odd at n not 2^k-1": next((n for n in range(len(res)) if json and False), None)}
cat = json.load(open(HERE / "data" / "far_small_catalan.json"))["res"]
k["Catalan: all n<=N with C(n) odd are 2^k-1, and conversely"] = all((cat[n] % 2 == 1) == ((n & (n + 1)) == 0) for n in range(len(cat)))
for a, b in k.items():
    print(a, "->", b)
out["witness"] = k
json.dump(out, open(HERE / "data" / "post_far.json", "w"))
