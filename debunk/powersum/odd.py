from math import comb
def v2(x):
    return (x & -x).bit_length()-1 if x else 999
for r in (3,5,7):
    out=[]
    for n in range(0,64):
        S=sum(comb(n,k)**r for k in range(n+1))
        out.append((n,bin(n)[2:],v2(S)-bin(n).count('1')))
    print(r,[ (b,d) for n,b,d in out if d!=0][:40])
# hypothesis: excess = number of positions i with bits i and i+1 both 1  (count of '11' overlapping)?
def c11(n): return bin(n & (n>>1)).count('1')
for r in (3,5,7,9):
    bad=[n for n in range(0,400) if v2(sum(comb(n,k)**r for k in range(n+1)))-bin(n).count('1')!=c11(n)]
    print(r,'excess==#11 fails at',bad[:20])
