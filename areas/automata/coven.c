// Coven toggle maps on rings: G_B(x)_i = x_i XOR [x_{i+1..i+r} == B].  B given as a 0/1 string b_1..b_r.
// usage: coven <B> <nmin> <nmax>
// output per n: B n goe cyc ncycles longest maxtrans fixed hash   (hash = FNV of the sorted cycle-length list)
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
int cmp(const void*a,const void*b){uint32_t x=*(uint32_t*)a,y=*(uint32_t*)b;return x<y?-1:x>y;}
int main(int argc,char**argv){
    const char*B=argv[1];int r=strlen(B),nmin=atoi(argv[2]),nmax=atoi(argv[3]);
    for(int n=nmin;n<=nmax;n++){
        uint64_t N=1ull<<n;uint32_t mask=(uint32_t)(N-1);
        uint32_t*succ=malloc(4*N),*deg=calloc(N,4),*q=malloc(4*N),*h=calloc(N,4);
        for(uint64_t s=0;s<N;s++){
            uint32_t x=(uint32_t)s,t=mask;
            for(int j=1;j<=r;j++){uint32_t sh=((x>>j)|(x<<(n-j)))&mask; t&=(B[j-1]=='1')?sh:~sh;}
            succ[s]=x^(t&mask);
        }
        for(uint64_t s=0;s<N;s++)deg[succ[s]]++;
        uint64_t goe=0,qh=0,qt=0,fixed=0;
        for(uint64_t s=0;s<N;s++){if(!deg[s]){q[qt++]=s;goe++;} if(succ[s]==s)fixed++;}
        while(qh<qt){uint32_t s=q[qh++],t=succ[s];if(h[t]<h[s]+1)h[t]=h[s]+1;if(--deg[t]==0)q[qt++]=t;}
        uint64_t cyc=N-qt,ncycles=0;uint32_t maxtrans=0,longest=0;
        uint32_t*lens=NULL;size_t nl=0,cap=0;
        for(uint64_t s=0;s<N;s++) if(deg[s]){
            if(h[s]>maxtrans)maxtrans=h[s];
            if(deg[s]!=0xffffffffu){
                uint32_t len=0,t=s;
                do{deg[t]=0xffffffffu;t=succ[t];len++;}while(t!=s);
                ncycles++;if(len>longest)longest=len;
                if(nl==cap){cap=cap?cap*2:1024;lens=realloc(lens,4*cap);}
                lens[nl++]=len;
            }
        }
        qsort(lens,nl,4,cmp);
        uint64_t hash=1469598103934665603ull;
        for(size_t i=0;i<nl;i++){hash^=lens[i];hash*=1099511628211ull;}
        printf("%s %d %llu %llu %llu %u %u %llu %016llx\n",B,n,(unsigned long long)goe,(unsigned long long)cyc,(unsigned long long)ncycles,longest,maxtrans,(unsigned long long)fixed,(unsigned long long)hash);
        fflush(stdout);
        free(succ);free(deg);free(q);free(h);free(lens);
    }
    return 0;
}
