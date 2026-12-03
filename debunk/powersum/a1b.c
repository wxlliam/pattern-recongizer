// odd-exponent rule check + sparse far range. mod 2^64 arithmetic as in a1.c
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef uint64_t u64;
static u64 inv64(u64 a){ u64 x=a; for(int i=0;i<6;i++) x*=2-a*x; return x; }
static int NMAX; static u64 *invodd,*od; static int *v;
static void row(int n,int R,u64*acc){
  for(int r=1;r<=R;r++) acc[r]=0;
  u64 o=1; int e=0;
  for(int k=0;k<=n;k++){
    if(k>0){ o*=od[n-k+1]; o*=invodd[k]; e+=v[n-k+1]-v[k]; }
    u64 p=1;
    for(int r=1;r<=R;r++){ p*=o; long sh=(long)r*e; if(sh<64) acc[r]+=p<<sh; else if(e>0) break; }
  }
}
int main(int argc,char**argv){
  int mode=atoi(argv[1]); NMAX=atoi(argv[2]); int R=atoi(argv[3]);
  invodd=malloc((NMAX+2)*sizeof(u64)); v=malloc((NMAX+2)*sizeof(int)); od=malloc((NMAX+2)*sizeof(u64));
  for(int j=1;j<=NMAX+1;j++){ int e=__builtin_ctz(j); v[j]=e; od[j]=j>>e; invodd[j]=inv64(od[j]); }
  u64 *acc=malloc((R+1)*sizeof(u64)); long bad=0,cnt=0,oddrule_bad=0,odd_lt=0;
  if(mode==0){ // all n<=NMAX: even exact; odd r>=3: v==s iff n&(n>>1)==0, and v>=s always
    for(int n=0;n<=NMAX;n++){ row(n,R,acc); int s=__builtin_popcount(n);
      for(int r=2;r<=R;r++){ int val=acc[r]?__builtin_ctzll(acc[r]):64;
        if(r%2==0){ if(val!=s){bad++; printf("EVEN FAIL n=%d r=%d\n",n,r);} }
        else { int fib=((n&(n>>1))==0); if((val==s)!=fib){ oddrule_bad++; if(oddrule_bad<10) printf("ODD RULE FAIL n=%d r=%d v=%d s=%d\n",n,r,val,s);} if(val<s) odd_lt++; }
      } cnt++; }
  } else { // sparse: special n near powers of two and pseudo-random n up to NMAX
    u64 st=88172645463325252ULL;
    for(int a=1;(1<<a)<=NMAX;a++){ int c[]={(1<<a)-1,(1<<a),(1<<a)+1,(1<<a)-2,(1<<a)-(1<<(a/2)),(1<<a)-1-(1<<(a/2))};
      for(int i=0;i<6;i++){ int n=c[i]; if(n<0||n>NMAX) continue; row(n,R,acc); int s=__builtin_popcount(n); cnt++;
        for(int r=2;r<=R;r+=2){ int val=acc[r]?__builtin_ctzll(acc[r]):64; if(val!=s){bad++; printf("EVEN FAIL n=%d r=%d\n",n,r);} } } }
    for(int t=0;t<mode;t++){ st^=st<<13; st^=st>>7; st^=st<<17; int n=st%(u64)(NMAX+1); row(n,R,acc); int s=__builtin_popcount(n); cnt++;
      for(int r=2;r<=R;r+=2){ int val=acc[r]?__builtin_ctzll(acc[r]):64; if(val!=s){bad++; printf("EVEN FAIL n=%d r=%d\n",n,r);} } }
  }
  printf("mode=%d NMAX=%d R=%d rows=%ld even_failures=%ld odd_rule_failures=%ld odd_with_v<s=%ld\n",mode,NMAX,R,cnt,bad,oddrule_bad,odd_lt);
}
