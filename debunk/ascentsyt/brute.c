// Brute force straight from the definition.
// mode 0: enumerate ALL ascent sequences of length n, test each complete word naively.
// mode 1: DFS with prefix pruning (containment is prefix-monotone), naive test of each new letter.
// Patterns selectable: cons = length of forbidden consecutive increasing run (3 => 012, 4 => 0123, 0 => none)
// vinc: 0 none, 1 = "02-1": w_i < w_k < w_{i+1}, k>i+1
//       2 = "1-02" : k<i, w_i < w_k < w_{i+1}
//       3 = "20-1": w_{i+1} < w_k < w_i, k>i+1   (descent then middle)
//       4 = "1-20": k<i, w_{i+1} < w_k < w_i
//       5 = "0-21"?? : classical-adjacent variant: k<i, w_k < w_{i+1} < w_i  (0-21)
//       6 = "01-2"?? not needed
//       7 = "12-0": w_k < w_i < w_{i+1}, k>i+1
//       8 = "0-12": k<i, w_k< w_i<w_{i+1}
//       9 = "10-2": w_{i+1}<w_i<w_k, k>i+1
//       10 = "21-0": w_k<w_{i+1}<w_i, k>i+1
//       11 = "01-2": w_i<w_{i+1}<w_k, k>i+1
//       12 = "2-01": k<i, w_i<w_{i+1}<w_k
//       13 = "2-10": k<i, w_{i+1}<w_i<w_k
//       14 = "0-21": k<i, w_k<w_{i+1}<w_i  (same as 5)
//       15 = "02-1" classical 021 pattern (non-adjacent): i<j<k w_i<w_k<w_j
#include <stdio.h>
#include <stdlib.h>
static int n, cons, vinc; static int w[64]; static unsigned long long cnt;
static int vtest(int a,int b,int c,int type){ // a=w_i,b=w_{i+1}, c=w_k ; returns 1 if pattern
  switch(type){
   case 1: case 2: return a<c && c<b;
   case 3: case 4: return b<c && c<a;
   case 7: case 8: return c<a && a<b;
   case 9: case 13: return b<a && a<c;
   case 10: case 5: case 14: return c<b && b<a;
   case 11: case 12: return a<b && b<c;
  } return 0; }
static int after(int type){ return type==1||type==3||type==7||type==9||type==10||type==11; }
static int bad_full(int len){
  if(cons){ int run=1; for(int i=1;i<len;i++){ if(w[i]>w[i-1]) {run++; if(run>=cons) return 1;} else run=1; } }
  if(vinc==15){ for(int i=0;i<len;i++)for(int j=i+1;j<len;j++)for(int k=j+1;k<len;k++) if(w[i]<w[k]&&w[k]<w[j]) return 1; return 0;}
  if(vinc){ for(int i=0;i+1<len;i++){ if(after(vinc)){ for(int k=i+2;k<len;k++) if(vtest(w[i],w[i+1],w[k],vinc)) return 1; }
       else { for(int k=0;k<i;k++) if(vtest(w[i],w[i+1],w[k],vinc)) return 1; } } }
  return 0; }
static void rec(int pos,int asc,int prune){
  if(pos==n){ if(prune || !bad_full(n)) cnt++; return; }
  for(int v=0; v<=asc+1; v++){ w[pos]=v;
    if(prune && bad_full(pos+1)) continue;
    rec(pos+1, asc+(v>w[pos-1]), prune); } }
int main(int argc,char**argv){ int mode=atoi(argv[1]); int nmax=atoi(argv[2]); cons=atoi(argv[3]); vinc=atoi(argv[4]);
  for(n=1;n<=nmax;n++){ cnt=0; w[0]=0; rec(1,0,mode); printf("%d %llu\n",n,cnt); fflush(stdout);} return 0; }
