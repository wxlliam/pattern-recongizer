import sys, json
sys.path.insert(0, '.')
from hunter.prior_art import oeis
CAND = "S3-0002"
qids = []
def L(name, terms):
    r = oeis.lookup_local(terms, candidate=CAND, note="debunk fixedpoint: " + name)
    qids.append(r["qid"])
    print("==", name, terms[:12], "->", [(a, n[:90], v) for a, n, v in r["hits"][:6]], "qid", r["qid"])
c = [1,2,4,9,23,63,178,514,1515,4545,13827,42540,132124,413741,1304891,4141198]
L("|C_n| = total fixed points", c)
b = [1,1,2,6,17,46,128,372,1109,3349,10221,31527,98178]
L("B_n = members not starting with a descent = fixed points at position 1 (shift)", b)
L("E class (no N,R,N) 321-avoiders", [1,2,4,10,26,71,201,585,1739,5262])
L("fixed points sibling 321+c231", [1,2,5,12,30,76,196,512,1353])
L("count sibling 321+c231 (Motzkin?)", [1,2,4,9,21,51,127,323,835])
L("count sibling 321+c123", [1,2,4,7,10,19,28,56,84])
L("fp sibling 321+c123", [1,2,2,4,4,10,10,28,28])
# by position triangle rows n=1..7 flattened
tri = [1, 1,1, 1,1,2, 2,1,2,4, 6,2,2,4,9, 17,6,4,4,9,23, 46,17,12,8,9,23,63]
L("triangle fixed points by position", tri)
for pat in [r"UDDU", r"321.*consecutive", r"consecutive.*321", r"fixed points.*321", r"321-avoiding.*fixed", r"avoid.*321.*132", r"1-32|13-2|1-3-2.*321"]:
    r = oeis.names_search(pat, limit=40, candidate=CAND)
    qids.append(r["qid"])
    print("## names ~", pat, "qid", r["qid"])
    for a, n in r["hits"]:
        print("   ", a, n[:150])
json.dump(qids, open("debunk/fixedpoint/qids_oeis_local.json", "w"))
