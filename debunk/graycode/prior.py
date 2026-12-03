import sys, json, subprocess
sys.path.insert(0,'.')
from hunter.prior_art import oeis, arxiv
C="S6-0016"
rows=[l.split() for l in subprocess.run(["debunk/graycode/sim","60","0","1","2","1","0","1","2","1","0"],capture_output=True,text=True).stdout.strip().split("\n")]
T=[int(r[1]) for r in rows]; N1=[int(r[2]) for r in rows]; N2=[int(r[3]) for r in rows]
seqs={"T":T,"(T-1)/2":[(t-1)//2 for t in T],"nonzero":[a+b for a,b in zip(N1,N2)],"N2":N2,"N2/2":[x//2 for x in N2],"N1":N1,
      "T+1":[t+1 for t in T],"(T+1)/2":[(t+1)//2 for t in T], "2n+1-T":[2*n+1-t for n,t in enumerate(T)], "n-G":[(2*n+1-t)//2 for n,t in enumerate(T)],
      "partial sums T":[sum(T[:i+1]) for i in range(len(T))]}
qids=[]
for k,v in seqs.items():
    r=oeis.lookup_local(v[:30],candidate=C,note="debunk graycode "+k)
    qids.append(r["qid"]); print("LOCAL",k,v[:16],"->",[(h[0],h[1][:90],h[2]) for h in r["hits"]][:6])
for pat in [r"totalistic.*3-color|3-color.*totalistic", r"inverse Gray|Gray code.*invers", r"code 1749", r"three-color.*totalistic|3-colou?r.*cellular"]:
    r=oeis.names_search(pat,limit=400,candidate=C); qids.append(r["qid"])
    print("NAMES",pat,len(r["hits"]))
    for a,n in r["hits"]:
        if "1749" in n or "Gray" in n: print("   ",a,n[:150])
json.dump(qids,open("debunk/graycode/qids_local.json","w"))
