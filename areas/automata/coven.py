"""Coven-type toggle maps on rings.  G_B(x)_i = x_i XOR [x_{i+1..i+r} == B]   (B a binary word of length r).
Rule 154 is (shift) o G_10 up to reflection.  For each unbordered B and ring width n: number of states on cycles,
and the multiset of cycle lengths.  Compares words of equal length."""
import sys, itertools, json
def unbordered(B):
    r = len(B)
    return all(B[:k] != B[r-k:] for k in range(1, r))
def stats(B, n):
    r = len(B); N = 1 << n; m = N - 1
    succ = []
    for x in range(N):
        t = m
        for j, b in enumerate(B, 1):
            sh = ((x >> j) | (x << (n - j))) & m
            t &= sh if b else (~sh & m)
        succ.append(x ^ t)
    deg = [0] * N
    for s in succ: deg[s] += 1
    st = [s for s in range(N) if deg[s] == 0]; rem = 0
    while st:
        s = st.pop(); rem += 1; t = succ[s]; deg[t] -= 1
        if deg[t] == 0: st.append(t)
    seen = bytearray(N); lens = {}
    for s in range(N):
        if deg[s] and not seen[s]:
            l = 0; t = s
            while not seen[t]: seen[t] = 1; t = succ[t]; l += 1
            lens[l] = lens.get(l, 0) + 1
    return N - rem, tuple(sorted(lens.items()))
if __name__ == "__main__":
    rmax = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    nmax = int(sys.argv[2]) if len(sys.argv) > 2 else 14
    for r in range(2, rmax + 1):
        words = [B for B in itertools.product((0, 1), repeat=r) if B[0] == 1 and unbordered(B)]
        # (words starting with 0 are complements-reversals of these up to the ring reflection symmetry)
        print("length", r, "unbordered words starting with 1:", ["".join(map(str, B)) for B in words])
        for n in range(r + 1, nmax + 1):
            res = {B: stats(B, n) for B in words}
            cyc = {v[0] for v in res.values()}; hist = {v[1] for v in res.values()}
            print("  n=%d  cyc counts: %s   same cycle-length multiset for all words: %s" % (n, sorted(cyc), len(hist) == 1), flush=True)
