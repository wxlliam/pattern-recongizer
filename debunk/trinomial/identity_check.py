# Float check of the identities used in the Corollary of proof.md:
#   alpha := sin(t1) sin(t2) e^{i g}/sin^2 g is a root of X^2-(b-1)X+c,  (alpha-u)^2/u = e^{-2i t1},  (alpha-v)^2/v = e^{-2i t2},
#   D = -(2 sin t1 sin t2/sin g)^2.
import cmath, math, random
random.seed(3); worst=0
for _ in range(2000):
    t1=random.uniform(0.05,3.0); t2=random.uniform(0.05,3.0)
    g=math.pi-t1-t2
    if abs(math.sin(g))<0.05: continue
    u=math.sin(t2)**2/math.sin(g)**2; v=math.sin(t1)**2/math.sin(g)**2; b=u+v; c=u*v
    al=math.sin(t1)*math.sin(t2)*cmath.exp(1j*g)/math.sin(g)**2
    errs=[abs(al*al-(b-1)*al+c), abs((al-u)**2/u-cmath.exp(-2j*t1)), abs((al-v)**2/v-cmath.exp(-2j*t2)),
          abs(((b-1)**2-4*c)+(2*math.sin(t1)*math.sin(t2)/math.sin(g))**2)]
    worst=max(worst,max(e/(1+abs(c)+abs(b)**2) for e in errs))
print("max relative error over random real angles (not nec. a genuine triangle):",worst)
