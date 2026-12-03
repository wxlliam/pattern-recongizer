import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hunter.prior_art import oeis, arxiv
C = "S2-delannoy-TH"
e = oeis.entry("A059490", candidate=C)
print("A059490:", e and (e["name"], e["data"][:200], e["text"][:1500]))
for q in ["1,3,35,1617,297297", "2,24,1120,206976", "1,5,429,600457", "3,15,385,33033,12821523", "1,6,28,144,752,4056", "1,8,48,0,19200,1792000",
          "Toeplitz Delannoy determinant", "Delannoy Hankel Toeplitz", "\"quartered Aztec\"", "2-enumeration quarter-turn alternating sign"]:
    r = oeis.search(q, candidate=C)
    print("OEIS", q, "->", r["count"], r.get("error"), [(x["number"], x["name"][:90]) for x in r["results"][:6]], r["qid"])
for q in ['all:Toeplitz AND all:Delannoy', 'all:"Toeplitz" AND all:"Hankel" AND all:"Legendre polynomials" AND all:determinant',
          'all:"quartered Aztec diamond"', 'all:"Toeplitz plus Hankel" AND all:determinant AND all:"product formula"',
          'all:"Delannoy numbers" AND all:determinant AND all:"Aztec"', 'all:"2-enumeration" AND all:"alternating sign matrices" AND all:symmetry']:
    r = arxiv.search(q, candidate=C)
    print("ARXIV", q, "->", r.get("error"), r["qid"])
    for x in r["results"][:8]: print("     ", x["id"], x["year"], x["title"][:110])
