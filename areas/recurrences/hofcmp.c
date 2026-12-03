// For r = 2..R and n <= N compare
//   a_r: a(n) = a(a(n-2)) + a(n-1-a(n-1)),  a(1..r) = 1
//   a2_r: same with a(n-1-a(n-2))
//   b_r: b(n) = b(b(n-2)) + b(n-1-b(n-2)),  b(i) = i for i <= r
//   F_r: F(0)=0, F(n) = n - F^r(n-1)   (r-fold iterate; r=2 Hofstadter G, r=3 Hofstadter H)
// prints: r, death flags, whether a==a2, whether a+b==n+1, min/max of b-F with first n attaining each, a(N), b(N)
#include <stdio.h>
#include <stdlib.h>
int main(int argc,char**argv){
  long N=atol(argv[1]); int R=atoi(argv[2]);
  int *a=malloc((N+2)*4),*a2=malloc((N+2)*4),*b=malloc((N+2)*4),*F=malloc((N+2)*4);
  for(int r=2;r<=R;r++){
    for(int i=1;i<=r;i++){a[i]=1;a2[i]=1;b[i]=i;}
    long bad=0,same=1,comp=1,slow=1;
    for(long n=r+1;n<=N;n++){
      long i1=a[n-2], i2=n-1-a[n-1]; if(i1<1||i1>=n||i2<1||i2>=n){bad=n;break;}
      a[n]=a[i1]+a[i2];
      i1=a2[n-2]; i2=n-1-a2[n-2]; if(i1<1||i1>=n||i2<1||i2>=n){bad=n;break;}
      a2[n]=a2[i1]+a2[i2];
      i1=b[n-2]; i2=n-1-b[n-2]; if(i1<1||i1>=n||i2<1||i2>=n){bad=n;break;}
      b[n]=b[i1]+b[i2];
      if(a[n]!=a2[n]&&same==1) same=-n;
      if(a[n]+b[n]!=n+1&&comp==1) comp=-n;
      int d=a[n]-a[n-1]; if((d<0||d>1)&&slow==1) slow=-n;
    }
    F[0]=0; long mn=1<<30,mx=-(1<<30),nmn=0,nmx=0;
    for(long n=1;n<=N;n++){ long x=n-1; for(int k=0;k<r;k++) x=F[x]; F[n]=n-x;
      if(bad&&n>=bad) continue;
      long d=b[n]-F[n]; if(d<mn){mn=d;nmn=n;} if(d>mx){mx=d;nmx=n;} }
    printf("r=%d dies=%ld a==a2:%ld a+b==n+1:%ld slow:%ld  b-F in [%ld,%ld] first at n=%ld,%ld  a(N)=%d b(N)=%d F(N)=%d\n",r,bad,same,comp,slow,mn,mx,nmn,nmx,a[N],b[N],F[N]);
    if(argc>3){ for(int n=1;n<=70;n++) printf("%d,",b[n]); printf("\n"); }
  }
}
