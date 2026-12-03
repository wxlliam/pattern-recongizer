"""Write wave2/sequences.jsonl ({"name","desc","offset","terms"}) for the cross-area matcher: exact integer sequences of the
wave-2 survivors, lemmas and kills, their valuation sequences, and the digit statistics they are compared with.

    .venv/bin/python areas/congruences/wave2/make_sequences.py
"""
import json, sys
from math import comb
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[2]))
import zoo2
from checklib import vp, digits, s2, blocks

S = {n: (d, s) for n, d, s in zoo2.specs()}
out = []
def put(name, desc, terms, offset=0):
    out.append({"name": "S5w2:" + name, "desc": desc, "offset": offset, "terms": [int(t) for t in terms]})
NT = 40
BASE = ["B[2,0,0,0,2;1]", "B[1,0,0,0,2;-1]", "B[0,2,0,0,2;1]", "B[0,0,0,0,2;1]", "B[0,0,0,0,4;1]", "B[2,0,0,0,0;-3]", "B[4,0,0,0,0;-3]",
        "B[1,0,0,1,2;1]", "B[0,0,1,1,2;-1]", "B[2,0,2,0,0;1]", "B[1,0,2,0,1;1]", "B[1,1,1,0,1;-1]", "B[1,0,2,0,1;-1]", "B[0,1,1,2,0;1]",
        "B[3,0,0,0,0;1]", "B[2,1,0,0,0;1]", "B[2,0,1,0,0;1]", "B[1,0,1,1,0;1]", "B[0,0,1,1,1;1]", "B[0,4,0,0,0;1]", "CLF", "zagierB", "AZ",
        "motzkin", "schroeder", "T0^5", "T0^6", "T0^7", "T0^8", "T1^2", "T1^4", "T7^2", "T7^4", "T6^2", "T4^1", "T4^2", "T4^3", "T10^1", "T10^3", "T2^1"]
for nm in BASE:
    d, s = S[nm]
    terms = [zoo2.exact_base(s, n) for n in range(NT if not nm.startswith("T") else 26)]
    put(nm, d, terms)
    for p in (2, 3, 5, 7):
        v = [vp(t, p) for t in terms]
        if None not in v and len(set(v)) > 2:
            put(f"v{p}({nm})", f"{p}-adic valuation of: {d}", v)
ap = [zoo2.exact_base(S["B[2,2,0,0,0;1]"][1], n) for n in range(NT)]
ps, t = [], 0
for k, a in enumerate(ap):
    t += (-1) ** k * a; ps.append(t)
put("apery_altpsum", "sum_{k=0}^n (-1)^k A005259(k)", ps)
put("v2(apery_altpsum)", "2-adic valuation of sum_{k=0}^n (-1)^k A005259(k); equals 3 v2(n+1) - [n odd] (S5-0051)", [vp(x, 2) for x in ps])
N = 120
put("e11", "number of occurrences of 11 in binary n (A014081); = v_2(sum_k C(n,k)^2 C(n,2k)^2) (S5-0046)", [blocks(n, "11") for n in range(N)])
put("e10", "number of occurrences of 10 in binary n (A033264); = v_2(sum_k C(n+k,k)^2 C(n,2k)^2) (S5-0046)", [blocks(n, "10") for n in range(N)])
put("e01+1", "1 + number of occurrences of 01 in binary n, n >= 1; = v_2(sum_k C(n,k)C(2n-2k,n-k)C(n,2k)^2) (S5-0073)", [1 + blocks(n, "01") for n in range(1, N)], 1)
put("s2(n-1)", "binary digit sum of n-1, n >= 1; = v_2(sum_k Eulerian(n,k)^2) (S5-0048)", [s2(n - 1) for n in range(1, N)], 1)
put("s2(n+1)-1", "s2(n+1) - 1 = v_2(Catalan(n)) = v_2(sum_k Narayana(n,k)^2) (S5-0048)", [s2(n + 1) - 1 for n in range(N)])
put("v2(n+1)", "2-adic valuation of n+1; = v_2(sum_k Delannoy(n-k,k)^j), j = 1..8 (S5-0049)", [vp(n + 1, 2) for n in range(N)])
put("digit2_base5", "number of digits 2 of n in base 5; = v_5(Franel(n)) (S5-0050)", [digits(n, 5).count(2) for n in range(N)])
put("digit3_base7", "number of digits 3 of n in base 7; = v_7(Franel(n)) (S5-0050)", [digits(n, 7).count(3) for n in range(N)])
put("digit1_base3", "number of digits 1 of n in base 3; = v_3(A005258(n)) (S5-0050, S5-0029)", [digits(n, 3).count(1) for n in range(N)])
put("digit2_base3", "number of digits 2 of n in base 3 (A081603); = v_3(sum_k C(n,k)^6) (S5-0050)", [digits(n, 3).count(2) for n in range(N)])
put("s3", "ternary digit sum; = v_3(Zagier B) (S5-0055)", [sum(digits(n, 3)) for n in range(N)])
put("rudin_shapiro_1_5", "1 + 4*(e11(n) mod 2): residues mod 8 of sum_k C(n,k) C(2k,k)^2 C(n,2k) (S5-0058)", [1 + 4 * (blocks(n, "11") % 2) for n in range(N)])
put("5^s2 mod 16", "(1 + 4 s2(n)) mod 16: residues mod 16 of sum_k C(n,k)^2 C(2k,k)^2 (S5-0059)", [(1 + 4 * s2(n)) % 16 for n in range(N)])
with open(HERE / "sequences.jsonl", "w") as f:
    for r in out:
        f.write(json.dumps(r) + "\n")
print(len(out), "sequences written")
