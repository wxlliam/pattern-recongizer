/* Direct generator for the class C_n = Av_n(23-1, 32-1) (no adjacent pair followed later by an entry below both).
   Structure used: the smallest remaining value must be placed first or second among the remaining positions, so
   sigma = m.tau  or  sigma = a.m.tau  (m = min of the remaining values); this gives |C_n| = |C_{n-1}| + (n-1)|C_{n-2}|.
   For each n prints: size, number of n-cycles, derangements, total number of cycles of each length 1..n, even permutations,
   members with exactly k fixed points (k = 0..3).  usage: invclass N */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 24
static int n; static int w[MAXN];
static long long all, cyc, der, even, clen[MAXN+1], fixk[MAXN+1], twok[MAXN+1];
static void leaf(void){
  all++;
  unsigned vis=0; int ncyc=0, fix=0, two=0;
  for(int i=0;i<n;i++) if(!(vis>>i&1)){ int j=i,l=0; while(!(vis>>j&1)){vis|=1u<<j;j=w[j];l++;} clen[l]++; ncyc++; if(l==1)fix++; if(l==2)two++; }
  if(ncyc==1)cyc++;
  if(fix==0)der++;
  fixk[fix]++; twok[two]++;
  if(((n-ncyc)&1)==0)even++;
}
static void gen(unsigned R,int pos){
  if(!R){leaf();return;}
  int m=__builtin_ctz(R);
  w[pos]=m; gen(R&~(1u<<m),pos+1);
  unsigned S=R&~(1u<<m);
  for(unsigned T=S;T;T&=T-1){ int a=__builtin_ctz(T); w[pos]=a; w[pos+1]=m; gen(S&~(1u<<a),pos+2); }
}
int main(int argc,char**argv){
  int N=atoi(argv[1]); int n0=argc>2?atoi(argv[2]):1;
  for(n=n0;n<=N;n++){
    all=cyc=der=even=0; memset(clen,0,sizeof clen); memset(fixk,0,sizeof fixk); memset(twok,0,sizeof twok);
    gen((1u<<n)-1,0);
    printf("n=%d all=%lld cyc=%lld der=%lld even=%lld clen=",n,all,cyc,der,even);
    for(int l=1;l<=n;l++)printf("%lld%s",clen[l],l<n?",":"");
    printf(" fixk=");for(int k=0;k<=5&&k<=n;k++)printf("%lld%s",fixk[k],k<5&&k<n?",":"");
    printf(" twok=");for(int k=0;k<=5&&2*k<=n;k++)printf("%lld%s",twok[k],k<5&&2*k+2<=n?",":"");
    printf("\n"); fflush(stdout);
  }
  return 0;
}
