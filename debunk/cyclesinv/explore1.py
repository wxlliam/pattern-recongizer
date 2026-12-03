"""Exploration: class via block structure; refined stats of the cyclic members."""
import sys
from collections import Counter, defaultdict
from itertools import permutations
from brute import in_class, cycle_type

def gen(n):
    """yield (word, blocks) for class perms of [n]; blocks = list of tuples"""
    def rec(unused, word, blocks):
        if not unused:
            yield tuple(word), tuple(blocks)
            return
        m = unused[0]
        rest = unused[1:]
        yield from rec(rest, word+[m], blocks+[(m,)])
        for i,x in enumerate(rest):
            yield from rec(rest[:i]+rest[i+1:], word+[x,m], blocks+[(x,m)])
    yield from rec(list(range(1,n+1)), [], [])

def is_cyc(w):
    n=len(w); j=0; L=0
    while True:
        j=w[j]-1; L+=1
        if j==0: break
    return L==n

if __name__=="__main__":
    N=int(sys.argv[1])
    for n in range(1,N+1):
        allc=set(w for w,b in gen(n))
        if n<=8:
            bf=set(s for s in permutations(range(1,n+1)) if in_class(s))
            assert bf==allc, n
        byk=Counter(); byx=Counter(); byS=Counter(); bylast=Counter()
        for w,b in gen(n):
            if is_cyc(w):
                k=sum(1 for t in b if len(t)==2)
                byk[k]+=1
                byx[w[0]]+=1
                S=[]; p=1
                for t in b:
                    if len(t)==2: S.append(p)
                    p+=len(t)
                byS[tuple(S)]+=1
                bylast[w[-1]]+=1
                if n<=6: print("   ",w,b)
        print(n,"cyc",sum(byk.values()),"by #arcs",sorted(byk.items()),"by sigma(1)",sorted(byx.items()),"by sigma(n)",sorted(bylast.items()))
        if n<=8: print("    by S",sorted(byS.items()))
