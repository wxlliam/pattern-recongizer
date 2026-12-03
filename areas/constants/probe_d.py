import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).resolve().parent))
from gmpy2 import mpq, mpz
import lib, zoo
bits=int(sys.argv[1]); name=sys.argv[2]
lo,hi=zoo.ZOO[name][1](bits)
c=lib.cf(lo,hi,10**6)
def short(x):
    s=str(x); return s if len(s)<=9 else s[:5]+'.('+str(len(s))+')'
print(name,len(c))
print(' '.join(short(x) for x in c[:200]))
big=[(i,x) for i,x in enumerate(c) if x>10**4]
print('big positions',[(i,short(x)) for i,x in big][:40])
F=lib.fib
for i,x in big[:12]:
    for n in range(1,9):
        for num,nm in ((F(3**(n+1)),'F(3^%d)'%(n+1)),):
            den=F(3**n)**2
            r=mpq(x)*den/num
            if 0.01<r<200: print(i, short(x), 'x*F(3^%d)^2/F(3^%d) ='%(n,n+1), float(r))
