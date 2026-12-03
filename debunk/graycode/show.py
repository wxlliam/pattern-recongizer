import sys
def f(s): return [0,1,2,1,0,1,2][s]
N=int(sys.argv[1]); seed=[int(c) for c in sys.argv[2]] if len(sys.argv)>2 else [1]
W=2*N+len(seed)+2
a=[0]*W
for i,c in enumerate(seed): a[N+1+i]=c
for n in range(N+1):
    print("%3d %4d "%(n,sum(a))+''.join('.12'[v] for v in a))
    a=[0]+[f(a[i-1]+a[i]+a[i+1]) for i in range(1,W-1)]+[0]
