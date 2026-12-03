// Independent check of: b_r(n) = flipF_r(n+2) - 1.
// Written from the formal statement only.
// F_r(0)=0, F_r(n)=n-F_r^{(r)}(n-1). Tree: parent(n)=F_r(n) for n>=2, root 1.
// Levels computed directly from depth (depth(n)=depth(F(n))+1), NOT from a level-size recurrence.
// usage: check r N [verbose]
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
int main(int argc,char**argv){
  int r=atoi(argv[1]); long N=atol(argv[2]); int verbose=argc>3;
  int32_t *F=malloc((N+2)*sizeof(int32_t));
  int32_t *dep=malloc((N+2)*sizeof(int32_t));
  int32_t *g=malloc((N+2)*sizeof(int32_t));
  int32_t *b=malloc((N+2)*sizeof(int32_t));
  F[0]=0;
  for(long n=1;n<=N;n++){ long x=n-1; for(int i=0;i<r;i++) x=F[x]; F[n]=n-x; }
  // sanity: F nondecreasing with steps 0/1, F(n)<n for n>=2
  for(long n=1;n<=N;n++){ int d=F[n]-F[n-1]; if(d<0||d>1){printf("F not slow at %ld\n",n);return 1;} if(n>=2&&F[n]>=n){printf("F(n)>=n at %ld\n",n);return 1;} }
  dep[1]=0;
  long maxd=0;
  for(long n=2;n<=N;n++){ dep[n]=dep[F[n]]+1; if(dep[n]<dep[n-1]){printf("depth not monotone at %ld\n",n);return 1;} if(dep[n]>maxd)maxd=dep[n]; }
  // level boundaries
  long *s=calloc(maxd+2,sizeof(long)),*e=calloc(maxd+2,sizeof(long));
  for(long n=1;n<=N;n++){ if(n==1||dep[n]!=dep[n-1]) s[dep[n]]=n; e[dep[n]]=n; }
  // last level is incomplete: only use complete levels
  long M=e[maxd-1]; // last label in a complete level
  g[1]=1;
  for(long m=2;m<=M;m++){ int d=dep[m]; long mm=s[d]+e[d]-m; long p=F[mm]; int dp=dep[p]; g[m]=(int32_t)(s[dp]+e[dp]-p); }
  if(verbose){ printf("r=%d levels:",r); for(int d=0;d<=maxd&&d<12;d++)printf(" [%ld,%ld]",s[d],e[d]); printf("\nF:"); for(int n=0;n<=30;n++)printf(" %d",F[n]); printf("\nflipF:"); for(int n=1;n<=40&&n<=M;n++)printf(" %d",g[n]); printf("\n"); }
  // b
  long bad=0, first=-1;
  for(long n=1;n<=M-2;n++){
    if(n<=r) b[n]=n; else {
      long a=b[n-2]; long i1=a, i2=n-1-a;
      if(i1<1||i1>=n||i2<1||i2>=n){ printf("r=%d: b ill-defined at n=%ld (b(n-2)=%ld)\n",r,n,a); return 2; }
      b[n]=b[i1]+b[i2];
    }
    if(b[n]!=g[n+2]-1){ bad++; if(first<0){first=n; printf("r=%d MISMATCH n=%ld b=%d flipF(n+2)-1=%d\n",r,n,b[n],g[n+2]-1);} }
  }
  // direct recurrence check on g: g(n) = g(g(n-2)+1) + g(n-g(n-2)) - 1 for n>=r+3; find smallest n0 from which it holds, and all failures below
  long gbad=0; long lastfail=0;
  for(long n=4;n<=M;n++){ long a=g[n-2]; long i1=a+1,i2=n-a; if(i1<1||i2<1||i1>M||i2>M){gbad++;lastfail=n;continue;} if(g[n]!=g[i1]+g[i2]-1){gbad++;lastfail=n; if(verbose)printf("  g-rec fails at n=%ld\n",n);} }
  printf("r=%d N=%ld complete-through M=%ld depth=%ld : b-mismatches=%ld (first %ld); g-recurrence failures for n>=4: %ld (last at n=%ld; claim says none for n>=%d)\n",r,N,M,maxd,bad,first,gbad,lastfail,r+3);
  return 0;
}
