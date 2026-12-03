import collections,sys
from fractions import Fraction
rows=[]
for line in open("data/nested_out.txt"):
    tag, death, mind, maxd, terms, p2, p3, freq, tail = line.rstrip("\n").split(";")
    rows.append(dict(tag=tag,death=int(death),mind=int(mind),maxd=int(maxd),terms=tuple(int(x) for x in terms.split(",") if x),
      p2=[int(x) for x in p2.split(",") if x],p3=[int(x) for x in p3.split(",") if x],freq=[int(x.split(":")[1]) for x in freq.split(",") if x],tail=[int(x) for x in tail.split(",")]))
slow=[r for r in rows if r["death"]==0 and r["mind"]>=0 and r["maxd"]<=1 and r["tail"][2]>1000]
# canonical key: frequency sequence with first 6 entries dropped (shift/IC-insensitive), 40 entries
g=collections.defaultdict(list)
for r in slow:
    g[tuple(r["freq"][8:48])].append(r)
print(len(slow),"slow runs;",len(g),"classes by frequency tail")
for k,L in sorted(g.items(), key=lambda kv:-len(kv[1])):
    r=L[0]
    ratio=Fraction(r["tail"][2],10**6).limit_denominator(12)
    p2=r["p2"]; d2=[p2[i]-2*p2[i-1] for i in range(len(p2)-6,len(p2))]
    print(len(L), "|", " ; ".join(sorted(set(x["tag"].rsplit("|",2)[0] for x in L))[:6]), "|", r["tag"], "| ratio~",ratio, float(r["tail"][2]/1e6), "| a(2^k)-2a(2^(k-1)):",d2, "| freq", "".join(str(min(x,9)) for x in k[:40]))
