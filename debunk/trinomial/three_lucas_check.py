# Theorem A (proof.md):  for every odd prime p and all u,v:
#   sum_{n<p} T_n(u+v,uv) == U_p(v-u-1,u) + U_p(u-v-1,v) - U_p(u+v-1,uv)   (mod p^2),
# U_n(A,B) the Lucas sequence U_0=0,U_1=1,U_{n+1}=A U_n - B U_{n-1}.
# (a) exhaustive over u,v mod p^2 for p<=13; (b) random for p<1500; (c) exact integers (no modular code) for small p;
# (d) consistency with Sun's theorem (Sci. China Math. 53 (2010)) for u=v=1/m:
#     sum_{k<p} C(2k,k)/m^k == (m(m-4)|p) + U_{p-(m(m-4)|p)}(m-2,1)  (mod p^2).
import random
from math import comb
from sympy import primerange
from formula_check import S_rec
def U(n,A,B,M):
    a,b=0,1
    for _ in range(n): a,b=b,(A*b-B*a)%M
    return a%M
def rhs(u,v,p):
    M=p*p
    return (U(p,v-u-1,u,M)+U(p,u-v-1,v,M)-U(p,u+v-1,u*v,M))%M
bad=tot=0
for p in (3,5,7,11,13):
    M=p*p
    for u in range(M):
        for v in range(u,M):
            tot+=1; bad+= S_rec((u+v)%M,u*v%M,p)!=rhs(u,v,p)
print("(a) exhaustive p<=13:",tot,"pairs, mismatches",bad)
random.seed(7); bad=tot=0
for p in primerange(17,1500):
    for _ in range(4):
        u=random.randrange(p*p); v=random.randrange(p*p); tot+=1
        bad+= S_rec((u+v)%(p*p),u*v%(p*p),p)!=rhs(u,v,p)
print("(b) random 17<=p<1500:",tot,"pairs, mismatches",bad)
bad=tot=0
for p in (3,5,7,11,13,17,19,23):
    for u in range(-6,7):
        for v in range(-6,7):
            S=sum(sum(comb(n,k)**2*u**k*v**(n-k) for k in range(n+1)) for n in range(p))
            def Ue(n,A,B):
                a,b=0,1
                for _ in range(n): a,b=b,A*b-B*a
                return a
            tot+=1; bad+= (S-(Ue(p,v-u-1,u)+Ue(p,u-v-1,v)-Ue(p,u+v-1,u*v)))%(p*p)!=0
print("(c) exact integer arithmetic, |u|,|v|<=6, p<=23:",tot,"pairs, mismatches",bad)
bad=tot=0
for p in primerange(5,400):
    M=p*p
    for m in range(1,40):
        if m%p==0 or (m-4)%p==0: continue
        d=m*(m-4)%p; l=1 if pow(d,(p-1)//2,p)==1 else -1
        sun=(l+U(p-l,m-2,1,M))%M
        u=pow(m,-1,M); tot+=1
        bad+= rhs(u,u,p)!=sun
print("(d) agreement with Sun's Lucas-quotient theorem at u=v=1/m:",tot,"cases, mismatches",bad)
