// Stronger statement test: multiset over x of the occurrence-set history (O(x),O(Gx),...,O(G^T x)) depends only on AC(B)?
// Also checks the creation lemma: t in O(Gx)\O(x) only if O(x) ∩ [t+1,t+r] = {t+k} with k in (AC\{0}) ∪ {r}.
// Usage: occhash r n T  -> per word: r n B AC sumhash xorhash lemma_violations
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef uint32_t u32; typedef uint64_t u64;
static int n, r; static u32 mask;
static inline u32 rotr(u32 x,int k){ k%=n; if(!k) return x; return ((x>>k)|(x<<(n-k)))&mask; }
static inline u32 rotl(u32 x,int k){ k%=n; if(!k) return x; return ((x<<k)|(x>>(n-k)))&mask; }
static inline u64 mix(u64 z){ z+=0x9e3779b97f4a7c15ULL; z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL; z=(z^(z>>27))*0x94d049bb133111ebULL; return z^(z>>31); }
int main(int argc,char**argv){
  r=atoi(argv[1]); n=atoi(argv[2]); int T=atoi(argv[3]); u64 N=1ULL<<n; mask=(u32)(N-1);
  for(long Bi=1L<<(r-1); Bi<(1L<<r); Bi++){
    int b[40]; for(int k=1;k<=r;k++) b[k]=(Bi>>(r-k))&1;
    u32 ac=0; for(int k=0;k<r;k++){ int ok=1; for(int i=1;i+k<=r;i++) if(b[i+k]!=b[i]){ok=0;break;} if(ok) ac|=1u<<k; }
    u64 sum=0, xr=0, viol=0;
    for(u64 x0=0;x0<N;x0++){
      u32 x=(u32)x0; u64 h=0; u32 prevO=0; int have=0;
      for(int t=0;t<=T;t++){
        // O bit s set iff B at s..s+r-1: bit s of m' where m'(s)= AND_k [x_{s+k-1}=b_k]
        u32 O=mask; for(int k=1;k<=r;k++){ u32 y=rotr(x,k-1); O &= b[k]? y : (~y&mask); }
        if(have){ u32 created = O & ~prevO; 
          for(int s=0;s<n;s++) if((created>>s)&1){ int cnt=0,kk=0; for(int k=1;k<=r;k++) if((prevO>>((s+k)%n))&1){cnt++;kk=k;} if(cnt!=1 || !(kk==r || ((ac>>kk)&1))) viol++; }
          // survivors: t in prevO survives iff prevO ∩ [t+1,t+r] empty
          for(int s=0;s<n;s++) if((prevO>>s)&1){ int cnt=0; for(int k=1;k<=r;k++) if((prevO>>((s+k)%n))&1) cnt++; if(((O>>s)&1) != (cnt==0)) viol++; }
        }
        h=mix(h^O); prevO=O; have=1;
        x ^= rotr(O,1) ; // flip cell s-1 for s in O: bit (s-1) set  => rotate right by 1 (bit s -> bit s-1)
      }
      u64 m=mix(h); sum+=m; xr^=mix(m);
    }
    printf("%d %d %ld %u %016llx %016llx %llu\n",r,n,Bi,ac,(unsigned long long)sum,(unsigned long long)xr,(unsigned long long)viol);
  }
  return 0;
}
