import sys, json
sys.path.insert(0,'.')
from hunter.prior_art import oeis, arxiv
C="S6-0016"; qids=[]
def S(q):
    r=oeis.search(q,candidate=C,note="debunk graycode"); qids.append(r["qid"])
    print("OEIS",repr(q),"count",r["count"],r.get("error"),[(x["number"],x["name"][:70]) for x in r["results"][:8]])
    return r
S("1,3,7,5,15,13,9,11,31,29,25,27,17,19,23,21")
S("3,7,5,15,13,9,11,31,29,25,27,17,19,23,21,63,61")
S("1,3,5,5,9,11,7,11,17,19,17,21,11,17,17,21")
S("0,0,2,0,6,2,2,0,14,10,8,6,6,2,6,0")
S("0,0,1,0,3,1,1,0,7,5,4,3,3,1,3,0")
S("totalistic 3-color cellular automaton Gray code")
S("\"totalistic\" \"Gray code\"")
S("\"cellular automaton\" A006068")
S("totalistic \"code 1749\"")
S("3-color totalistic \"sum of cells\"")
m=oeis.mentions("A006068",["cellular","automat","totalistic","Rule","rule 150","trinomial"],candidate=C)
print("A006068 mentions:",m["found"])
e=m["entry"]
if e:
    import re
    xs=sorted(set(re.findall(r"A\d{6}",e["text"])))
    print("A006068 xrefs:",len(xs))
    for line in e["text"].split("\n"):
        if re.search(r"cell|autom|Rule|2\*a\(n\)\s*\+\s*1|2a\(n\)\+1",line): print("   LINE:",line[:200])
m=oeis.mentions("A309790",["cellular","automat","totalistic","A006068","Gray"],candidate=C); print("A309790:",m["found"], m["entry"]["name"] if m["entry"] else None)
m=oeis.mentions("A071053",["Gray","A006068","totalistic","3-color"],candidate=C); print("A071053:",m["found"])
for q in ['totalistic cellular automaton Gray code sum of cell values','"three-color" totalistic cellular automaton nested pattern mod 4','cellular automaton "inverse Gray code"','linear cellular automata Z_4 Gray code number of cells','additive cellular automata "Gray code" totalistic three states']:
    r=arxiv.search(q,max_results=8,candidate=C,note="debunk graycode"); qids.append(r.get("qid"))
    print("ARXIV",repr(q),[(x.get("id"),x.get("title","")[:80]) for x in r.get("results",r.get("hits",[]))][:8], r.get("error"))
json.dump(qids,open("debunk/graycode/qids_web.json","w"))
