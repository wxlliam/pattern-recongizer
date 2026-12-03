/* Debunker's own code for S3-0001.
 * Class Av_n(23-1, 32-1): words built from blocks [m] or [x,m], m = min unused value, x any other unused value.
 * (The block description is itself checked against a pattern-filter over all n! permutations in brute.py / explore1.py for n<=8.)
 *
 * mode "cyc n": count members that are n-cycles, by DFS with pruning as soon as a cycle closes early.
 *               Also splits the count by number of 2-blocks.
 * mode "all n": enumerate the whole class (no pruning) and tabulate statistics for sigma and for its reverse.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXN 40
static int n;
static int nxt[MAXN + 2], prv[MAXN + 2];   /* doubly linked list of unused values, 0 = head sentinel, n+1 = tail */
static int end_of[MAXN + 2], start_of[MAXN + 2];
static uint64_t by_arcs[MAXN + 1];
static uint64_t nodes;

static inline void unlink_v(int v) { nxt[prv[v]] = nxt[v]; prv[nxt[v]] = prv[v]; }
static inline void relink_v(int v) { nxt[prv[v]] = v; prv[nxt[v]] = v; }

/* p = number of filled positions, k = number of 2-blocks so far */
static void rec(int p, int k) {
    nodes++;
    int m = nxt[0];
    int r = n - p;
    /* singleton block [m] at position p+1 */
    {
        int P = p + 1;
        if (end_of[m] == P) {
            if (r == 1) by_arcs[k]++;
        } else {
            int s = start_of[P], e = end_of[m];
            end_of[s] = e; start_of[e] = s;
            unlink_v(m);
            rec(p + 1, k);
            relink_v(m);
            end_of[s] = P; start_of[e] = m;
        }
    }
    if (r < 2) return;
    /* 2-block [x,m] at positions p+1,p+2 : edge (p+2)->m first, then (p+1)->x */
    {
        int P2 = p + 2, P1 = p + 1;
        if (r == 2) {
            /* last block: x is the other unused value; need both edges to close one n-cycle */
            int x = nxt[m];
            if (end_of[m] == P1 && end_of[x] == P2) by_arcs[k + 1]++;
            return;
        }
        if (end_of[m] == P2) return;
        int s2 = start_of[P2], e2 = end_of[m];
        end_of[s2] = e2; start_of[e2] = s2;
        unlink_v(m);
        for (int x = nxt[0]; x <= n; x = nxt[x]) {
            if (end_of[x] == P1) continue;
            int s = start_of[P1], e = end_of[x];
            end_of[s] = e; start_of[e] = s;
            unlink_v(x);
            rec(p + 2, k + 1);
            relink_v(x);
            end_of[s] = P1; start_of[e] = x;
        }
        relink_v(m);
        end_of[s2] = P2; start_of[e2] = m;
    }
}

/* ---------- mode all ---------- */
static int w[MAXN + 2];
static uint64_t tot;
static uint64_t ncyc[MAXN + 2], len1[MAXN + 2], nfix[MAXN + 2];        /* for sigma */
static uint64_t rncyc[MAXN + 2], rlen1[MAXN + 2], rnfix[MAXN + 2];     /* for reverse of sigma */
static uint64_t two_cyc, rtwo_cyc;  /* exactly two cycles handled by ncyc[2] */
static uint64_t invol, rinvol;

static void stats(const int *s, uint64_t *NC, uint64_t *L1, uint64_t *NF, uint64_t *INV) {
    unsigned long seen = 0; int c = 0, f = 0, isinv = 1;
    for (int i = 1; i <= n; i++) {
        if (s[i] == i) f++;
        if (s[s[i]] != i) isinv = 0;
        if (!(seen >> i & 1)) {
            int j = i, L = 0;
            while (!(seen >> j & 1)) { seen |= 1UL << j; j = s[j]; L++; }
            c++;
            if (i == 1) L1[L]++;
        }
    }
    NC[c]++; NF[f]++; if (isinv) (*INV)++;
}
static void rec_all(int p) {
    if (p == n) {
        tot++;
        stats(w, ncyc, len1, nfix, &invol);
        int rv[MAXN + 2];
        for (int i = 1; i <= n; i++) rv[i] = w[n + 1 - i];
        stats(rv, rncyc, rlen1, rnfix, &rinvol);
        return;
    }
    int m = nxt[0];
    unlink_v(m);
    w[p + 1] = m; rec_all(p + 1);
    if (n - p >= 2) {
        w[p + 2] = m;
        for (int x = nxt[0]; x <= n; x = nxt[x]) {
            unlink_v(x); w[p + 1] = x; rec_all(p + 2); relink_v(x);
        }
    }
    relink_v(m);
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: cyc (cyc|all) n\n"); return 1; }
    n = atoi(argv[2]);
    for (int i = 0; i <= n + 1; i++) { nxt[i] = i + 1; prv[i] = i - 1; end_of[i] = i; start_of[i] = i; }
    if (!strcmp(argv[1], "cyc")) {
        rec(0, 0);
        uint64_t t = 0;
        for (int k = 0; k <= n; k++) t += by_arcs[k];
        printf("n=%d ncycles=%llu nodes=%llu by_arcs:", n, (unsigned long long)t, (unsigned long long)nodes);
        for (int k = 0; k <= n / 2; k++) printf(" %llu", (unsigned long long)by_arcs[k]);
        printf("\n");
    } else {
        rec_all(0);
        printf("n=%d total=%llu\n", n, (unsigned long long)tot);
        printf(" class   #cycles:"); for (int i = 1; i <= n; i++) printf(" %llu", (unsigned long long)ncyc[i]); printf("\n");
        printf(" class   len(cycle of 1):"); for (int i = 1; i <= n; i++) printf(" %llu", (unsigned long long)len1[i]); printf("\n");
        printf(" class   #fixed:"); for (int i = 0; i <= n; i++) printf(" %llu", (unsigned long long)nfix[i]); printf("\n");
        printf(" class   involutions: %llu\n", (unsigned long long)invol);
        printf(" reverse #cycles:"); for (int i = 1; i <= n; i++) printf(" %llu", (unsigned long long)rncyc[i]); printf("\n");
        printf(" reverse len(cycle of 1):"); for (int i = 1; i <= n; i++) printf(" %llu", (unsigned long long)rlen1[i]); printf("\n");
        printf(" reverse #fixed:"); for (int i = 0; i <= n; i++) printf(" %llu", (unsigned long long)rnfix[i]); printf("\n");
        printf(" reverse involutions: %llu\n", (unsigned long long)rinvol);
    }
    return 0;
}
