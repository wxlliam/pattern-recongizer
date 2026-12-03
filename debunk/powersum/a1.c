// Attack 1: v_2( sum_k C(n,k)^r ) vs popcount(n), all arithmetic mod 2^64 with
// C(n,k) = odd * 2^e tracked multiplicatively (independent of Pascal recurrence / bignums).
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef uint64_t u64;
static u64 inv64(u64 a){ u64 x=a; for(int i=0;i<6;i++) x*=2-a*x; return x; }
int main(int argc,char**argv){
  int N=atoi(argv[1]); int R=atoi(argv[2]); int lo=argc>3?atoi(argv[3]):0;
  u64 *invodd=malloc((N+2)*sizeof(u64)); int *v=malloc((N+2)*sizeof(int)); u64 *od=malloc((N+2)*sizeof(u64));
  for(int j=1;j<=N+1;j++){ int e=__builtin_ctz(j); v[j]=e; od[j]=j>>e; invodd[j]=inv64(od[j]); }
  long bad_even=0; long odd_ok[64]={0};
  u64 *acc=malloc((R+1)*sizeof(u64));
  for(int n=lo;n<=N;n++){
    for(int r=1;r<=R;r++) acc[r]=0;
    u64 o=1; int e=0;
    for(int k=0;k<=n;k++){
      if(k>0){ o*=od[n-k+1]; o*=invodd[k]; e+=v[n-k+1]-v[k]; }
      u64 p=1; 
      for(int r=1;r<=R;r++){ p*=o; long sh=(long)r*e; if(sh<64) acc[r]+=p<<sh; else if(e>0) break; }
    }
    int s=__builtin_popcount(n);
    for(int r=1;r<=R;r++){
      int val = acc[r]? __builtin_ctzll(acc[r]) : 64;
      if(r%2==0){ if(val!=s){ bad_even++; if(bad_even<20) printf("EVEN FAIL n=%d r=%d v=%d s=%d\n",n,r,val,s);} }
      else { if(val==s){ odd_ok[r]++; if(n<=40 && r<=9) printf("odd r=%d holds at n=%d (v=%d)\n",r,n,val);} }
    }
  }
  printf("N=%d R=%d bad_even=%ld\n",N,R,bad_even);
  for(int r=1;r<=R;r+=2) printf("odd r=%d: #n in [%d,%d] with v=s: %ld\n",r,lo,N,odd_ok[r]);
  return 0;
}
