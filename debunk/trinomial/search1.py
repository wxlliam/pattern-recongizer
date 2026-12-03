from hunter.prior_art import arxiv
qs=['all:"central trinomial coefficients" AND all:congruence',
    'all:"generalized central trinomial coefficients"',
    'all:"central trinomial" AND all:"Lucas"',
    'all:"Delannoy numbers" AND all:congruence AND all:"Legendre"',
    'au:Sun_Zhi-Wei AND all:"Lucas quotients"',
    'all:"central trinomial" AND all:"mod p^2"',
    'ti:"New congruences for central binomial coefficients"',
    'all:"sum of central trinomial coefficients" OR (all:trinomial AND all:"Lucas sequences" AND all:congruences)']
for q in qs:
    r=arxiv.search(q,max_results=12,candidate="S5-0001",note="debunk trinomial")
    print("==",q,r["qid"],r.get("error"))
    for o in r["results"]:
        print("  ",o["id"],o["year"],o["title"][:110],"|",", ".join(o["authors"][:3]))
