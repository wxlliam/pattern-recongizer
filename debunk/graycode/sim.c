// Independent simulator: 3-colour totalistic CA, table f[0..6], arbitrary seed.
// usage: sim N f0..f6 seed(string of digits) mode
// prints per step: n T(n) N1 N2   (mode 0) ; only checks claim (mode 1)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
int main(int argc,char**argv){
  long N=atol(argv[1]); uint8_t f[8]; for(int i=0;i<7;i++)f[i]=atoi(argv[2+i]);
  const char*seed=argv[9]; int mode=atoi(argv[10]);
  long L=strlen(seed); long W=2*N+L+4;
  uint8_t*a=calloc(W+2,1),*b=calloc(W+2,1);
  for(long i=0;i<L;i++)a[N+2+i]=seed[i]-'0';
  long bad=0;
  for(long n=0;n<=N;n++){
    long lo=N+2-n, hi=N+2+L-1+n; long c1=0,c2=0;
    for(long i=lo;i<=hi;i++){c1+=(a[i]==1);c2+=(a[i]==2);}
    long T=c1+2*c2;
    if(mode==0)printf("%ld %ld %ld %ld\n",n,T,c1,c2);
    else { unsigned long g=0,x=n; while(x){g^=x;x>>=1;} if(T!=(long)(2*g+1)){bad++; if(bad<5)printf("MISMATCH n=%ld T=%ld expect=%lu\n",n,T,2*g+1);} }
    if(n==N)break;
    for(long i=lo-1;i<=hi+1;i++) b[i]=f[a[i-1]+a[i]+a[i+1]];
    uint8_t*t=a;a=b;b=t;
  }
  if(mode==1)printf("checked n=0..%ld mismatches=%ld\n",N,bad);
  return 0;}
