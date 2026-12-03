// Kill test: for r = 2..R, is b_r(n) == flipF_r(n+2) - 1 for all n with n+2 in a complete level <= N ?
//  F_r(0)=0, F_r(n) = n - F_r^(r)(n-1).  Tree: root 1, parent of n>=2 is F_r(n).  Levels are intervals of labels.
//  flipF_r(m) = mir(F_r(mir(m))) where mir reverses the labels inside each level  (flipF_r(1) = 1).
//  b_r(i) = i (i<=r),  b_r(n) = b_r(b_r(n-2)) + b_r(n-1-b_r(n-2)).
#include <stdio.h>
#include <stdlib.h>
int main(int argc,char**argv){
  long N=atol(argv[1]); int R=atoi(argv[2]);
  int *b=malloc((N+3)*4),*F=malloc((N+3)*4),*lev=malloc((N+3)*4); long *s=malloc(100000*8),*e=malloc(100000*8);
  for(int r=2;r<=R;r++){
    F[0]=0; for(long n=1;n<=N;n++){ long x=n-1; for(int k=0;k<r;k++) x=F[x]; F[n]=n-x; }
    lev[1]=0; s[0]=e[0]=1; int L=0;
    for(long n=2;n<=N;n++){ lev[n]=lev[F[n]]+1; if(lev[n]>L){L=lev[n]; s[L]=n;} e[L]=n; }
    long lim=s[L]-1;   // last complete level ends here
    for(int i=1;i<=r;i++) b[i]=i;
    long bad=0;
    for(long n=r+1;n+2<=lim;n++){ long i1=b[n-2], i2=n-1-b[n-2]; if(i1<1||i1>=n||i2<1||i2>=n){bad=-n;break;} b[n]=b[i1]+b[i2]; }
    long checked=0;
    for(long n=1;n+2<=lim&&!bad;n++){ long m=n+2; long mm=s[lev[m]]+e[lev[m]]-m; long p=F[mm]; long g=s[lev[p]]+e[lev[p]]-p;
      if(b[n]!=g-1){bad=n;break;} checked++; }
    printf("r=%d levels=%d complete to m=%ld: b_r(n)=flipF_r(n+2)-1 checked for n=1..%ld, first failure: %ld\n",r,L,lim,checked,bad);
    if(argc>3){ printf("  flipF_r(1..40): "); for(long m=1;m<=40;m++){ long mm=s[lev[m]]+e[lev[m]]-m; long p=m>1?F[mm]:1; printf("%ld,",m>1?s[lev[p]]+e[lev[p]]-p:1);} printf("\n  b_r(1..40): "); for(int n=1;n<=40;n++) printf("%d,",b[n]); printf("\n"); }
  }
}
