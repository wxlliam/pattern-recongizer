from hunter.prior_art import oeis, arxiv
from math import comb
def T(n,b,c): return sum(comb(n,2*k)*comb(2*k,k)*b**(n-2*k)*c**k for k in range(n//2+1))
qids=[]
for (b,c) in [(4,3),(7,12),(3,2),(4,2),(4,1)]:
    seq=[T(n,b,c) for n in range(10)]
    ps=[sum(seq[:i+1]) for i in range(10)]
    for name,s in (("T_n(%d,%d)"%(b,c),seq),("partial sums of T_n(%d,%d)"%(b,c),ps)):
        r=oeis.lookup_local(s,candidate="S5-0001",note="debunk trinomial: "+name)
        qids.append(r.get("qid"))
        print(name,s[:7],"->",[ (h if isinstance(h,str) else h) for h in (r.get("hits") or r.get("matches") or [])][:5], r.get("qid"))
r=oeis.names_search("central trinomial",limit=15,candidate="S5-0001"); print(r.get("qid"),[str(x)[:90] for x in (r.get("hits") or r.get("results") or [])][:15]); qids.append(r.get("qid"))
for q in ['all:"Lucas quotient" AND all:trinomial','all:"central Delannoy" AND all:"p^2" AND all:sum','all:"Legendre polynomials" AND all:"partial sums" AND all:congruence AND all:prime','ti:supercongruences AND all:"central trinomial"']:
    r=arxiv.search(q,max_results=8,candidate="S5-0001",note="debunk trinomial"); qids.append(r["qid"])
    print("==",q,r["qid"]); [print("   ",o["id"],o["year"],o["title"][:100]) for o in r["results"]]
q1=arxiv.log_external("arxiv-pdf","read arXiv:1008.3887v13 (Z.-W. Sun, Congruences involving generalized central trinomial coefficients, Sci. China Math. 57 (2014)) full text via pdftotext","Theorem 1.2(i), eq (1.1): sum_{k<p} T_k(b,c)/m^k == (((m-b)^2-4c)/p) (mod p) only; no mod p^2 evaluation of the first-power sum; Lemma 2.4 u_p(A,B)==((A^2-4B)/p) mod p.",candidate="S5-0001")
q2=arxiv.log_external("arxiv-pdf","read arXiv:2607.08300v2 (C. Wang, X.-H. Cui, constant term method) first pages","Theorem 1.1 is a mod p^2 formula for sum_{k<=(p-1)/2} C(2k,k) T_2k(b,c^2)/(4^k (b+2c)^2k); same constant-term technique but not the sum of T_k(b,c) itself.",candidate="S5-0001")
print("external",q1,q2,"all",qids)
