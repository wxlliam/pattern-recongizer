"""Attack 1b: polynomial-time DP, independent of brute.py.

Encoding (standard): a 321-avoiding permutation is a shuffle of its left-to-right
maxima (records) and its non-records, both increasing; the next non-record is always
the smallest unused value.  Reading sigma left to right write, for each position,
   record whose value exceeds the previous maximum by k  ->  U^k D
   non-record                                            ->  D
This gives a Dyck word of semilength n; height after position i is h_i = max_i - i.
 * sigma(i)=i  <=>  position i is a record with h_i = 0  <=>  a hill UD on the axis.
 * sigma(i)sigma(i+1)sigma(i+2) is a consecutive 132  <=>  position i+1 is a record,
   position i+2 a non-record, and position i is either a non-record or a fixed point.
   In the word: a factor D D U^k D D (k>=1), or [hill] U^k D D.
The DP below reads the word letter by letter with a 5-state automaton and carries
(number of words, total number of hills).  Exact integers.

usage: dp.py N [mod]   prints n, |C_n|, total fixed points, equal?
"""
import sys

def run(N, report=None):
    # states: 0 Us (safe up-run) 1 Ud (dangerous up-run) 2 D1s 3 D1d 4 DD
    # cnt[s][h], hil[s][h]
    L = 2 * N
    Z = lambda: [[0] * (N + 2) for _ in range(5)]
    cnt = Z(); hil = Z()
    # after first letter U
    cnt[0][1] = 1
    out = []
    for t in range(2, L + 1):
        hmax = min(t, L - t)
        ncnt = Z(); nhil = Z()
        lo = max(0, 0); hi = min(t - 1, L - (t - 1)) + 1
        for h in range(0, hi + 1):
            for s in range(5):
                c = cnt[s][h]
                if c == 0:
                    continue
                f = hil[s][h]
                # U step
                if h + 1 <= hmax:
                    if s == 0 or s == 1:
                        ns = s
                    elif s == 2 or s == 3:
                        ns = 1 if h == 0 else 0
                    else:
                        ns = 1
                    ncnt[ns][h + 1] += c; nhil[ns][h + 1] += f
                # D step
                if h >= 1:
                    if s == 0:
                        ns = 2
                    elif s == 1:
                        ns = 3
                    elif s == 2:
                        ns = 4
                    elif s == 3:
                        ns = -1          # D D U^k D D or hill U^k D D : forbidden
                    else:
                        ns = 4
                    if ns >= 0:
                        ncnt[ns][h - 1] += c
                        nhil[ns][h - 1] += f + (c if (h == 1 and s in (0, 1)) else 0)
        cnt, hil = ncnt, nhil
        if t % 2 == 0:
            n = t // 2
            c = sum(cnt[s][0] for s in range(5))
            f = sum(hil[s][0] for s in range(5))
            out.append((n, c, f))
            if report:
                report(n, c, f)
    return out

if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    bad = []
    def rep(n, c, f):
        if c != f:
            bad.append(n)
        if n <= 30 or n % 50 == 0 or c != f:
            s = str(c)
            print(n, s if len(s) < 60 else s[:20] + "..." + s[-20:] + f" ({len(s)} digits)", "EQUAL" if c == f else f"DIFFERENT fp={f}", flush=True)
    run(N, rep)
    print("checked n = 1 ..", N, "; failures:", bad)
