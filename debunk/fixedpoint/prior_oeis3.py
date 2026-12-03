import sys, json
sys.path.insert(0, '.')
from hunter.prior_art import oeis
CAND = "S3-0002"
qids = []
for q in ['"321" "consecutive" "132" permutations avoiding Dyck UDDU',
          'fixed points 321-avoiding permutations total number',
          '2,1,2,4,6,2,2,4,9,17,6,4,4,9,23',
          '1,2,4,9,23,63,178,514 permutations',
          'A135307 A102403',
          'permutations avoiding 321 and the consecutive pattern 132',
          'number of hills in all Dyck paths UDDU']:
    r = oeis.search(q, candidate=CAND, note="debunk fixedpoint")
    qids.append(r["qid"])
    print("##", q, "count", r.get("count"), "qid", r["qid"])
    for e in (r.get("results") or [])[:8]:
        print("    ", e.get("number"), str(e.get("name"))[:130])
json.dump(qids, open("debunk/fixedpoint/qids_oeis_web.json", "w"))
