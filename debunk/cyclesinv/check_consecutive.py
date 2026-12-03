"""Check: Av_n(23-1,32-1) equals the set of permutations avoiding the CONSECUTIVE patterns 231 and 321
(every entry from the third on exceeds the smaller of its two predecessors), n <= 9.
Its reverse is the class 'avoid consecutive 123 and 132' of D. Callan's comment in OEIS A000085."""
from itertools import permutations
from brute import in_class
for n in range(1,10):
    a=b=0; same=True
    for s in permutations(range(1,n+1)):
        x=in_class(s)
        y=all(s[i+2]>min(s[i],s[i+1]) for i in range(n-2))
        a+=x; b+=y
        if x!=y: same=False
    print(n,a,b,same)
