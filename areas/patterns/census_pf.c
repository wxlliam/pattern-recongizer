/* Pattern-avoidance census generator (S3-patterns).
   stdin: one job per line:  TYPE N pat [pat ...]
   TYPE: I inversion sequences (0<=e_i<=i, 0-indexed), A ascent sequences, R restricted growth functions,
         C Cayley permutations, P permutations (pruned DFS, cycle-type filters), Q all permutations (powers tested).
   pat: vincular pattern, digits with '-' between NON-adjacent letters, e.g. 1-2-3 classical, 123 consecutive, 1-23.
   stdout: TYPE|pats|filter: a(1),...,a(N)
*/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 18
#define NF 12
typedef struct { int L; int v[6]; int adj[6]; } Pat;
static Pat pats[8]; static int npat;
static long long cnt[NF][MAXN+1];
static int N; static char type;
static int stk[MAXN+2][MAXN+2];

static int rec(const int*w,const Pat*p,int idx,int*pos){
  if(idx<0) return 1;
  int hi=pos[idx+1]-1; if(hi<idx) return 0;
  int lo=p->adj[idx]?hi:idx;
  for(int i=hi;i>=lo;i--){
    int ok=1,a=w[i],pa=p->v[idx];
    for(int j=idx+1;j<p->L;j++){int b=w[pos[j]],pb=p->v[j];
      if(((pa<pb)!=(a<b))||((pa==pb)!=(a==b))){ok=0;break;}}
    if(ok){pos[idx]=i; if(rec(w,p,idx-1,pos)) return 1;}
  }
  return 0;
}
static int ends_at(const int*w,int k,const Pat*p){int pos[6];pos[p->L-1]=k;return rec(w,p,p->L-2,pos);}
static int bad_last(const int*w,int k){for(int q=0;q<npat;q++) if(ends_at(w,k,&pats[q])) return 1; return 0;}
static int contains_any(const int*w,int n){
  for(int q=0;q<npat;q++) for(int k=pats[q].L-1;k<n;k++) if(ends_at(w,k,&pats[q])) return 1; return 0;}

static void leafP(const int*w,int k){
  cnt[0][k]++;
  int vis[MAXN]={0},ncyc=0,fix=0,invol=1,des=0;
  for(int i=0;i<k;i++){ if(w[i]==i)fix++; if(w[w[i]]!=i)invol=0; if(i+1<k&&w[i]>w[i+1])des++;
    if(!vis[i]){ncyc++;int j=i;while(!vis[j]){vis[j]=1;j=w[j];}}}
  if(ncyc==1)cnt[1][k]++;
  if(fix==0)cnt[2][k]++;
  if(invol)cnt[3][k]++;
  if(fix==1)cnt[4][k]++;
  if(ncyc==2)cnt[5][k]++;
  int s[MAXN],t[MAXN];
  for(int i=0;i<k;i++)s[i]=w[w[i]];
  if(!contains_any(s,k)){cnt[6][k]++;
    /* all powers */
    int ok=1; memcpy(t,s,sizeof(int)*k);
    for(;;){int id=1;for(int i=0;i<k;i++){t[i]=w[t[i]];} for(int i=0;i<k;i++)if(t[i]!=w[i]){id=0;break;}
      if(id)break; if(contains_any(t,k)){ok=0;break;}}
    if(ok)cnt[11][k]++;
  }
  for(int i=0;i<k;i++)s[w[i]]=i;
  if(!contains_any(s,k))cnt[7][k]++;
  cnt[8][k]+=fix; cnt[9][k]+=ncyc; cnt[10][k]+=des;
}
static void leafQ(const int*w,int k){
  int s[MAXN],t[MAXN],vis[MAXN]={0},ncyc=0,fix=0;
  for(int i=0;i<k;i++){ if(w[i]==i)fix++; if(!vis[i]){ncyc++;int j=i;while(!vis[j]){vis[j]=1;j=w[j];}}}
  for(int i=0;i<k;i++)s[i]=w[w[i]];
  for(int i=0;i<k;i++)t[i]=w[s[i]];
  int a2=!contains_any(s,k), a3=!contains_any(t,k);
  if(a2){cnt[0][k]++; if(ncyc==1)cnt[2][k]++; if(fix==0)cnt[3][k]++; if(a3)cnt[4][k]++;}
  if(a3){cnt[1][k]++; if(ncyc==1)cnt[5][k]++;}
}
static void dfs(int k){
  int*w=stk[k];
  if(k>0){ if(type=='P')leafP(w,k); else if(type=='Q')leafQ(w,k); else cnt[0][k]++; }
  if(k==N)return;
  int*c=stk[k+1];
  if(type=='K'){
    memcpy(c,w,sizeof(int)*k);
    for(int v=0;v<N;v++){c[k]=v; if(bad_last(c,k))continue;
      int ok=1; for(int t=v;t>=1&&ok;t--){int q=0;for(int i=0;i<=k;i++)if(c[i]>=t)q++; if(q>N-t)ok=0;}
      if(ok)dfs(k+1);}
  } else if(type=='I'||type=='A'||type=='R'){
    int top=0;
    if(type=='I')top=k;
    else if(k==0)top=0;
    else if(type=='A'){int a=0;for(int i=1;i<k;i++)if(w[i]>w[i-1])a++;top=a+1;}
    else {int m=0;for(int i=0;i<k;i++)if(w[i]>m)m=w[i];top=m+1;}
    memcpy(c,w,sizeof(int)*k);
    for(int v=0;v<=top;v++){c[k]=v; if(!bad_last(c,k))dfs(k+1);}
  } else {
    int m=0;for(int i=0;i<k;i++)if(w[i]+1>m)m=w[i]+1;
    if(type=='C'){ memcpy(c,w,sizeof(int)*k);
      for(int v=0;v<m;v++){c[k]=v; if(!bad_last(c,k))dfs(k+1);} }
    for(int v=0;v<=m;v++){
      for(int i=0;i<k;i++)c[i]=w[i]+(w[i]>=v);
      c[k]=v;
      if(type=='Q'||!bad_last(c,k))dfs(k+1);
    }
  }
}
int main(void){
  char line[1024];
  static const char*fP[NF]={"all","cyc","der","invol","fix1","cyc2","sq","inv","totfix","totcyc","totdes","pow"};
  static const char*fQ[NF]={"sq2","cube3","sq2cyc","sq2der","sq2cube3","cube3cyc"};
  while(fgets(line,sizeof line,stdin)){
    char*tok=strtok(line," \n"); if(!tok)continue; type=tok[0];
    N=atoi(strtok(NULL," \n")); npat=0; char names[512]="";
    while((tok=strtok(NULL," \n"))){
      Pat*p=&pats[npat++]; p->L=0; memset(p->adj,0,sizeof p->adj); int gap=0;
      for(char*s=tok;*s;s++){ if(*s=='-'){gap=1;continue;}
        if(p->L>0)p->adj[p->L-1]=!gap; p->v[p->L++]=*s-'0'; gap=0;}
      if(names[0])strcat(names,","); strcat(names,tok);
    }
    memset(cnt,0,sizeof cnt);
    if(type=='K'){ int NN=N; long long res[MAXN+1];
      for(N=1;N<=NN;N++){ cnt[0][N]=0; dfs(0); res[N]=cnt[0][N]; }
      N=NN; for(int n=1;n<=N;n++)cnt[0][n]=res[n];
    } else
    dfs(0);
    int nf=(type=='P')?NF:(type=='Q')?6:1;
    for(int f=0;f<nf;f++){
      printf("%c|%s|%s:",type,names,type=='P'?fP[f]:type=='Q'?fQ[f]:"all");
      for(int n=1;n<=N;n++)printf("%s%lld",n>1?",":" ",cnt[f][n]);
      printf("\n");
    }
    fflush(stdout);
  }
  return 0;
}
