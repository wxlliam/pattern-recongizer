"""Sibling family: Av(321) + consecutive pattern 1 3 4 ... k 2 (k=3 is the claim).
In the block encoding of dp.py an occurrence is a window of consecutive positions of types
 (N or F), R, R, ..., R (k-2 records, none a fixed point), N.
Letter-by-letter DP carrying (count, total hills).  Validated against siblings.log / siblings5.log."""
import sys
def run(N, k):
    L = 2 * N
    J = k            # j = 0..k-1 ; state index = 2*j + inU
    Z = lambda: [[0] * (N + 2) for _ in range(2 * J)]
    cnt = Z(); hil = Z()
    cnt[1][1] = 1     # after first U: j=0, inU=1, h=1
    out = []
    for tt in range(2, L + 1):
        hmax = min(tt, L - tt)
        ncnt = Z(); nhil = Z()
        hi = min(tt - 1, L - (tt - 1))
        for h in range(0, hi + 1):
            for s in range(2 * J):
                c = cnt[s][h]
                if not c: continue
                f = hil[s][h]; j, inU = divmod(s, 2)
                if h + 1 <= hmax:
                    ns = 2 * j + 1
                    ncnt[ns][h + 1] += c; nhil[ns][h + 1] += f
                if h >= 1:
                    add = 0
                    if inU:                 # completes a record block
                        if h == 1: nj = 1; add = c          # fixed point (hill)
                        elif j == 0: nj = 0
                        elif j <= k - 2: nj = j + 1
                        else: nj = 0
                    else:                   # non-record block
                        if j == k - 1: continue             # forbidden window completed
                        nj = 1
                    ncnt[2 * nj][h - 1] += c; nhil[2 * nj][h - 1] += f + add
        cnt, hil = ncnt, nhil
        if tt % 2 == 0:
            out.append((tt // 2, sum(cnt[s][0] for s in range(2 * J)), sum(hil[s][0] for s in range(2 * J))))
    return out
if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    for k in range(3, 10):
        res = run(N, k)
        bad = [n for n, c, f in res if c != f]
        print(f"k={k} pattern 1 3..{k} 2: counts {[c for _, c, _ in res[:10]]}  fixed==count for n=1..{N}: {not bad}  first failure: {bad[:1]}", flush=True)
