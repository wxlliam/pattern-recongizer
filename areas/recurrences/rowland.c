// gcd-driven recurrences.  Usage: rowland N < specs
// spec: tag variant c a1 a2
// variant 0: a(n)=a(n-1)+gcd(n+c, a(n-1))            (a(1)=a1)
// variant 1: a(n)=a(n-1)+gcd(n^2+c, a(n-1))
// variant 2: a(n)=a(n-1)+gcd(n+c, a(n-2))            (a(1)=a1,a(2)=a2)
// variant 3: a(n)=a(n-1)+gcd(n(n+1)/2+c, a(n-1))
// variant 4: a(n)=a(n-1)+gcd(2n-1+c, a(n-1))
// variant 5: a(n)=a(n-1)+gcd(n, a(n-1)+c)
// variant 6: a(n)=a(n-1)+gcd(n, a(n-1))+c  (c>=0)
// variant 7: a(n)=a(n-1)+gcd(n^3+c, a(n-1))
// output: tag;first composite step "n:g" or 0;#non1 steps;first 60 non-1 steps n:g;a(N);first 60 terms;last n with composite step;count composite
#include <stdio.h>
#include <stdlib.h>
typedef unsigned long long u64; typedef __int128 i128;
static u64 gcd(u64 a,u64 b){ while(b){u64 t=a%b;a=b;b=t;} return a; }
static int isprime(u64 n){ if(n<2)return 0; for(u64 d=2;d*d<=n;d++) if(n%d==0) return 0; return 1; }
int main(int argc,char**argv){
  long long N=atoll(argv[1]); char tag[128]; int var; long long c,a1,a2;
  while(scanf("%127s %d %lld %lld %lld",tag,&var,&c,&a1,&a2)==5){
    u64 prev2=a1, prev=(var==2)?a2:a1; long long start=(var==2)?3:2;
    long long firstn=0,firstg=0,lastcomp=0,ncomp=0; long nnon1=0;
    static long long sn[64],sg[64]; static u64 first[64]; int nf=0;
    first[nf++]=a1; if(var==2) first[nf++]=a2;
    for(long long n=start;n<=N;n++){
      u64 m; u64 g;
      long long nn=n;
      switch(var){
        case 0: m=llabs(nn+c); g=gcd(m,prev); break;
        case 1: m=llabs(nn*nn+c); g=gcd(m,prev); break;
        case 2: m=llabs(nn+c); g=gcd(m,prev2); break;
        case 3: m=llabs(nn*(nn+1)/2+c); g=gcd(m,prev); break;
        case 4: m=llabs(2*nn-1+c); g=gcd(m,prev); break;
        case 5: g=gcd(nn,(u64)llabs((long long)prev+c)); break;
        case 6: g=gcd(nn,prev)+c; break;
        case 7: { i128 t=(i128)nn*nn*nn+c; if(t<0)t=-t; g=gcd((u64)(t%( (i128)prev )),prev); if(prev==0) g=(u64)t; } break;
        default: g=1;
      }
      u64 cur=prev+g; long long step=g;
      if(step!=1+(var==6?c:0)){
        if(nnon1<60){sn[nnon1]=n;sg[nnon1]=step;}
        nnon1++;
        if(!isprime(step)){ ncomp++; lastcomp=n; if(!firstn){firstn=n;firstg=step;} }
      }
      if(nf<60) first[nf++]=cur;
      prev2=prev; prev=cur;
    }
    printf("%s;%lld:%lld;%ld;",tag,firstn,firstg,nnon1);
    for(int i=0;i<nnon1&&i<60;i++) printf("%lld:%lld,",sn[i],sg[i]);
    printf(";%llu;",prev);
    for(int i=0;i<nf;i++) printf("%llu,",first[i]);
    printf(";%lld;%lld\n",lastcomp,ncomp);
  }
  return 0;
}
