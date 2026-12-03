/* Wave-2 cycle-structure census of pattern classes (S3-patterns).
   stdin: one job per line:  N NSQ pat [pat ...]
     N   = largest size; NSQ = largest size at which the (slow) tests "square in class"/"inverse in class" are made
     pat = vincular pattern on digits 1..k, '-' between letters that need NOT be adjacent (1-2-3 classical, 123 consecutive)
   stdout: pats|stat: a(1),...,a(N)
   Permutations are built by appending a last entry (earlier entries >= it are shifted up), so every node of the
   search tree is a member of the class; statistics are taken at every node. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 22
#define NF 20
typedef struct { int L; int v[6]; int adj[6]; } Pat;
static Pat pats[8]; static int npat;
static long long cnt[NF][MAXN+1];
static int N, NSQ;
static int stk[MAXN+2][MAXN+2];
static const char*fname[NF]={"all","cyc","der","invol","totfix","totcyc","totexc","sq","inv","ord3","maxord",
  "fix1","fix2","issq","even","fpfinv","tot2cyc","cyc2","ord4","no12"};

static int rec(const int*w,const Pat*p,int idx,int*pos){
  if(idx<0) return 1;
  int hi=pos[idx+1]-1; if(hi<idx) return 0;
  int lo=p->adj[idx]?hi:idx;
  for(int i=hi;i>=lo;i--){
    int ok=1,a=w[i],pa=p->v[idx];
    for(int j=idx+1;j<p->L;j++){int b=w[pos[j]],pb=p->v[j];
      if((pa<pb)!=(a<b)){ok=0;break;}}
    if(ok){pos[idx]=i; if(rec(w,p,idx-1,pos)) return 1;}
  }
  return 0;
}
static int ends_at(const int*w,int k,const Pat*p){int pos[6];pos[p->L-1]=k;return rec(w,p,p->L-2,pos);}
static int bad_last(const int*w,int k){for(int q=0;q<npat;q++) if(ends_at(w,k,&pats[q])) return 1; return 0;}
static int contains_any(const int*w,int n){
  for(int q=0;q<npat;q++) for(int k=pats[q].L-1;k<n;k++) if(ends_at(w,k,&pats[q])) return 1; return 0;}
static long long gcdll(long long a,long long b){while(b){long long t=a%b;a=b;b=t;}return a;}

static void leaf(const int*w,int k){
  cnt[0][k]++;
  int vis[MAXN]={0},ncyc=0,fix=0,exc=0,c2=0; int lenc[MAXN+2]; memset(lenc,0,sizeof lenc);
  long long ord=1;
  for(int i=0;i<k;i++){ if(w[i]==i)fix++; else if(w[i]>i)exc++;
    if(!vis[i]){ncyc++;int j=i,l=0;while(!vis[j]){vis[j]=1;j=w[j];l++;} lenc[l]++; ord=ord/gcdll(ord,l)*l;}}
  c2=lenc[2];
  if(ncyc==1)cnt[1][k]++;
  if(fix==0)cnt[2][k]++;
  if(ord<=2)cnt[3][k]++;
  cnt[4][k]+=fix; cnt[5][k]+=ncyc; cnt[6][k]+=exc;
  if(ord==1||ord==3)cnt[9][k]++;
  if(ord>cnt[10][k])cnt[10][k]=ord;
  if(fix==1)cnt[11][k]++;
  if(fix==2)cnt[12][k]++;
  int issq=1; for(int l=2;l<=k;l+=2) if(lenc[l]&1){issq=0;break;}
  if(issq)cnt[13][k]++;
  if(((k-ncyc)&1)==0)cnt[14][k]++;
  if(ord<=2&&fix==0)cnt[15][k]++;
  cnt[16][k]+=c2;
  if(ncyc==2)cnt[17][k]++;
  if(ord==1||ord==2||ord==4)cnt[18][k]++;
  if(fix==0&&c2==0)cnt[19][k]++;
  if(k<=NSQ){
    int s[MAXN];
    for(int i=0;i<k;i++)s[i]=w[w[i]];
    if(!contains_any(s,k))cnt[7][k]++;
    for(int i=0;i<k;i++)s[w[i]]=i;
    if(!contains_any(s,k))cnt[8][k]++;
  }
}
static void dfs(int k){
  int*w=stk[k];
  if(k>0)leaf(w,k);
  if(k==N)return;
  int*c=stk[k+1];
  for(int v=0;v<=k;v++){
    for(int i=0;i<k;i++)c[i]=w[i]+(w[i]>=v);
    c[k]=v;
    if(!bad_last(c,k))dfs(k+1);
  }
}
int main(void){
  char line[1024];
  while(fgets(line,sizeof line,stdin)){
    char*tok=strtok(line," \n"); if(!tok)continue;
    N=atoi(tok); NSQ=atoi(strtok(NULL," \n")); npat=0; char names[512]="";
    while((tok=strtok(NULL," \n"))){
      Pat*p=&pats[npat++]; p->L=0; memset(p->adj,0,sizeof p->adj); int gap=0;
      for(char*s=tok;*s;s++){ if(*s=='-'){gap=1;continue;}
        if(p->L>0)p->adj[p->L-1]=!gap; p->v[p->L++]=*s-'0'; gap=0;}
      if(names[0])strcat(names,","); strcat(names,tok);
    }
    memset(cnt,0,sizeof cnt);
    dfs(0);
    for(int f=0;f<NF;f++){
      int top=(f==7||f==8)?(NSQ<N?NSQ:N):N;
      printf("%s|%s:",names,fname[f]);
      for(int n=1;n<=top;n++)printf("%s%lld",n>1?",":" ",cnt[f][n]);
      printf("\n");
    }
    fflush(stdout);
  }
  return 0;
}
