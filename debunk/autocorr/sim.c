// Independent simulator for G_B on Z_n. Usage: sim r n [Bint|-1 for all] 
// B given as integer whose binary expansion of length r (MSB first) is b_1..b_r.
// Output per word: one line with r n B AC | leaves | ncyc | maxh | CYC len:count,... | PER p:points | INDEG d:count | HEIGHT h:count
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef uint32_t u32; typedef uint64_t u64;
static int n, r; static u32 mask;
static inline u32 rotr(u32 x,int k){ k%=n; if(!k) return x; return ((x>>k)|(x<<(n-k)))&mask; }
static u32 step(u32 x, const int *b){
  u32 m=mask;
  for(int k=1;k<=r;k++){ u32 y=rotr(x,k); m &= b[k]? y : (~y&mask); }
  return x^m;
}
int main(int argc,char**argv){
  r=atoi(argv[1]); n=atoi(argv[2]); long only= argc>3? atol(argv[3]):-1;
  int detail = argc>4? atoi(argv[4]):1;
  u64 N=1ULL<<n; mask=(u32)(N-1);
  u32 *f=malloc(N*4), *deg=malloc(N*4), *ord=malloc(N*4); 
  uint16_t *h=malloc(N*2);
  u64 *cyc=calloc(N+1>1<<24? 1<<24: N+1, 8); u64 cyccap = (N+1>1<<24? 1<<24: N+1);
  for(long Bi=0; Bi<(1L<<r); Bi++){
    if(only>=0 && Bi!=only) continue;
    int b[40]; for(int k=1;k<=r;k++) b[k]=(Bi>>(r-k))&1;
    u32 ac=0; for(int k=0;k<r;k++){ int ok=1; for(int i=1;i+k<=r;i++) if(b[i+k]!=b[i]){ok=0;break;} if(ok) ac|=1u<<k; }
    memset(deg,0,N*4);
    for(u64 x=0;x<N;x++){ u32 y=step((u32)x,b); f[x]=y; deg[y]++; }
    // indegree histogram
    u64 ih[64]; memset(ih,0,sizeof ih); for(u64 x=0;x<N;x++){ ih[deg[x]<63?deg[x]:63]++; }
    u64 leaves=ih[0];
    // Kahn
    u64 head=0, tail=0;
    for(u64 x=0;x<N;x++) if(deg[x]==0) ord[tail++]=(u32)x;
    while(head<tail){ u32 x=ord[head++]; u32 y=f[x]; if(--deg[y]==0) ord[tail++]=y; }
    u64 ncyc=N-tail;
    // heights
    memset(h,0,N*2);
    u64 hh[4096]; memset(hh,0,sizeof hh); int maxh=0;
    for(u64 i=tail;i-->0;){ u32 x=ord[i]; int v=h[f[x]]+1; h[x]=v; if(v>maxh) maxh=v; if(v<4096) hh[v]++; }
    hh[0]=ncyc;
    // cycles: deg>0 remaining are cyclic. mark visited via h = 0xFFFF
    printf("%d %d %ld %u | %llu | %llu | %d | CYC",r,n,Bi,ac,(unsigned long long)leaves,(unsigned long long)ncyc,maxh);
    // collect lengths
    u64 nl=0; u64 maxlen=0;
    // use ord tail region as scratch to list lengths
    u64 pos=tail;
    for(u64 x=0;x<N;x++) if(deg[x]>0 && h[x]==0){ u64 len=0; u32 y=(u32)x; do{ h[y]=0xFFFF; y=f[y]; len++; }while(y!=(u32)x); ord[pos++]=(u32)len; if(len>maxlen)maxlen=len; nl++; }
    // sort lengths
    int cmp(const void*a,const void*b_){ u32 A=*(u32*)a,B_=*(u32*)b_; return A<B_?-1:A>B_; }
    qsort(ord+tail,nl,4,cmp);
    for(u64 i=0;i<nl;){ u64 j=i; while(j<nl && ord[tail+j]==ord[tail+i]) j++; printf(" %u:%llu",ord[tail+i],(unsigned long long)(j-i)); i=j; }
    if(detail){
      printf(" | INDEG"); for(int d=0;d<64;d++) if(ih[d]) printf(" %d:%llu",d,(unsigned long long)ih[d]);
      printf(" | HEIGHT"); for(int v=0;v<=maxh && v<4096;v++) printf(" %d:%llu",v,(unsigned long long)hh[v]);
    }
    printf("\n");
  }
  return 0;
}
