// Sibling scan: a(n) = a(a(n-s)) + a(n-t-a(n-u)) with arbitrary seeds a(1..L).
// stdin lines:  s t u L seed_1 ... seed_L
// stdout per line: params | status | summary.  Strict convention: any index outside [1, n-1] kills the sequence.
// usage: sib N [dump]   (dump = number of leading terms to print)
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>

int main(int argc, char **argv) {
    long N = argc > 1 ? atol(argv[1]) : 1000000;
    int dump = argc > 2 ? atoi(argv[2]) : 40;
    int64_t *a = malloc((N + 2) * sizeof(int64_t));
    char line[4096];
    while (fgets(line, sizeof line, stdin)) {
        int s, t, u, L, off = 0, c;
        if (sscanf(line, "%d %d %d %d%n", &s, &t, &u, &L, &c) != 4) continue;
        off = c;
        for (int i = 1; i <= L; i++) { long v; sscanf(line + off, "%ld%n", &v, &c); off += c; a[i] = v; }
        long died = 0; long n;
        for (n = L + 1; n <= N; n++) {
            long j0 = n - s, j1 = n - u;
            if (j0 < 1 || j1 < 1) { died = n; break; }
            int64_t i1 = a[j0], i2 = n - t - a[j1];
            if (i1 < 1 || i1 >= n || i2 < 1 || i2 >= n) { died = n; break; }
            a[n] = a[i1] + a[i2];
        }
        printf("s=%d t=%d u=%d seed=", s, t, u);
        for (int i = 1; i <= L; i++) printf("%lld%s", (long long)a[i], i < L ? "," : "");
        if (died) {
            printf(" | DIES at n=%ld | terms:", died);
            for (long i = 1; i < died && i <= dump; i++) printf(" %lld", (long long)a[i]);
            printf("\n");
            continue;
        }
        // summary of the tail
        int64_t dv[16]; int nd = 0, many = 0;
        for (long i = N / 2; i <= N; i++) {
            int64_t d = a[i] - a[i - 1]; int f = 0;
            for (int j = 0; j < nd; j++) if (dv[j] == d) { f = 1; break; }
            if (!f) { if (nd < 16) dv[nd++] = d; else { many = 1; break; } }
        }
        // slope bracket assuming a(n) = lam*n + O(1): use extreme of (a(n)-a(m))/(n-m) is too costly; report a(N)/N and
        // min/max of a(n) - lam*n over n >= N/100 with lam = (a(N)-a(N/2))/(N/2)
        double lam = (double)(a[N] - a[N / 2]) / (double)(N - N / 2);
        double mn = 1e300, mx = -1e300;
        for (long i = N / 100 + 1; i <= N; i++) { double e = (double)a[i] - lam * (double)i; if (e < mn) mn = e; if (e > mx) mx = e; }
        printf(" | ALIVE to %ld | a(N)=%lld lam=%.9f dev=[%.3f,%.3f] diffs=", N, (long long)a[N], lam, mn, mx);
        if (many) printf(">16"); else for (int j = 0; j < nd; j++) printf("%lld%s", (long long)dv[j], j < nd - 1 ? "," : "");
        printf(" | terms:");
        for (long i = 1; i <= dump; i++) printf(" %lld", (long long)a[i]);
        printf("\n");
    }
    return 0;
}
