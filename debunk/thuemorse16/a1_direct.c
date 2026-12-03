/* Attack 1d: a(n) mod 64 straight from the definition, O(n) per n, no recurrence.
 *
 *   a(n) = sum_k (-1)^k C(n,k)^2 C(2k,k)
 *
 * C(n,k) and C(2k,k) are tracked 2-adically as (odd unit mod 2^64, valuation) via
 *   C(n,k+1) = C(n,k) (n-k)/(k+1),   C(2k+2,k+1) = C(2k,k) * 2(2k+1)/(k+1).
 * Terms with valuation >= 6 vanish mod 64.
 *
 * usage: a1_direct full N            -> check all n <= N against Thue-Morse mod 16
 *        a1_direct sample LO HI CNT SEED [a_mod64.bin] -> random n in [LO,HI], optional cross-check
 *        a1_direct special MAXBITS   -> n = 2^j, 2^j - 1, 2^j + 1, 2^j-2^i, (2^j-1)/3 ... up to MAXBITS bits
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

typedef uint64_t u64;

static inline u64 inv64(u64 a) { /* a odd */
    u64 x = a * 3 ^ 2; /* 5 correct bits */
    x *= 2 - a * x; x *= 2 - a * x; x *= 2 - a * x; x *= 2 - a * x;
    return x;
}

static unsigned a_mod64(u64 n) {
    u64 u = 1, t = 1; /* odd parts of C(n,k), C(2k,k) */
    int v = 0, w = 0;  /* valuations */
    u64 s = 1;         /* k = 0 term */
    for (u64 k = 0; k < n; k++) {
        /* step to k+1 */
        u64 num = n - k, den = k + 1;
        int vn = __builtin_ctzll(num), vd = __builtin_ctzll(den);
        u64 dinv = inv64(den >> vd);
        u = u * (num >> vn) * dinv; v += vn - vd;
        t = t * (2 * k + 1) * dinv; w += 1 - vd;
        int e = 2 * v + w;
        if (e < 6) {
            u64 term = (u * u * t) << e;
            if ((k + 1) & 1) s -= term; else s += term;
        }
    }
    return (unsigned)(s & 63);
}

static int tm16(u64 n) { return (__builtin_popcountll(n) & 1) ? 15 : 1; }

static u64 rng_state;
static u64 rng(void) { /* splitmix64 */
    u64 z = (rng_state += 0x9E3779B97F4A7C15ULL);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}

int main(int argc, char **argv) {
    if (argc < 2) return 1;
    long bad = 0, cnt = 0;
    if (!strcmp(argv[1], "full")) {
        u64 N = strtoull(argv[2], 0, 10);
        unsigned char *res = malloc(N + 1);
        for (u64 n = 0; n <= N; n++) {
            unsigned r = a_mod64(n); res[n] = r; cnt++;
            if ((r & 15) != (unsigned)tm16(n)) { bad++; printf("VIOLATION n=%llu a mod 64=%u\n", (unsigned long long)n, r); }
        }
        if (argc > 3) { FILE *f = fopen(argv[3], "wb"); fwrite(res, 1, N + 1, f); fclose(f); }
        printf("full: all n <= %llu checked from the definition: %ld values, %ld violations of the mod-16 law\n", (unsigned long long)N, cnt, bad);
    } else if (!strcmp(argv[1], "sample")) {
        u64 lo = strtoull(argv[2], 0, 10), hi = strtoull(argv[3], 0, 10);
        long c = atol(argv[4]); rng_state = strtoull(argv[5], 0, 10);
        unsigned char *ref = 0; long reflen = 0, cross = 0, crossbad = 0;
        if (argc > 6) { FILE *f = fopen(argv[6], "rb"); if (f) { fseek(f, 0, SEEK_END); reflen = ftell(f); fseek(f, 0, SEEK_SET); ref = malloc(reflen); if (fread(ref, 1, reflen, f) != (size_t)reflen) return 2; fclose(f);} }
        for (long i = 0; i < c; i++) {
            u64 n = lo + rng() % (hi - lo + 1);
            unsigned r = a_mod64(n); cnt++;
            if ((r & 15) != (unsigned)tm16(n)) { bad++; printf("VIOLATION n=%llu a mod 64=%u\n", (unsigned long long)n, r); }
            if (ref && (long)n < reflen) { cross++; if (ref[n] != r) { crossbad++; printf("CROSS MISMATCH n=%llu direct=%u rec=%u\n", (unsigned long long)n, r, ref[n]); } }
        }
        printf("sample: %ld random n in [%llu,%llu]: %ld violations; cross-check vs recurrence mod 64: %ld compared, %ld mismatches\n",
               cnt, (unsigned long long)lo, (unsigned long long)hi, bad, cross, crossbad);
    } else if (!strcmp(argv[1], "special")) {
        int B = atoi(argv[2]);
        for (int j = 1; j <= B; j++) {
            u64 p = 1ULL << j;
            u64 list[16]; int m = 0;
            list[m++] = p; list[m++] = p - 1; list[m++] = p + 1; list[m++] = p - 2; list[m++] = p + 2;
            list[m++] = (p - 1) / 3; list[m++] = 2 * ((p - 1) / 3); list[m++] = p - (p >> (j / 2)); list[m++] = p + (p >> (j / 2)) - 1;
            list[m++] = p + p / 2;
            for (int i = 0; i < m; i++) {
                u64 n = list[i];
                unsigned r = a_mod64(n); cnt++;
                if ((r & 15) != (unsigned)tm16(n)) { bad++; printf("VIOLATION n=%llu a mod 64=%u\n", (unsigned long long)n, r); }
            }
        }
        printf("special: %ld structured n (2^j, 2^j+-1, 2^j+-2, (2^j-1)/3, ...) up to %d bits: %ld violations\n", cnt, B, bad);
    }
    return bad != 0;
}
