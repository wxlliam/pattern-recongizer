from collections import defaultdict
from math import comb
def cat(i): return comb(2*i,i)//(i+1)
def M(k): return cat(k)*cat(k+2)-cat(k+1)**2
# refined by number of ascents, levels
def table(nmax):
    cur = {(0,1,0,0,0):1}  # u,d,flag,asc,levels
    rows = []
    for n in range(1,nmax+1):
        byasc = defaultdict(int); bylev = defaultdict(int)
        for (u,d,f,a,l),c in cur.items(): byasc[a]+=c; bylev[l]+=c
        rows.append((n, [byasc[k] for k in range(max(byasc)+1)], [bylev[k] for k in range(max(bylev)+1)]))
        nxt = defaultdict(int)
        for (u,d,f,a,l),c in cur.items():
            for j in range(u+1): nxt[(u-j,d+j,0,a,l+(j==0))]+=c
            if not f:
                for dd in range(1,d+1): nxt[(u+1,dd,1,a+1,l)]+=c
        cur = nxt
    return rows
for n, ba, bl in table(11):
    print(n, 'asc:', ba, ' levels:', bl)
    print('   matchings by #arcs:', [comb(n,2*i)*M(i) for i in range(n//2+1)])
