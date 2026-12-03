import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).resolve().parent))
from gmpy2 import mpq, mpz, is_square, isqrt
import lib, zoo
def short(x):
    s=str(x); return s if len(s)<=12 else s[:5]+'..('+str(len(s))+'d)'
bits=int(sys.argv[1])
for x0 in (2,3,4,5,6,7):
    x=zoo._quad_orbit(x0,0,-1)
    lo,hi=lib.series_bracket(lambda n: mpq((-1)**n, x(n)), bits, 0)
    p=lib.pierce(lo,hi)
    print('x0',x0,'orbit',[short(x(i)) for i in range(6)])
    print('  pierce',len(p),[short(t) for t in p[:14]])
    print("  squares",sum(bool(is_square(mpz(t))) for t in p),"of",len(p), "roots",[short(isqrt(mpz(t))) if is_square(mpz(t)) else "-" for t in p[:12]])
    # hypothesis: p[k] = (x(k)/x(k-2))^2 for k>=2
    print('  ratio test', [ (x(k)%x(k-2)==0 and p[k]==(x(k)//x(k-2))**2) for k in range(2,min(len(p),15))])
