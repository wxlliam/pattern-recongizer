// Dump one nested-recurrence sequence a(1..L) as raw int32 to a file.
// Usage: nested_dump N outfile kind k s1 p1 ... sk pk conv r ic1..icr     (same conventions as nested.c)
#include <stdio.h>
#include <stdlib.h>
int main(int argc,char**argv){
  long N=atol(argv[1]); int *a=malloc((N+2)*sizeof(int)); int ai=3;
  int kind=atoi(argv[ai++]),k=atoi(argv[ai++]),s[8],p[8];
  for(int i=0;i<k;i++){s[i]=atoi(argv[ai++]);p[i]=atoi(argv[ai++]);}
  int conv=atoi(argv[ai++]),r=atoi(argv[ai++]);
  for(int i=1;i<=r;i++) a[i]=atoi(argv[ai++]);
  long death=0;
  for(long n=r+1;n<=N;n++){
    long tot=0; int ok=1;
    for(int i=0;i<k;i++){
      long j=n-p[i]; long v;
      if(j<=0){ if(conv==0){ok=0;break;} v=0; } else v=a[j];
      long m = (kind==1 && i==0) ? v - s[i] : n - s[i] - v;
      if(m>=n){ok=0;break;}
      if(m<=0){ if(conv==0){ok=0;break;} } else tot+=a[m];
    }
    if(!ok||tot>2000000000L||tot< -2000000000L){death=n;break;}
    a[n]=(int)tot;
  }
  long L=death?death-1:N;
  FILE*f=fopen(argv[2],"wb"); fwrite(a+1,sizeof(int),L,f); fclose(f);
  printf("%ld %ld\n",L,death);
  return 0;
}
