# Covering designs: scoping

Reachability (checked 2026-12-03, GET only, cached under cache/coverings/, logged in ledger/queries.jsonl):
- ljcr.dmgordon.org: blocked by the egress proxy (HTTP 502 on CONNECT). Not worked around.
- dmgordon.org (author's site) is reachable but only holds descriptive pages. It states the
  database was frozen after 2026-03-01 and servers shut down; data is released on Zenodo (CC BY 4.0).
- zenodo.org record 10.5281/zenodo.24119701 (v1.2.1, 2026-11-10) is reachable. We fetched
  coverdata.json (8.3 MB: for each C(v,k,t), best size, lower bound, improvement history).
  We did NOT fetch covers.json (4 GB, the designs themselves).
- GitHub copy of the data: not reachable (sessions are bound to their own repos).
- Key format "C(v,k,t)", order v,k,t, points 1..v (from the release's README/covering_code.py).

Table: 9482 entries; 1617 with v<=32, k<=16, 3..t<=8, t<k<v are saved in table.json
(size, table lower bound, Schoenheim bound, last improver and date, source URL, fetch date).
- The table's lower bound is always >= our Schoenheim bound (no counterexamples in range).
- 687 of 1617 are proven optimal (best known = table lower bound); 930 have a gap.
- 517 of those have C(v,t) <= 3e6 and best known <= 300 blocks (tractable for 2-core local search).
- Large relative gaps are mostly entries last set by structured constructions or by heavy
  community search (e.g. C(25,16,8): 283 vs lower bound 141). These are not realistic targets.

Chosen list (run.py `pick`): gap > 0 against the table lower bound, C(v,t) <= 60000, best known
<= 150 blocks, t >= 3, 40 instances spread evenly over a cost ordering. Results in results.jsonl.
