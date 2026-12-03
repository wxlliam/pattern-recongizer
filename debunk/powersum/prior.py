import json,sys
from math import comb
from hunter.prior_art import oeis, arxiv
C="S5-0003"
qids=[]
def v2(x): return (x & -x).bit_length()-1
# sequences: v2 of S_4(n) (should be A000120), S_4(n)/2^s2(n), v2 of Franel, Franel/2^s2
seqs={
 "v2_S4":[v2(sum(comb(n,k)**4 for k in range(n+1))) for n in range(0,40)],
 "S4_over_2^s":[sum(comb(n,k)**4 for k in range(n+1))>>bin(n).count('1') for n in range(0,14)],
 "S6_over_2^s":[sum(comb(n,k)**6 for k in range(n+1))>>bin(n).count('1') for n in range(0,12)],
 "v2_Franel":[v2(sum(comb(n,k)**3 for k in range(n+1))) for n in range(0,40)],
 "v2_Franel_minus_s":[v2(sum(comb(n,k)**3 for k in range(n+1)))-bin(n).count('1') for n in range(0,40)],
 "oddpart_S4":[(lambda S:S>>v2(S))(sum(comb(n,k)**4 for k in range(n+1))) for n in range(0,14)],
}
for nm,t in seqs.items():
    r=oeis.lookup_local(t,candidate=C,note="debunk powersum "+nm)
    qids.append(r.get("qid")); print(nm,t[:16],"->",{k:(v if k!="hits" else v[:6]) for k,v in r.items()})
for pat in [r"[Ss]um.*binomial\(n, *k\)\^4", r"2-adic valuation of.*(Franel|binomial\(n, *k\)\^)", r"binomial\(n, *k\)\^(6|8)", r"Franel"]:
    r=oeis.names_search(pat,limit=15,candidate=C); qids.append(r.get("qid")); print(pat,"->",json.dumps(r)[:900])
for a in ["A005260","A005261","A069865","A000172","A000984","A000120"]:
    r=oeis.mentions(a,["2-adic","valuation","power of 2","divisible by 2","binary","A000120","Kummer","Calkin","odd"],candidate=C)
    qids.append(r.get("qid")); print(a,json.dumps(r)[:700])
for q in ['all:"sums of powers of binomial coefficients" AND all:"2-adic"',
          'all:"powers of binomial coefficients" AND all:valuation',
          'all:"Franel numbers" AND all:"2-adic"',
          'all:"sum of powers of binomial coefficients" AND all:divisibility',
          'all:"Apery-like numbers" AND all:"p-adic valuation"',
          'all:"binomial coefficients" AND all:"even powers" AND all:"sum of binary digits"',
          'ti:"Factors of sums of powers of binomial coefficients"',
          'all:"binomial sums" AND all:"2-adic valuation" AND all:"binary digits"']:
    r=arxiv.search(q,max_results=8,candidate=C); qids.append(r["qid"])
    print("ARXIV",q,r.get("error")); [print("   ",x["id"],x["year"],x["title"][:110]) for x in r["results"]]
print("QIDS",json.dumps(qids))
