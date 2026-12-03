import sys, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1]))
from triage import cl, refine, kind, pats
from hunter.prior_art import oeis
AV = re.compile(r"avoid|pattern|ascent seq|inversion seq|restricted growth|Cayley", re.I)
rows = []
for c in cl:
    if not c["hits"] or c["poly"] or (c["cfinite"] and c["cfinite"] <= 4): continue
    for g in refine(c):
        L = max((c["seqs"][m] for m in g), key=len)
        good = []
        for an, nmx in c["hits"]:
            o = oeis.terms(an)
            for st in range(7):
                for i in range(3):
                    a, b = L[i:], o[st:]
                    k = min(len(a), len(b))
                    if k >= 8 and a[:k] == b[:k]: good.append((an, nmx, k)); break
                else: continue
                break
        if good and not any(AV.search(nmx) for _, nmx, _ in good):
            rows.append((sorted({kind(m) for m in g}), g[0], len(g), L[-1], good[:2]))
for r in sorted(rows, key=lambda r: r[0]):
    print(r[0], r[1], f"(+{r[2]-1})", "last", r[3], "|", " ; ".join(f"{a} [{k}] {n[:60]}" for a, n, k in r[4]))
print(len(rows))
