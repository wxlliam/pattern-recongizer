"""Prior-art searches for the wave-2 survivors (logged in ledger/queries.jsonl). Writes data/prior.json."""
import json, sys
from math import comb
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[2]))
from hunter.prior_art import oeis, arxiv
import zoo2

def bits(n): return bin(n)[2:]
def e11(n): b = bits(n); return sum(1 for i in range(len(b) - 1) if b[i:i + 2] == "11")
def e10(n): b = bits(n); return sum(1 for i in range(len(b) - 1) if b[i:i + 2] == "10")
def s2(n): return bin(n).count("1")
def vp(n, p):
    v = 0
    while n and n % p == 0: n //= p; v += 1
    return v
def digs(n, p):
    d = []
    while n: d.append(n % p); n //= p
    return d

S = {s[0]: s[2] for s in zoo2.specs()}
ex = lambda name, N=24: [zoo2.exact_base(S[name], n) for n in range(N)]
out = {}
def L(cid, label, terms):
    r = oeis.lookup_local(terms, candidate=cid, note=label)
    out.setdefault(cid, []).append({"kind": "oeis-local", "label": label, "qid": r["qid"], "hits": r["hits"][:6], "terms": terms[:12]})
def A(cid, q):
    r = arxiv.search(q, max_results=8, candidate=cid)
    out.setdefault(cid, []).append({"kind": "arxiv", "q": q, "qid": r["qid"], "err": r["error"],
                                    "hits": [(x["id"], x["title"][:110], x["year"]) for x in r["results"]]})
def O(cid, q):
    try:
        r = oeis.search(q, candidate=cid)
        out.setdefault(cid, []).append({"kind": "oeis-search", "q": q, "qid": r.get("qid"), "n": r.get("count"), "hits": [(x.get("number"), x.get("name", "")[:90]) for x in (r.get("results") or [])[:6]]})
    except Exception as e:
        out.setdefault(cid, []).append({"kind": "oeis-search", "q": q, "err": str(e)})

# S5-0046 odd-term law
L("S5-0046", "a(n)=sum_k C(n,k)^2 C(n,2k)^2", ex("B[2,0,0,0,2;1]", 20))
L("S5-0046", "a(n)=sum_k (-1)^k C(n,k) C(n,2k)^2", ex("B[1,0,0,0,2;-1]", 22))
L("S5-0046", "a(n)=sum_k C(n+k,k)^2 C(n,2k)^2", ex("B[0,2,0,0,2;1]", 18))
L("S5-0046", "a(n)=sum_k C(n,2k)^4", ex("B[0,0,0,0,4;1]", 22))
L("S5-0046", "valuation e11(n), n>=1", [e11(n) for n in range(1, 60)])
L("S5-0046", "valuation e10(n), n>=1", [e10(n) for n in range(1, 60)])
# S5-0048 Eulerian / Narayana
L("S5-0048", "sum_k Eulerian(n,k)^2, n>=1", [zoo2.exact_base("T 1 2 0", n) for n in range(1, 16)])
L("S5-0048", "sum_k Narayana(n,k)^2, n>=1", [zoo2.exact_base("T 7 2 0", n) for n in range(1, 18)])
L("S5-0048", "sum_k Eulerian(n,k)^4, n>=1", [zoo2.exact_base("T 1 4 0", n) for n in range(1, 12)])
L("S5-0048", "valuation s2(n-1), n>=1", [s2(n - 1) for n in range(1, 60)])
# S5-0049 Delannoy antidiagonal power sums
L("S5-0049", "sum_k D(n-k,k)^2", [zoo2.exact_base("T 4 2 0", n) for n in range(0, 18)])
L("S5-0049", "sum_k D(n-k,k)^3", [zoo2.exact_base("T 4 3 0", n) for n in range(0, 14)])
# S5-0050 digit-additive
fr = ex("B[3,0,0,0,0;1]", 60)
L("S5-0050", "v_5(Franel(n))", [vp(x, 5) for x in fr])
L("S5-0050", "v_7(Franel(n))", [vp(x, 7) for x in fr])
L("S5-0050", "number of digits 2 in base 5", [digs(n, 5).count(2) for n in range(60)])
L("S5-0050", "v_3(sum_k C(n,k)^6)", [vp(zoo2.exact_base("T 0 6 0", n), 3) for n in range(60)])
# S5-0051 Apery alternating partial sums
ap = ex("B[2,2,0,0,0;1]", 26); ps = []; t = 0
for k, v in enumerate(ap): t += (-1) ** k * v; ps.append(t)
L("S5-0051", "sum_{k<=n} (-1)^k A005259(k)", ps[:16])
L("S5-0051", "v_2 of alternating partial sums of Apery numbers", [vp(abs(x), 2) for x in ps])
for cid, q in [
    ("S5-0046", 'all:"2-adic valuation" AND all:"binomial sums"'),
    ("S5-0046", 'all:"Rudin-Shapiro" AND all:"binomial coefficients" AND all:valuation'),
    ("S5-0046", 'all:"sums of powers of binomial coefficients" AND all:"2-adic"'),
    ("S5-0046", 'all:"number of odd" AND all:"binomial coefficients" AND all:"2-adic valuation" AND all:sum'),
    ("S5-0048", 'all:"Eulerian numbers" AND all:"2-adic"'),
    ("S5-0048", 'all:"Narayana numbers" AND all:"2-adic valuation"'),
    ("S5-0048", 'all:"Eulerian numbers" AND all:"sum of squares" AND all:divisibility'),
    ("S5-0049", 'all:"Delannoy numbers" AND all:"2-adic"'),
    ("S5-0049", 'all:"Delannoy numbers" AND all:"power sums" AND all:congruence'),
    ("S5-0049", 'all:"Delannoy" AND all:"valuation" AND all:"Pell"'),
    ("S5-0050", 'all:"Apery-like numbers" AND all:"p-adic valuation"'),
    ("S5-0050", 'all:Delaygue AND all:"Arithmetic properties of Apery-like numbers"'),
    ("S5-0050", 'all:"Lucas congruences" AND all:"Apery" AND all:"modulo p^2"'),
    ("S5-0050", 'all:"Franel numbers" AND all:"p-adic valuation"'),
    ("S5-0050", 'all:"Dwork congruences" AND all:"Apery" AND all:valuation'),
    ("S5-0051", 'all:"Apery numbers" AND all:"2-adic" AND all:sum'),
    ("S5-0051", 'all:"Apery numbers" AND all:"alternating sum" AND all:congruence'),
    ("S5-0051", 'all:"Apery numbers" AND all:"partial sums" AND all:"powers of 2"'),
]:
    A(cid, q)
for cid, q in [("S5-0046", "2-adic valuation sum binomial(n,k)^2*binomial(n,2k)^2"), ("S5-0048", "sum of squares of Eulerian numbers"),
               ("S5-0048", "sum of squares of Narayana numbers"), ("S5-0049", "sum of squares of Delannoy numbers antidiagonal"),
               ("S5-0050", "5-adic valuation of Franel numbers"), ("S5-0051", "alternating sum of Apery numbers")]:
    O(cid, q)
(zoo2.DATA / "prior.json").write_text(json.dumps(out, indent=1))
for cid, L_ in out.items():
    for r in L_:
        print(cid, r["kind"], r.get("label") or r.get("q"), "|", r.get("err") or "", "|", r.get("hits"))
