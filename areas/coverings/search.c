/* Simulated annealing for covering designs C(v,k,t) with a fixed number of blocks.
 * usage: search v k t blocks seed seconds outfile
 * Minimises the number of uncovered t-subsets.  Deterministic given the seed and the
 * iteration schedule (time only decides when to stop restarting).  Exit 0 iff a full
 * covering was written.  Points are written 1..v.  v <= 32. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>

static uint64_t s[2];
static inline uint64_t rotl(uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
static inline uint64_t rnd(void) { /* xoroshiro128+ */
    uint64_t s0 = s[0], s1 = s[1], r = s0 + s1;
    s1 ^= s0; s[0] = rotl(s0, 24) ^ s1 ^ (s1 << 16); s[1] = rotl(s1, 37); return r;
}
static inline uint32_t rint_(uint32_t n) { return (uint32_t)((rnd() >> 11) % n); }
static inline double rdbl(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }

static int V, K, T, B;
static uint64_t binom[40][12];
static int32_t *cnt;      /* coverage count per t-subset rank */
static int32_t *unc, *pos; /* list of uncovered ranks, position of rank in list or -1 */
static int nunc;
static int (*blk)[16];    /* block points (sorted not required) */
static uint32_t *mask;

static inline void add_cov(uint64_t r) {
    if (cnt[r]++ == 0) { int p = pos[r]; int32_t last = unc[--nunc]; unc[p] = last; pos[last] = p; pos[r] = -1; }
}
static inline void del_cov(uint64_t r) {
    if (--cnt[r] == 0) { int p = nunc++; unc[p] = (int32_t)r; pos[r] = p; }
}
/* enumerate t-subsets of blk b that contain point q (q in block); op=+1 add, -1 delete.
 * others = the K-1 other points sorted ascending. rank = sum C(c_i, i+1), c sorted ascending. */
static int others[16];
static int comb_idx[10];
static inline void do_sets(int q, int op) {
    int m = K - 1, r = T - 1;
    if (r == 0) { uint64_t rk = binom[q][1]; if (op > 0) add_cov(rk); else del_cov(rk); return; }
    for (int i = 0; i < r; i++) comb_idx[i] = i;
    for (;;) {
        /* build sorted t-set = others[comb_idx] plus q */
        int c[10], n = 0, placed = 0;
        for (int i = 0; i < r; i++) {
            int x = others[comb_idx[i]];
            if (!placed && q < x) { c[n++] = q; placed = 1; }
            c[n++] = x;
        }
        if (!placed) c[n++] = q;
        uint64_t rk = 0;
        for (int i = 0; i < T; i++) rk += binom[c[i]][i + 1];
        if (op > 0) add_cov(rk); else del_cov(rk);
        int i = r - 1;
        while (i >= 0 && comb_idx[i] == m - r + i) i--;
        if (i < 0) break;
        comb_idx[i]++;
        for (int j = i + 1; j < r; j++) comb_idx[j] = comb_idx[j - 1] + 1;
    }
}
static void set_others(int b, int skip_pt) {
    int n = 0;
    for (int i = 0; i < K; i++) if (blk[b][i] != skip_pt) others[n++] = blk[b][i];
    /* sort ascending (insertion) */
    for (int i = 1; i < n; i++) { int x = others[i], j = i - 1; while (j >= 0 && others[j] > x) { others[j + 1] = others[j]; j--; } others[j + 1] = x; }
}
static void unrank(uint64_t rk, int *out) { /* out[0..T-1] ascending */
    for (int i = T; i >= 1; i--) { int c = i - 1; while (binom[c + 1][i] <= rk) c++; out[i - 1] = c; rk -= binom[c][i]; }
}

int main(int argc, char **argv) {
    if (argc < 8) { fprintf(stderr, "usage\n"); return 2; }
    V = atoi(argv[1]); K = atoi(argv[2]); T = atoi(argv[3]); B = atoi(argv[4]);
    uint64_t seed = strtoull(argv[5], 0, 10); double secs = atof(argv[6]); const char *outf = argv[7];
    if (V > 32 || K > 16 || T > 9 || T >= K || K >= V) { fprintf(stderr, "bad params\n"); return 2; }
    s[0] = seed * 0x9E3779B97F4A7C15ULL + 12345; s[1] = seed ^ 0xD1B54A32D192ED03ULL; for (int i = 0; i < 20; i++) rnd();
    memset(binom, 0, sizeof binom);
    for (int n = 0; n < 40; n++) { binom[n][0] = 1; for (int k = 1; k < 12 && n > 0; k++) binom[n][k] = binom[n-1][k-1] + binom[n-1][k]; }
    uint64_t NT = binom[V][T];
    cnt = calloc(NT, 4); unc = malloc(NT * 4); pos = malloc(NT * 4);
    blk = malloc(sizeof(int[16]) * B); mask = calloc(B, 4);
    struct timespec t0, t1; clock_gettime(CLOCK_MONOTONIC, &t0);
    int best_ever = 1 << 30; int found = 0; int (*bestblk)[16] = malloc(sizeof(int[16]) * B);
    uint64_t iters = 200000ULL; int round = 0;
    while (!found) {
        /* random start */
        memset(cnt, 0, NT * 4); nunc = 0;
        for (uint64_t r = 0; r < NT; r++) { unc[r] = (int32_t)r; pos[r] = (int32_t)r; } nunc = (int)NT;
        for (int b = 0; b < B; b++) {
            uint32_t m = 0; int n = 0;
            while (n < K) { int p = rint_(V); if (!(m >> p & 1)) { m |= 1u << p; blk[b][n++] = p; } }
            mask[b] = m;
        }
        /* full add of every block: enumerate all t-subsets of the block */
        for (int b = 0; b < B; b++) {
            int idx[10]; for (int i = 0; i < T; i++) idx[i] = i;
            int sorted[16]; memcpy(sorted, blk[b], sizeof(int) * K);
            for (int i = 1; i < K; i++) { int x = sorted[i], j = i - 1; while (j >= 0 && sorted[j] > x) { sorted[j+1] = sorted[j]; j--; } sorted[j+1] = x; }
            for (;;) {
                uint64_t rk = 0; for (int i = 0; i < T; i++) rk += binom[sorted[idx[i]]][i + 1];
                add_cov(rk);
                int i = T - 1; while (i >= 0 && idx[i] == K - T + i) i--;
                if (i < 0) break; idx[i]++; for (int j = i + 1; j < T; j++) idx[j] = idx[j-1] + 1;
            }
        }
        double Tstart = 0.9, Tend = 0.12;
        for (uint64_t it = 0; it < iters && !found; it++) {
            double temp = Tstart * pow(Tend / Tstart, (double)it / iters);
            int b, out_i, in_p;
            if (nunc == 0) { found = 1; break; }
            if (rnd() & 1) { /* guided: take a point of an uncovered t-set that a random block lacks */
                int tt[10]; unrank(unc[rint_(nunc)], tt);
                b = rint_(B); int cand[10], nc = 0;
                for (int i = 0; i < T; i++) if (!(mask[b] >> tt[i] & 1)) cand[nc++] = tt[i];
                if (nc == 0) continue;
                in_p = cand[rint_(nc)];
                /* swap out a point not in tt */
                int tries = 0; do { out_i = rint_(K); tries++; int pnt = blk[b][out_i], inT = 0; for (int i = 0; i < T; i++) if (tt[i] == pnt) inT = 1; if (!inT) break; } while (tries < 20);
            } else {
                b = rint_(B); out_i = rint_(K);
                do { in_p = rint_(V); } while (mask[b] >> in_p & 1);
            }
            int q = blk[b][out_i]; int before = nunc;
            set_others(b, q); do_sets(q, -1);
            blk[b][out_i] = in_p; mask[b] ^= (1u << q) | (1u << in_p);
            do_sets(in_p, +1);
            int d = nunc - before;
            if (d > 0 && rdbl() >= exp(-d / temp)) { /* revert */
                set_others(b, in_p); do_sets(in_p, -1);
                blk[b][out_i] = q; mask[b] ^= (1u << q) | (1u << in_p);
                do_sets(q, +1);
            }
            if (nunc < best_ever) { best_ever = nunc; memcpy(bestblk, blk, sizeof(int[16]) * B); }
            if ((it & 0xFFFF) == 0) { clock_gettime(CLOCK_MONOTONIC, &t1); if ((t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec) > secs) goto done; }
        }
        if (nunc == 0) { found = 1; memcpy(bestblk, blk, sizeof(int[16]) * B); best_ever = 0; break; }
        clock_gettime(CLOCK_MONOTONIC, &t1);
        if ((t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec) > secs) break;
        round++; iters = iters * 3 / 2;  /* longer anneals on later restarts */
    }
done:
    clock_gettime(CLOCK_MONOTONIC, &t1);
    fprintf(stderr, "v=%d k=%d t=%d b=%d seed=%llu best_uncovered=%d secs=%.2f\n", V, K, T, B, (unsigned long long)seed, best_ever, (t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec));
    if (best_ever == 0) {
        FILE *f = fopen(outf, "w");
        for (int b = 0; b < B; b++) {
            int a[16]; memcpy(a, bestblk[b], sizeof(int) * K);
            for (int i = 1; i < K; i++) { int x = a[i], j = i - 1; while (j >= 0 && a[j] > x) { a[j+1] = a[j]; j--; } a[j+1] = x; }
            for (int i = 0; i < K; i++) fprintf(f, "%d%c", a[i] + 1, i == K - 1 ? '\n' : ' ');
        }
        fclose(f); return 0;
    }
    return 1;
}
