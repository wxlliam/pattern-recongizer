/* seqgen: residues of binomial-sum and triangle-power-sum sequences modulo 2^64, 3^39, 5^27, 7^22.
 *
 *   seqgen SPECFILE N OUTFILE [PRIMEMASK]     (PRIMEMASK bit i selects modulus i of 2,3,5,7; default 15)
 *
 *   seqgen SPECFILE NMAX - PRIMEMASK NLISTFILE    point mode: prints "p specindex n residue" for the listed n only
 *                                                  (shape specs only, base variant), factorial tables up to 3*NMAX+8
 * SPECFILE lines:
 *   S x wa wb e0 e1 e2 e3 e4 e5 e6 e7     a(n) = sum_{k=0}^n x^(wa*n + wb*k) * prod_t F_t(n,k)^(e_t)
 *        (terms with negative exponent of x are 0)
 *        F0 = C(n,k)  F1 = C(n+k,k)  F2 = C(2k,k)  F3 = C(2n-2k,n-k)  F4 = C(n,2k)
 *        F5 = Catalan(k)  F6 = C(n+k,2k)  F7 = C(n,3k) (3k)!/k!^3
 *   T id j alt      a(n) = sum_k (alt ? (-1)^k : 1) * T_id(n,k)^j   (row power sums of a triangle)
 *        id: 0 binomial  1 Eulerian  2 Stirling2  3 Stirling1 (unsigned)  4 Delannoy T(n,k)=D(n-k,k)
 *            5 Gaussian q=2  6 Gaussian q=3  7 Narayana  8 trinomial (k=0..2n)  9 ballot C(n+k,k)-C(n+k,k-1)
 *            10 Lah (unsigned)
 * For every base sequence five variants are written, in this order:
 *   0 base   1 partial sums   2 alternating partial sums sum_{k<=n} (-1)^k a(k)
 *   3 binomial transform sum_k C(n,k) a(k)   4 inverse binomial transform sum_k (-1)^(n-k) C(n,k) a(k)
 * OUTFILE: for each modulus (2^64, 3^39, 5^27, 7^22), for each base, for each variant: N+1 uint64 (least residues).
 * Binomials are computed as p^e * unit from factorial tables (Legendre), so no division is ever needed.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef uint64_t u64;
typedef unsigned __int128 u128;

static u64 M, NINV, R2, ONE;
static int P, K, IS2;

static inline u64 mul(u64 a, u64 b) {
    if (IS2) return a * b;
    u128 t = (u128)a * b;
    u64 q = (u64)t * NINV;
    u64 r = (u64)((t + (u128)q * M) >> 64);
    return r >= M ? r - M : r;
}
static inline u64 add(u64 a, u64 b) { if (IS2) return a + b; u64 s = a + b; return s >= M ? s - M : s; }
static inline u64 sub(u64 a, u64 b) { if (IS2) return a - b; return a >= b ? a - b : a + M - b; }
static inline u64 tom(u64 a) { return IS2 ? a : mul(a % M, R2); }
static inline u64 fromm(u64 a) { return IS2 ? a : mul(a, 1); }
static u64 mpow(u64 a, u64 e) { u64 r = ONE; while (e) { if (e & 1) r = mul(r, a); a = mul(a, a); e >>= 1; } return r; }
static u64 tomi(long long x) { return x >= 0 ? tom((u64)x) : sub(0, tom((u64)(-x))); }

static int L;            /* factorial table length */
static int *E;           /* v_p(n!) */
static u64 *U, *IU, *PP; /* unit part of n!, its inverse, p^j (0 for j >= K) */

static inline u64 binom(int n, int k) {
    if (k < 0 || k > n) return 0;
    int ex = E[n] - E[k] - E[n - k];
    if (ex >= K) return 0;
    return mul(mul(U[n], mul(IU[k], IU[n - k])), PP[ex]);
}

static void setup(int p, int k, int len) {
    P = p; K = k; IS2 = (p == 2); L = len;
    if (IS2) { M = 0; NINV = 0; R2 = 1; ONE = 1; }
    else {
        M = 1; for (int i = 0; i < k; i++) M *= p;
        u64 inv = M; for (int i = 0; i < 7; i++) inv *= 2 - M * inv;
        NINV = (u64)0 - inv;
        u64 r1 = (u64)((((u128)1) << 64) % M);
        R2 = (u64)(((u128)r1 * r1) % M);
        ONE = r1;
    }
    E = realloc(E, sizeof(int) * (L + 1)); U = realloc(U, 8 * (L + 1)); IU = realloc(IU, 8 * (L + 1));
    PP = realloc(PP, 8 * (K + 1));
    PP[0] = ONE; for (int j = 1; j < K; j++) PP[j] = mul(PP[j - 1], tom(p)); PP[K] = 0;
    E[0] = 0; U[0] = ONE;
    for (int n = 1; n <= L; n++) {
        int m = n, v = 0; while (m % p == 0) { m /= p; v++; }
        E[n] = E[n - 1] + v; U[n] = mul(U[n - 1], tom(m));
    }
    if (IS2) { u64 a = U[L], x = a; for (int i = 0; i < 7; i++) x *= 2 - a * x; IU[L] = x; }
    else { u64 phi = M / p * (p - 1); IU[L] = mpow(U[L], phi - 1); }
    for (int n = L; n >= 1; n--) { int m = n; while (m % p == 0) m /= p; IU[n - 1] = mul(IU[n], tom(m)); }
    if (mul(U[L / 2], IU[L / 2]) != ONE) { fprintf(stderr, "inverse table broken\n"); exit(1); }
}

#define NT 8
typedef struct { int kind; long long x; int wa, wb; int e[NT]; int fl[16], nf; int tid, j, alt; } Spec;

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: seqgen SPEC N OUT\n"); return 1; }
    FILE *f = fopen(argv[1], "r"); int N = atoi(argv[2]);
    Spec *sp = malloc(sizeof(Spec) * 20000); int S = 0; char line[512];
    while (fgets(line, sizeof line, f)) {
        Spec *s = &sp[S]; memset(s, 0, sizeof *s);
        if (line[0] == 'S') {
            s->kind = 0;
            if (sscanf(line + 1, "%lld %d %d %d %d %d %d %d %d %d %d", &s->x, &s->wa, &s->wb, &s->e[0], &s->e[1], &s->e[2],
                       &s->e[3], &s->e[4], &s->e[5], &s->e[6], &s->e[7]) != 11) { fprintf(stderr, "bad line %s", line); return 1; }
            for (int t = 0; t < NT; t++) for (int i = 0; i < s->e[t]; i++) s->fl[s->nf++] = t;
            S++;
        } else if (line[0] == 'T') {
            s->kind = 1;
            if (sscanf(line + 1, "%d %d %d", &s->tid, &s->j, &s->alt) != 3) { fprintf(stderr, "bad line %s", line); return 1; }
            S++;
        }
    }
    fclose(f);
    int primes[4] = {2, 3, 5, 7}, ks[4] = {64, 39, 27, 22};
    if (argc > 5) {            /* ---------------- point mode */
        int pmask = atoi(argv[4]); FILE *g = fopen(argv[5], "r"); int nl[4096], cnt = 0;
        while (cnt < 4096 && fscanf(g, "%d", &nl[cnt]) == 1) cnt++;
        fclose(g);
        for (int pi = 0; pi < 4; pi++) {
            if (!((pmask >> pi) & 1)) continue;
            setup(primes[pi], ks[pi], 3 * N + 8);
            for (int s = 0; s < S; s++) {
                Spec *q = &sp[s]; if (q->kind) continue;
                u64 xb = tomi(q->x);
                for (int c = 0; c < cnt; c++) {
                    int n = nl[c]; u64 acc = 0;
                    for (int k = 0; k <= n; k++) {
                        int ex = q->wa * n + q->wb * k; if (ex < 0) break;
                        u64 t = ONE;
                        for (int tt = 0; tt < NT && t; tt++) if (q->e[tt]) {
                            u64 v;
                            switch (tt) {
                            case 0: v = binom(n, k); break; case 1: v = binom(n + k, k); break; case 2: v = binom(2 * k, k); break;
                            case 3: v = binom(2 * n - 2 * k, n - k); break; case 4: v = binom(n, 2 * k); break;
                            case 5: v = sub(binom(2 * k, k), binom(2 * k, k + 1)); break; case 6: v = binom(n + k, 2 * k); break;
                            default: if (3 * k <= n) { int e3 = E[n] - E[n - 3 * k] - 3 * E[k];
                                         v = e3 >= K ? 0 : mul(mul(mul(U[n], IU[n - 3 * k]), mul(mul(IU[k], IU[k]), IU[k])), PP[e3]); } else v = 0;
                            }
                            for (int i = 0; i < q->e[tt]; i++) t = mul(t, v);
                        }
                        if (t) acc = add(acc, mul(t, mpow(xb, (u64)ex)));
                    }
                    printf("%d %d %d %llu\n", primes[pi], s, n, (unsigned long long)fromm(acc));
                }
            }
        }
        return 0;
    }
    FILE *out = fopen(argv[3], "wb");
    size_t W = (size_t)N + 1;
    u64 *res = malloc(8 * W * S * 5);
    u64 *F[NT]; for (int t = 0; t < NT; t++) F[t] = malloc(8 * (W + 2));
    int RW = 2 * N + 8;
    u64 *r0 = malloc(8 * RW), *r1 = malloc(8 * RW), *r2 = malloc(8 * RW), *sm = malloc(8 * (RW + N + 8));
    int mask = argc > 4 ? atoi(argv[4]) : 15;
    int used[NT] = {0};
    for (int s = 0; s < S; s++) if (sp[s].kind == 0) for (int t = 0; t < NT; t++) if (sp[s].e[t]) used[t] = 1;
    if (used[3]) used[2] = 1;
    if (used[5]) used[2] = 1;
    for (int pi = 0; pi < 4; pi++) {
        if (!((mask >> pi) & 1)) continue;
        setup(primes[pi], ks[pi], 3 * N + 8);
        memset(res, 0, 8 * W * S * 5);
        for (int i = 0; i < RW + N + 8; i++) sm[i] = tom(i);
        /* distinct x values -> power tables */
        long long xs[64]; int nx = 0; u64 *xp[64];
        for (int s = 0; s < S; s++) if (sp[s].kind == 0) {
            int j; for (j = 0; j < nx; j++) if (xs[j] == sp[s].x) break;
            if (j == nx) { xs[nx] = sp[s].x; xp[nx] = malloc(8 * (W + 1)); u64 b = tomi(sp[s].x); xp[nx][0] = ONE;
                for (size_t i = 1; i <= W; i++) xp[nx][i] = mul(xp[nx][i - 1], b); nx++; }
            sp[s].tid = j;   /* reuse tid as x-table index for shape specs */
        }
        /* ---- shape sums */
        for (int n = 0; n <= N; n++) {
            for (int k = 0; k <= n; k++) {
                if (used[0]) F[0][k] = binom(n, k);
                if (used[1]) F[1][k] = binom(n + k, k);
                if (used[2]) F[2][k] = binom(2 * k, k);
                if (used[4]) F[4][k] = binom(n, 2 * k);
                if (used[5]) F[5][k] = sub(F[2][k], binom(2 * k, k + 1));
                if (used[6]) F[6][k] = binom(n + k, 2 * k);
                if (!used[7]) F[7][k] = 0;
                else if (3 * k <= n) {
                    int ex = E[n] - E[n - 3 * k] - 3 * E[k];
                    F[7][k] = ex >= K ? 0 : mul(mul(mul(U[n], IU[n - 3 * k]), mul(mul(IU[k], IU[k]), IU[k])), PP[ex]);
                } else F[7][k] = 0;
            }
            if (used[3]) for (int k = 0; k <= n; k++) F[3][k] = F[2][n - k];
            for (int s = 0; s < S; s++) if (sp[s].kind == 0) {
                Spec *q = &sp[s]; u64 acc = 0; const u64 *xt = xp[q->tid];
                for (int k = 0; k <= n; k++) {
                    int ex = q->wa * n + q->wb * k; if (ex < 0) break;
                    u64 t = xt[ex];
                    for (int i = 0; i < q->nf; i++) { u64 v = F[q->fl[i]][k]; if (!v) { t = 0; break; } t = mul(t, v); }
                    acc = add(acc, t);
                }
                res[((size_t)s * 5) * W + n] = acc;
            }
        }
        for (int j = 0; j < nx; j++) free(xp[j]);
        /* ---- triangles: group specs by triangle id */
        for (int tid = 0; tid <= 10; tid++) {
            int any = 0; for (int s = 0; s < S; s++) if (sp[s].kind == 1 && sp[s].tid == tid) any = 1;
            if (!any) continue;
            u64 q2 = tom(tid == 5 ? 2 : 3);
            u64 *qp = malloc(8 * (W + 2)); qp[0] = ONE; for (size_t i = 1; i <= W; i++) qp[i] = mul(qp[i - 1], q2);
            memset(r0, 0, 8 * RW); memset(r1, 0, 8 * RW); memset(r2, 0, 8 * RW);
            for (int n = 0; n <= N; n++) {
                int len = n + 1;   /* row r0[0..len-1] */
                u64 *pr = r1, *pp = r2;    /* previous row, row before */
                if (tid == 8) len = 2 * n + 1;
                if (n == 0) { r0[0] = ONE; }
                else for (int k = 0; k < len; k++) {
                    u64 a = k <= (tid == 8 ? 2 * n - 2 : n - 1) ? pr[k] : 0, b = k >= 1 ? pr[k - 1] : 0, v = 0;
                    switch (tid) {
                    case 0: v = add(a, b); break;
                    case 1: v = (k <= n - 1) ? add(mul(sm[k + 1], a), mul(sm[n - k], b)) : 0; break;
                    case 2: v = add(mul(sm[k], a), b); break;
                    case 3: v = add(mul(sm[n - 1], a), b); break;
                    case 4: v = add(add(a, b), (k >= 1 && n >= 2 && k - 1 <= n - 2) ? pp[k - 1] : 0); break;
                    case 5: case 6: v = add(b, mul(qp[k], a)); break;
                    case 7: v = (k >= 1) ? sub(mul(binom(n - 1, k - 1), binom(n - 1, k - 1)), mul(binom(n - 1, k - 2), binom(n - 1, k))) : 0; break;
                    case 8: v = add(add(a, b), k >= 2 ? pr[k - 2] : 0); break;
                    case 9: v = sub(binom(n + k, k), binom(n + k, k - 1)); break;
                    case 10: v = add(b, mul(sm[n + k - 1], a)); break;
                    }
                    r0[k] = v;
                }
                for (int s = 0; s < S; s++) if (sp[s].kind == 1 && sp[s].tid == tid) {
                    u64 acc = 0; int j = sp[s].j, alt = sp[s].alt;
                    for (int k = 0; k < len; k++) {
                        u64 v = r0[k], t = v; if (!v) continue;
                        for (int i = 1; i < j; i++) t = mul(t, v);
                        if (alt && (k & 1)) acc = sub(acc, t); else acc = add(acc, t);
                    }
                    res[((size_t)s * 5) * W + n] = acc;
                }
                u64 *tmp = r2; r2 = r1; r1 = r0; r0 = tmp; memset(r0, 0, 8 * RW);
            }
            free(qp);
        }
        /* ---- transforms */
        for (int s = 0; s < S; s++) {
            u64 *a = res + ((size_t)s * 5) * W, ps = 0, aps = 0;
            for (int n = 0; n <= N; n++) {
                ps = add(ps, a[n]); aps = (n & 1) ? sub(aps, a[n]) : add(aps, a[n]);
                a[W + n] = ps; a[2 * W + n] = aps;
            }
        }
        for (int n = 0; n <= N; n++) {
            for (int k = 0; k <= n; k++) F[0][k] = binom(n, k);
            for (int s = 0; s < S; s++) {
                u64 *a = res + ((size_t)s * 5) * W, bt = 0, ie = 0, io = 0;
                for (int k = 0; k <= n; k++) {
                    u64 t = mul(F[0][k], a[k]); bt = add(bt, t);
                    if (k & 1) io = add(io, t); else ie = add(ie, t);
                }
                a[3 * W + n] = bt; a[4 * W + n] = (n & 1) ? sub(io, ie) : sub(ie, io);
            }
        }
        for (size_t i = 0; i < W * S * 5; i++) res[i] = fromm(res[i]);
        fwrite(res, 8, W * S * 5, out);
        fprintf(stderr, "p=%d done\n", primes[pi]);
    }
    fclose(out);
    return 0;
}
