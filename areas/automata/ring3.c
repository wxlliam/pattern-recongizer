// Ring statistics of 3-colour totalistic CA (radius 1): new cell = digit number (a+b+c) of code in base 3.
// usage: ring3 <code_lo> <code_hi> <nmin> <nmax>
// output per line: code n goe cyc ncycles ndistinct longest maxtrans fixed
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
int cmp(const void*a,const void*b){uint32_t x=*(uint32_t*)a,y=*(uint32_t*)b;return x<y?-1:x>y;}
int main(int argc,char**argv){
    int c0=atoi(argv[1]),c1=atoi(argv[2]),nmin=atoi(argv[3]),nmax=atoi(argv[4]);
    for(int code=c0;code<=c1;code++){
        int dg[7];{int c=code;for(int i=0;i<7;i++){dg[i]=c%3;c/=3;}}
        for(int n=nmin;n<=nmax;n++){
            uint32_t N=1;for(int i=0;i<n;i++)N*=3;
            uint32_t*succ=malloc(4*(size_t)N),*deg=calloc(N,4),*q=malloc(4*(size_t)N),*h=calloc(N,4);
            int a[32];
            for(uint32_t s=0;s<N;s++){
                uint32_t t=s;for(int i=0;i<n;i++){a[i]=t%3;t/=3;}
                uint32_t out=0;
                for(int i=n-1;i>=0;i--){int sm=a[(i+n-1)%n]+a[i]+a[(i+1)%n];out=out*3+dg[sm];}
                succ[s]=out;
            }
            for(uint32_t s=0;s<N;s++)deg[succ[s]]++;
            uint32_t goe=0,qh=0,qt=0,fixed=0;
            for(uint32_t s=0;s<N;s++){if(!deg[s]){q[qt++]=s;goe++;} if(succ[s]==s)fixed++;}
            while(qh<qt){uint32_t s=q[qh++],t=succ[s];if(h[t]<h[s]+1)h[t]=h[s]+1;if(--deg[t]==0)q[qt++]=t;}
            uint32_t cyc=N-qt,maxtrans=0,ncycles=0,longest=0;
            uint32_t*lens=NULL;size_t nl=0,cap=0;
            for(uint32_t s=0;s<N;s++) if(deg[s]){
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
            uint32_t nd=0;for(size_t i=0;i<nl;i++)if(i==0||lens[i]!=lens[i-1])nd++;
            printf("%d %d %u %u %u %u %u %u %u\n",code,n,goe,cyc,ncycles,nd,longest,maxtrans,fixed);
            free(succ);free(deg);free(q);free(h);free(lens);
        }
    }
    return 0;
}
