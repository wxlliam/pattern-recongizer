"""1D single-seed sequences.  Exact, bit-parallel (Python ints) or numpy.

eca(rule, T): elementary rule (000->0 required), single live cell at step 0.
  Returns dict of lists indexed by step n = 0..T:
   pop[n]   live cells at step n
   tot[n]   live cells summed over steps 0..n
   ever[n]  number of cells that were live at some step <= n
   centre[n] number of steps t <= n at which the centre cell is live
   width[n] (rightmost live - leftmost live + 1), 0 if dead
Convention: pattern index p = 4*left + 2*centre + right, new cell = bit p of rule (Wolfram).
"""
import sys, json
import numpy as np

def eca(rule, T):
    assert rule % 2 == 0
    pats = [p for p in range(1, 8) if (rule >> p) & 1]
    x, acc = 1, 1          # bit j of x at step t <-> position j - t
    pop, tot, ever, centre, width = [1], [1], [1], [1], [1]
    for t in range(1, T + 1):
        mask = (1 << (2 * t + 1)) - 1
        L, C, R = x, x << 1, x << 2      # bit j' of new <-> position j'-t ; left nbr = old bit j'-2 ... see below
        # new bit j' is position p = j'-t; old bit index of position q is q+(t-1); so
        # position p-1 -> old bit j'-2, p -> old bit j'-1, p+1 -> old bit j'.
        left, cen, right = x << 2, x << 1, x
        nl, nc, nr = ~left & mask, ~cen & mask, ~right & mask
        new = 0
        for p in pats:
            new |= (left if p & 4 else nl) & (cen if p & 2 else nc) & (right if p & 1 else nr)
        x = new
        acc = (acc << 1) | x
        pc = x.bit_count()
        pop.append(pc); tot.append(tot[-1] + pc); ever.append(acc.bit_count())
        centre.append(centre[-1] + ((x >> t) & 1))
        width.append(x.bit_length() - ((x & -x).bit_length() - 1) if x else 0)
    return dict(pop=pop, tot=tot, ever=ever, centre=centre, width=width)

def totalistic(code, k, r, T):
    """k-colour totalistic rule of radius r, Wolfram code: new = digit number s (base k) of code,
    s = sum of the 2r+1 cells.  Requires digit 0 == 0.  Single cell of colour 1 at step 0.
    Returns nonzero[n] (number of non-zero cells) and total[n] (sum of cell values)."""
    digs = []
    c = code
    for _ in range((k - 1) * (2 * r + 1) + 1):
        digs.append(c % k); c //= k
    assert digs[0] == 0
    table = np.array(digs, dtype=np.int8)
    W = 2 * r * T + 2 * r + 3
    a = np.zeros(W + 2 * r, dtype=np.int8)
    mid = (W + 2 * r) // 2
    a[mid] = 1
    nz, tt = [1], [1]
    for t in range(1, T + 1):
        s = a.copy()
        for d in range(1, r + 1):
            s[d:] += a[:-d]; s[:-d] += a[d:]
        a = table[s]
        nz.append(int(np.count_nonzero(a))); tt.append(int(a.sum()))
    return dict(nonzero=nz, total=tt)

def linear_mod(m, coeffs, T):
    """Additive rule over Z_m: new[i] = sum_j coeffs[j]*old[i+j-r] mod m, len(coeffs)=2r+1, single cell 1.
    Returns nonzero[n], total[n] (sum of residues), ones[n]."""
    r = (len(coeffs) - 1) // 2
    W = 2 * r * (T + 1) + 1
    a = np.zeros(W, dtype=np.int64); a[W // 2] = 1
    nz, tt, on = [1], [1], [1]
    for t in range(1, T + 1):
        b = np.zeros_like(a)
        for j, c in enumerate(coeffs):
            d = j - r
            if c == 0: continue
            if d == 0: b += c * a
            elif d > 0: b[:-d] += c * a[d:]
            else: b[-d:] += c * a[:d]
        a = b % m
        nz.append(int(np.count_nonzero(a))); tt.append(int(a.sum())); on.append(int((a == 1).sum()))
    return dict(nonzero=nz, total=tt, ones=on)

if __name__ == "__main__":
    from common import EVEN_REPS
    import itertools
    T = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    out = {}
    for r in EVEN_REPS:
        d = eca(r, T)
        for k, v in d.items():
            out[f"eca{r}.{k}"] = v
    Tt = min(T, 200)
    for code in range(0, 3 ** 7, 3):
        d = totalistic(code, 3, 1, Tt)
        for k, v in d.items():
            out[f"tot3c{code}.{k}"] = v
    for code in range(0, 64, 2):
        d = totalistic(code, 2, 2, Tt)
        out[f"tot2r2c{code}.pop"] = d["nonzero"]
    for code in range(0, 4 ** 4, 4):      # 2-colour? no: 4-colour is too big; radius-1 3-neighbour totalistic over sums handled above
        pass
    for m in (3, 4, 5, 6):
        for coeffs in itertools.product(range(m), repeat=3):
            if coeffs[0] == 0 and coeffs[2] == 0: continue
            if coeffs > coeffs[::-1]: continue     # reflection
            d = linear_mod(m, list(coeffs), Tt)
            nm = "".join(map(str, coeffs))
            for k, v in d.items():
                out[f"lin{m}_{nm}.{k}"] = v
    json.dump(out, open(f"data/seq1d_{T}.json", "w"))
    print(len(out), "sequences")
