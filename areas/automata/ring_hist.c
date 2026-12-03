// Ring statistics of elementary CA: functional graph on 2^n states.
// usage: ring <rule> <nmin> <nmax>
// output per n: n goe cyc ncycles ndistinct longest maxtrans seedtrans seedperiod fixed
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
static inline uint32_t step(uint32_t s, int n, int rule){
    uint32_t mask=(n==32)?0xffffffffu:((1u<<n)-1);
    uint32_t l=((s<<1)|(s>>(n-1)))&mask;   // bit i of l = cell i-1  (left neighbour)
    uint32_t r=((s>>1)|(s<<(n-1)))&mask;   // bit i of r = cell i+1
    uint32_t out=0;
    for(int p=0;p<8;p++) if((rule>>p)&1){
        uint32_t a=(p&4)?l:~l, b=(p&2)?s:~s, c=(p&1)?r:~r;
        out|=a&b&c;
    }
    return out&mask;
}
int cmp(const void*a,const void*b){uint32_t x=*(uint32_t*)a,y=*(uint32_t*)b;return x<y?-1:x>y;}
int main(int argc,char**argv){
    int rule=atoi(argv[1]),nmin=atoi(argv[2]),nmax=atoi(argv[3]);
    for(int n=nmin;n<=nmax;n++){
        uint64_t N=1ull<<n;
        uint32_t*succ=malloc(4*N),*deg=calloc(N,4),*q=malloc(4*N);
        uint32_t*h=calloc(N,4);
        for(uint64_t s=0;s<N;s++){succ[s]=step((uint32_t)s,n,rule);}
        for(uint64_t s=0;s<N;s++)deg[succ[s]]++;
        uint64_t goe=0,qh=0,qt=0,fixed=0;
        for(uint64_t s=0;s<N;s++){if(!deg[s]){q[qt++]=s;goe++;} if(succ[s]==s)fixed++;}
        while(qh<qt){uint32_t s=q[qh++];uint32_t t=succ[s];if(h[t]<h[s]+1)h[t]=h[s]+1;if(--deg[t]==0)q[qt++]=t;}
        uint64_t cyc=N-qt;
        // cycles: deg>0 nodes are on cycles
        uint32_t maxtrans=0;uint64_t ncycles=0;uint32_t longest=0;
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
        qsort(lens,nl,4,cmp); if(getenv("HIST")){size_t i=0;printf("hist n=%d:",n);while(i<nl){size_t j=i;while(j<nl&&lens[j]==lens[i])j++;printf(" %u^%zu",lens[i],j-i);i=j;}printf("\n");}
        uint64_t nd=0;for(size_t i=0;i<nl;i++)if(i==0||lens[i]!=lens[i-1])nd++;
        // seed
        uint32_t s=1,tr=0;while(!deg[s]){s=succ[s];tr++;}
        uint32_t per=0,t=s;do{t=succ[t];per++;}while(t!=s);
        printf("%d %d %llu %llu %llu %llu %u %u %u %u %llu\n",rule,n,(unsigned long long)goe,(unsigned long long)cyc,(unsigned long long)ncycles,(unsigned long long)nd,longest,maxtrans,tr,per,(unsigned long long)fixed);
        fflush(stdout);
        free(succ);free(deg);free(q);free(h);free(lens);
    }
    return 0;
}
