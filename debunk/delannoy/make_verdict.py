import json, sys
tested = sys.argv[1]
qids = set()
for line in open('ledger/queries.jsonl'):
    try: r = json.loads(line)
    except Exception: continue
    if 'debunk delannoy' in json.dumps(r) and r.get('qid'): qids.add(r['qid'])
v = {
 "ledger_ids": ["S2-0004", "S2-0005", "S2-0006", "S2-0007"],
 "verdict": "PROVED-NONTRIVIAL",
 "tested_to": tested,
 "queries": sorted(qids),
 "reference": "No prior statement found. Proof in debunk/delannoy/proof.md; it uses the Basor-Ehrhardt/Chebyshev reduction of Toeplitz+-Hankel to Hankel determinants, Gauss's continued fraction for F(1/8,7/8;3/2;z)/F(1/8,-1/8;1/2;z), and DLMF 15.4.12, 15.4.16.",
 "summary": "All four evaluations are proved for every n: the determinants are Hankel determinants of L, xi L, (xi+2)L, xi(xi+2)L with L = arcsine[1,3]+arcsine[-1,3]-arcsine[-1,1], the last functional has an explicit Gauss continued fraction (b_k = (4k-2+(-1)^k)(4k+2+(-1)^k)/((4k-2)(4k+2))), and the other three follow by bordered tridiagonal determinants. No counterexample in the tested range and no prior art found; the engine is a classical family (Gauss's continued fraction), so the result is a provable identity rather than an open observation."
}
json.dump(v, open('debunk/delannoy/verdict.json', 'w'), indent=1)
print(len(qids), 'qids;', tested)
