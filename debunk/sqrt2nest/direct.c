// Attack 1a: direct evaluation of the recurrence, from the formal statement only.
//   a(1)=a(2)=a(3)=2,  a(n) = a(a(n-3)) + a(n-1-a(n-2))  (n>=4)
// compared term by term with 2*(n - floor(n/sqrt2)), floor(n/sqrt2) = isqrt(floor(n^2/2)),
// maintained incrementally with exact 128-bit integer tests.
//
// Storage: the recurrence at step n reads a(.) at the two indices i1 = a(n-3) and
// i2 = n-1-a(n-2).  We do NOT assume anything about them: the table holds a(1..M) and the
// last few values are kept in a ring; if an index is < 1, >= n, or beyond the stored table
// (but < n) the program stops and says so.  M is given on the command line (0.62*N suffices
// if the claim holds; the program proves that it sufficed by never tripping the guard).
//
// usage: direct N [Mfrac=0.62]
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef unsigned __int128 u128;

int main(int argc, char **argv) {
    uint64_t N = argc > 1 ? strtoull(argv[1], 0, 10) : 1000000ULL;
    double frac = argc > 2 ? atof(argv[2]) : 0.62;
    uint64_t M = (uint64_t)(frac * (double)N) + 1000;
    if (M > N) M = N;
    uint32_t *a = malloc((M + 1) * sizeof(uint32_t));
    if (!a) { fprintf(stderr, "malloc failed\n"); return 2; }
    uint64_t r1 = 2, r2 = 2, r3 = 2;       // a(n-1), a(n-2), a(n-3) as full 64-bit values
    a[0] = 0; a[1] = a[2] = a[3] = 2;
    uint64_t k = 2;                         // floor(3/sqrt2) = 2
    // check seeds against formula
    for (uint64_t n = 1; n <= 3; n++) {
        uint64_t kk = 0; while ((u128)2 * (kk + 1) * (kk + 1) <= (u128)n * n) kk++;
        if (2 * (n - kk) != 2) { printf("SEED MISMATCH n=%llu\n", (unsigned long long)n); return 1; }
    }
    uint64_t mism = 0, maxidx = 3;
    uint64_t next_report = 10;
    for (uint64_t n = 4; n <= N; n++) {
        int64_t i1 = (int64_t)r3;
        int64_t i2 = (int64_t)n - 1 - (int64_t)r2;
        if (i1 < 1 || i1 >= (int64_t)n || i2 < 1 || i2 >= (int64_t)n) {
            printf("ILL-DEFINED at n=%llu: i1=%lld i2=%lld\n", (unsigned long long)n, (long long)i1, (long long)i2);
            return 1;
        }
        if ((uint64_t)i1 > M || (uint64_t)i2 > M) {
            printf("TABLE TOO SMALL at n=%llu: i1=%lld i2=%lld M=%llu (not a counterexample by itself; rerun with larger Mfrac)\n",
                   (unsigned long long)n, (long long)i1, (long long)i2, (unsigned long long)M);
            return 3;
        }
        if ((uint64_t)i1 > maxidx) maxidx = i1;
        if ((uint64_t)i2 > maxidx) maxidx = i2;
        uint64_t v = (uint64_t)a[i1] + (uint64_t)a[i2];
        if (n <= M) a[n] = (uint32_t)v;
        // exact floor(n/sqrt2): largest k with 2k^2 <= n^2
        while ((u128)2 * (k + 1) * (k + 1) <= (u128)n * n) k++;
        uint64_t f = 2 * (n - k);
        if (v != f) {
            if (mism < 20) printf("MISMATCH n=%llu recurrence=%llu formula=%llu\n",
                                  (unsigned long long)n, (unsigned long long)v, (unsigned long long)f);
            mism++;
            if (mism >= 20) { printf("stopping after 20 mismatches\n"); return 1; }
        }
        r3 = r2; r2 = r1; r1 = v;
        if (n == next_report) {
            printf("ok to n=%llu  a(n)=%llu  mismatches=%llu  max index read=%llu\n",
                   (unsigned long long)n, (unsigned long long)v, (unsigned long long)mism, (unsigned long long)maxidx);
            fflush(stdout);
            next_report *= 10;
        }
    }
    printf("DONE N=%llu mismatches=%llu max index read=%llu (table M=%llu)\n",
           (unsigned long long)N, (unsigned long long)mism, (unsigned long long)maxidx, (unsigned long long)M);
    return mism != 0;
}
