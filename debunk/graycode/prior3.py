import sys, json, re
sys.path.insert(0,'.')
from hunter.prior_art import oeis, arxiv
C="S6-0016"; qids=[]
r=oeis.names_search(r"totalistic",limit=500,candidate=C); qids.append(r["qid"])
print("names 'totalistic':",len(r["hits"]))
for a,n in r["hits"][:500]:
    if re.search(r"3-col|three-col|3 col|k=3|code",n,re.I): print("  ",a,n[:140])
r=oeis.names_search(r"A006068\(n\)\s*\+\s*1|2\*A006068",limit=50,candidate=C); qids.append(r["qid"])
print("names 2*A006068:",[(a,n[:100]) for a,n in r["hits"]])
for q in ['"2*A006068(n)+1"','"2*A006068(n) + 1"','A006068 totalistic','"3-color" totalistic "single"','totalistic cellular automaton three colors "sum of"','"rule 150" "Gray code"']:
    s=oeis.search(q,candidate=C,note="debunk graycode"); qids.append(s["qid"])
    print("OEIS",repr(q),s["count"],s.get("error"),[(x["number"],x["name"][:70]) for x in s["results"][:6]])
e=oeis.entry("A309790",candidate=C)
print("A309790 name:",e["name"]); print("A309790 data:",e["data"][:120]); print("A309790 text:",e["text"][:700])
e=oeis.entry("A006068",candidate=C)
for line in e["text"].split("\n"):
    if re.search(r"2\*?a\(n\)|odd|permutation of the odd",line,re.I): print("  A006068 LINE:",line[:220])
for q in ['totalistic cellular automata three colors single seed self-similar pattern exact number of cells formula','nonlinear cellular automaton exactly solvable nested pattern mod 4 fold "rule 150"','cellular automaton reflection symmetry domain walls complement exact solution Gray code binary reflected']:
    r=arxiv.search(q,max_results=8,candidate=C,note="debunk graycode"); qids.append(r.get("qid"))
    print("ARXIV",repr(q),[(x.get("id"),x.get("title","")[:70]) for x in r.get("results",[])][:8])
json.dump(qids,open("debunk/graycode/qids_more.json","w"))
