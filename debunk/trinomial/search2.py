from hunter.prior_art import arxiv
import sys
for q in sys.argv[1:]:
    r=arxiv.search(q,max_results=12,candidate="S5-0001",note="debunk trinomial")
    print("==",q,r["qid"],r.get("error"))
    for o in r["results"]:
        print("  ",o["id"],o["year"],o["title"],"|",", ".join(o["authors"][:3]))
        print("      ",o["summary"][:1500])
