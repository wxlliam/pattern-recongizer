// Finer statistics. Usage: sim2 r n [B|-1]
// per word: r n B AC | DEPTH k:count (k = longest preimage chain, noncyclic states) | JOINT L,h:count (states at height h in basin of a cycle of length L) | HD h,d:count joint height/depth for noncyclic
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef uint32_t u32; typedef uint64_t u64;
static int n, r; static u32 mask;
static inline u32 rotr(u32 x,int k){ k%=n; if(!k) return x; return ((x>>k)|(x<<(n-k)))&mask; }
static u32 step(u32 x, const int *b){ u32 m=mask; for(int k=1;k<=r;k++){ u32 y=rotr(x,k); m &= b[k]? y : (~y&mask);} return x^m; }
#define MH 1024
int main(int argc,char**argv){
  r=atoi(argv[1]); n=atoi(argv[2]); long only= argc>3? atol(argv[3]):-1;
  u64 N=1ULL<<n; mask=(u32)(N-1);
  u32 *f=malloc(N*4), *deg=malloc(N*4), *ord=malloc(N*4), *cl=malloc(N*4);
  uint16_t *h=malloc(N*2), *d=malloc(N*2);
  for(long Bi=0; Bi<(1L<<r); Bi++){
    if(only>=0 && Bi!=only) continue;
    int b[40]; for(int k=1;k<=r;k++) b[k]=(Bi>>(r-k))&1;
    u32 ac=0; for(int k=0;k<r;k++){ int ok=1; for(int i=1;i+k<=r;i++) if(b[i+k]!=b[i]){ok=0;break;} if(ok) ac|=1u<<k; }
    memset(deg,0,N*4); memset(d,0,N*2); memset(h,0,N*2); memset(cl,0,N*4);
    for(u64 x=0;x<N;x++){ u32 y=step((u32)x,b); f[x]=y; deg[y]++; }
    u64 head=0, tail=0;
    for(u64 x=0;x<N;x++) if(deg[x]==0) ord[tail++]=(u32)x;
    while(head<tail){ u32 x=ord[head++]; u32 y=f[x]; if(d[x]+1>d[y]) d[y]=d[x]+1; if(--deg[y]==0) ord[tail++]=y; }
    for(u64 x=0;x<N;x++) if(deg[x]>0 && cl[x]==0){ u32 len=0; u32 y=(u32)x; do{ y=f[y]; len++; }while(y!=(u32)x); do{ cl[y]=len; y=f[y]; }while(y!=(u32)x); }
    u64 dh[MH]; memset(dh,0,sizeof dh); static u64 hd[MH][MH]; memset(hd,0,sizeof hd);
    // joint (L,h): store in small hash: lengths list
    u32 Ls[4096]; int nL=0; static u64 J[4096][MH]; 
    for(int i=0;i<4096;i++) memset(J[i],0,sizeof J[i]);
    u32 lastL=0; int lastI=-1;
    #define IDX(L) ({ int ii; if((L)==lastL) ii=lastI; else { for(ii=0;ii<nL;ii++) if(Ls[ii]==(L)) break; if(ii==nL){ if(nL>=4096){fprintf(stderr,"too many L\n");exit(1);} Ls[nL++]=(L);} lastL=(L); lastI=ii;} ii; })
    for(u64 x=0;x<N;x++) if(deg[x]>0){ int ii=IDX(cl[x]); J[ii][0]++; }
    for(u64 i=tail;i-->0;){ u32 x=ord[i]; u32 y=f[x]; h[x]=h[y]+1; cl[x]=cl[y]; if(h[x]>=MH||d[x]>=MH){fprintf(stderr,"overflow\n");exit(1);} dh[d[x]]++; hd[h[x]][d[x]]++; int ii=IDX(cl[x]); J[ii][h[x]]++; }
    printf("%d %d %ld %u | DEPTH",r,n,Bi,ac);
    for(int k=0;k<MH;k++) if(dh[k]) printf(" %d:%llu",k,(unsigned long long)dh[k]);
    printf(" | JOINT");
    // sort Ls indices
    int idx[4096]; for(int i=0;i<nL;i++) idx[i]=i;
    for(int i=0;i<nL;i++) for(int j=i+1;j<nL;j++) if(Ls[idx[j]]<Ls[idx[i]]){int t=idx[i];idx[i]=idx[j];idx[j]=t;}
    for(int i=0;i<nL;i++) for(int k=0;k<MH;k++) if(J[idx[i]][k]) printf(" %u,%d:%llu",Ls[idx[i]],k,(unsigned long long)J[idx[i]][k]);
    printf(" | HD");
    for(int a=0;a<MH;a++) for(int c=0;c<MH;c++) if(hd[a][c]) printf(" %d,%d:%llu",a,c,(unsigned long long)hd[a][c]);
    printf("\n");
  }
  return 0;
}
