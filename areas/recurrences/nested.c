// Nested (meta-Fibonacci) recurrence grid.  Usage: nested N < specs > out
// spec line: tag kind k  s1 p1 ... sk pk  conv  r ic1..icr
// kind 0: a(n) = sum_i a(n - s_i - a(n - p_i))
// kind 1: a(n) = a(a(n-p1) - s1) + sum_{i>=2} a(n - s_i - a(n - p_i))   (Conway type)
// conv 0: strict (any index outside 1..n-1 kills); conv 1: a(m)=0 for m<=0, index >= n kills
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int argc,char**argv){
  long N=atol(argv[1]); int *a=malloc((N+2)*sizeof(int));
  char tag[256]; int kind,k,s[8],p[8],conv,r;
  while(scanf("%255s %d %d",tag,&kind,&k)==3){
    for(int i=0;i<k;i++) scanf("%d %d",&s[i],&p[i]);
    scanf("%d %d",&conv,&r);
    for(int i=1;i<=r;i++) scanf("%d",&a[i]);
    long death=0; int mind=1<<30,maxd=-(1<<30);
    for(int i=2;i<=r;i++){int d=a[i]-a[i-1]; if(d<mind)mind=d; if(d>maxd)maxd=d;}
    for(long n=r+1;n<=N;n++){
      long tot=0; int ok=1;
      for(int i=0;i<k;i++){
        long j=n-p[i]; long v;
        if(j<=0){ if(conv==0){ok=0;break;} v=0; } else v=a[j];
        long m = (kind==1 && i==0) ? v - s[i] : n - s[i] - v;
        if(m>=n){ok=0;break;}
        if(m<=0){ if(conv==0){ok=0;break;} }
        else tot+=a[m];
      }
      if(!ok || tot>2000000000L || tot< -2000000000L){death=n;break;}
      a[n]=(int)tot; int d=a[n]-a[n-1]; if(d<mind)mind=d; if(d>maxd)maxd=d;
    }
    long L=death?death-1:N;
    printf("%s;%ld;%d;%d;",tag,death,mind,maxd);
    for(long n=1;n<=L&&n<=150;n++) printf("%d,",a[n]);
    printf(";");
    for(long n=1;n<=L;n*=2) printf("%d,",a[n]);
    printf(";");
    for(long n=3;n<=L;n*=2) printf("%d,",a[n]);
    printf(";");
    if(mind>=0){ // frequency sequence of values
      int cnt=0,c=0; int cur=a[1];
      for(long n=1;n<=L&&cnt<80;n++){ if(a[n]==cur)c++; else {printf("%d:%d,",cur,c);cnt++;cur=a[n];c=1;} }
    }
    printf(";%d,%d,%d\n", L>=100000?a[100000]:-1, L>=500000?a[500000]:-1, L>=1000000?a[1000000]:-1);
  }
  return 0;
}
