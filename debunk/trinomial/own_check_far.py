# extend: all 12 instances for 3<=p<6100, then four instances on 6100<p<10500
import sys
from fractions import Fraction as F
from sympy import primerange
from own_check import S_rec, leg, inst
def run(lo,hi,insts):
    for (bn,bd,cn,cd) in insts:
        D=(F(bn,bd)-1)**2-4*F(cn,cd); fails=[];t=0
        for p in primerange(lo,hi):
            if p<5 or bd%p==0 or cd%p==0 or cn%p==0 or D.numerator%p==0 or D.denominator%p==0: continue
            t+=1
            if (S_rec(bn,bd,cn,cd,p)-leg(D.numerator*D.denominator,p))%(p*p): fails.append(p)
        print((bn,bd,cn,cd),"range",lo,hi,"tested",t,"fails",fails,flush=True)
run(5,6100,inst)
run(6100,10500,[inst[4],inst[5],inst[10],inst[11]])
