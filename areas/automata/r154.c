// Rule 154 on a ring of width n (n <= 36): F(x)_i = x_{i+1} XOR (x_{i-1} AND NOT x_i).
// Enumerates all cycles among states that are not "sparse" (sparse = all even cells 0 or all odd cells 0, n even),
// using a visited bitset.  Prints: n, number of states found on cycles (excluding sparse ones for even n),
// longest cycle, and whether every non-sparse start returned to itself (bijectivity check).
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
int n; uint64_t mask;
static inline uint64_t F(uint64_t x){
    uint64_t l=((x<<1)|(x>>(n-1)))&mask;   // bit i = cell i-1
    uint64_t r=((x>>1)|(x<<(n-1)))&mask;   // bit i = cell i+1
    return r ^ (l & ~x & mask);
}
int main(int argc,char**argv){
    int n0=atoi(argv[1]),n1=atoi(argv[2]);
    for(n=n0;n<=n1;n++){
        mask=(1ull<<n)-1;
        uint64_t N=1ull<<n, ev=0x5555555555555555ull&mask, od=0xAAAAAAAAAAAAAAAAull&mask;
        uint64_t *vis=calloc((N>>6)+1,8);
        uint64_t cyc=0,longest=0,ncyc=0; int ok=1;
        uint64_t cap=(uint64_t)n*(1ull<<20);
        for(uint64_t s=0;s<N;s++){
            if(vis[s>>6]>>(s&63)&1) continue;
            if(n%2==0 && ((s&ev)==0 || (s&od)==0)) continue;
            uint64_t t=s,len=0;
            do{ vis[t>>6]|=1ull<<(t&63); t=F(t); len++; if(len>cap){ok=0;break;} }while(t!=s);
            cyc+=len; ncyc++; if(len>longest)longest=len;
        }
        printf("%d %llu %llu %llu %d\n",n,(unsigned long long)cyc,(unsigned long long)longest,(unsigned long long)ncyc,ok);
        fflush(stdout); free(vis);
    }
}
