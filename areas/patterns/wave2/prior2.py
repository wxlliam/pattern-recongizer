"""arXiv prior-art searches for the wave-2 candidates (logged in ledger/queries.jsonl)."""
import sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from hunter.prior_art import arxiv
Q = {
 "S3-w2-invclass": ['all:"cycle type" AND all:"vincular patterns"',
                    'all:"cyclic permutations" AND all:"consecutive patterns"',
                    'all:"fundamental transformation" AND all:involutions AND all:"cycle structure"',
                    'all:"pattern avoidance" AND all:"one-line" AND all:"cycle form"',
                    'ti:"cyclic permutations avoiding"',
                    'all:"2-cycles" AND all:"pattern-avoiding permutations"'],
 "S3-w2-sign": ['all:"sign-balance" AND all:"pattern"',
                'all:"sign balance" AND all:"avoiding permutations"',
                'all:"sign-imbalance" AND all:permutations',
                'all:"even and odd" AND all:"pattern-avoiding permutations"',
                'all:"sign-balanced" AND all:"consecutive pattern"',
                'all:"sign" AND all:"2413" AND all:avoiding'],
 "S3-w2-descent": ['all:"descent set" AND all:"cycle type" AND all:complement',
                   'all:Gessel AND all:Reutenauer AND all:"descent set" AND all:derangements',
                   'all:derangements AND all:"descent set" AND all:"one fixed point"',
                   'all:"descent set" AND all:"cycle structure" AND all:"order dividing"'],
 "S3-w2-fix": ['all:"fixed points" AND all:"vincular"',
               'all:"fixed points" AND all:"consecutive patterns" AND all:permutations',
               'all:"bivincular" AND all:"inverse" AND all:"Bell numbers"',
               'all:derangements AND all:"pattern-avoiding" AND all:"generating function" AND all:"length four"',
               'all:"pattern-avoiding" AND all:"permutation powers"',
               'all:"cycle type" AND all:"pattern-avoiding permutations" AND all:"fixed points" AND all:excedances'],
}
out = {}
for tag, qs in Q.items():
    for q in qs:
        r = arxiv.search(q, max_results=8, candidate=tag)
        out.setdefault(tag, []).append({"q": q, "qid": r["qid"], "error": r["error"], "hits": [[x["id"], x["year"], x["title"]] for x in r["results"]]})
        print(tag, "|", q, "|", r["qid"], r["error"])
        for x in r["results"]: print("      ", x["id"], x["year"], x["title"][:110])
json.dump(out, open(Path(__file__).parent / "data" / "prior2.json", "w"), indent=0)
