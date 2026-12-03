"""Scan B: (1) non-symmetric Toeplitz symbols  det[t(i-j) + eps*h(i+j+c)], t(k)=p(k) k>0, q(-k) k<0, h = p;
          (2) mixed: symmetric Toeplitz from p, Hankel part from a different sequence h.
Pool: integer/rational sequences around the Delannoy/Schroeder algebraic function g = sqrt(1-6z+z^2) and its binomial analogues.
Output out/scanB1.jsonl, out/scanB2.jsonl"""
import sys, json, time
from w2lib import *
import os
SUF = '' if os.environ.get('W2_SLOPE', '4') == '4' else '_s' + os.environ['W2_SLOPE']
from pools import *
import flint
from hunter import budget
fq = flint.fmpq
def Q(v):
    v = F(v); return fq(v.numerator, v.denominator)
def toF(v): return F(int(v.p), int(v.q))
N = 24
def ser_mul(a, b): return [sum(a[i] * b[k - i] for i in range(k + 1)) for k in range(N)]
def ser_pow(a, m):
    out = [F(1)] + [F(0)] * (N - 1)
    for _ in range(m): out = ser_mul(out, a)
    return out
def pool():
    P = {}
    g_inv = [F(v) for v in delannoy(N)]                      # 1/g
    g = gegenbauer(F(-1, 2), F(3), N)                         # g = sqrt(1-6z+z^2)
    R = [F(v) for v in schroeder_poly(1, N)]                  # large Schroeder series R = (1-z-g)/(2z)
    P["D"] = g_inv; P["g"] = g; P["g^-3"] = gegenbauer(F(3, 2), F(3), N)
    Rp = [F(1)] + [F(0)] * (N - 1)
    for s in range(1, 5):
        Rp = ser_mul(Rp, R)
        P[f"R^{s}"] = Rp; P[f"R^{s}/g"] = ser_mul(Rp, g_inv)   # = Delannoy D(k,k+s)
    P["r_small"] = [F(v) for v in narayana_poly(2, N)]
    P["zR"] = [F(0)] + R[:-1]; P["zD"] = [F(0)] + g_inv[:-1]; P["D_shift"] = g_inv[1:] + [F(0)]; P["R_shift"] = R[1:] + [F(0)]
    C = [F(comb(2 * k, k), k + 1) for k in range(N)]
    cb = [F(comb(2 * k, k)) for k in range(N)]
    P["Cat"] = C; P["cbin"] = cb
    Cp = [F(1)] + [F(0)] * (N - 1)
    for s in range(1, 4):
        Cp = ser_mul(Cp, C)
        if s > 1: P[f"Cat^{s}"] = Cp
        P[f"Cat^{s}*cbin"] = ser_mul(Cp, cb)                 # C(2k+s,k)
    P["sqrt(1-4z)"] = [-2 * C[k - 1] if k else F(1) for k in range(N)]
    for (r, s) in [("1/2", "1/2"), ("-1/2", "-1/2"), ("1/2", "0"), ("-1/2", "0"), ("0", "1/2"), ("0", "-1/2"), ("3/2", "1/2"), ("1/2", "3/2"), ("1/2", "-1/2"), ("-1/2", "1/2"),
                   ("1/4", "1/4"), ("1/4", "-1/4"), ("3/4", "1/4"), ("1/3", "1/3"), ("1/3", "2/3"), ("1", "1"), ("1", "0"), ("0", "1"), ("2", "1"), ("1", "2")]:
        P[f"(1+z)^{r}/(1-z)^{s}"] = onesided(F(r), F(s), 1, 1, N)
    P["motzkin"] = [sum(comb(k, 2 * j) * comb(2 * j, j) // (j + 1) for j in range(k // 2 + 1)) for k in range(N)]
    P["ctrin"] = legtype(1, 1, N)
    P["P(2)"] = gegenbauer(F(1, 2), F(2), N); P["P(5)"] = gegenbauer(F(1, 2), F(5), N); P["P(0)"] = gegenbauer(F(1, 2), F(0), N)
    P["zero"] = [F(0)] * N; P["one"] = [F(1)] * N; P["2^k"] = [F(2) ** k for k in range(N)]; P["delta"] = [F(1)] + [F(0)] * (N - 1)
    P["(-1)^k D"] = [(-1) ** k * v for k, v in enumerate(g_inv)]; P["(-1)^k R"] = [(-1) ** k * v for k, v in enumerate(R)]
    P["nar3"] = [F(v) for v in narayana_poly(3, N)]; P["leg[2,2]"] = [F(v) for v in legtype(2, 2, N)]; P["leg[4,3]"] = [F(v) for v in legtype(4, 3, N)]
    return P
def thdet(pos, neg, hk, a0, h0, e, c, n):
    ent = []
    for i in range(n):
        for j in range(n):
            k = i - j
            t = a0 if k == 0 else (pos[k] if k > 0 else neg[-k])
            m = i + j + c
            h = h0 if m == 0 else hk[m]
            ent.append(t + e * h)
    return flint.fmpq_mat(n, n, ent).det()
TYPES = [(e, c) for e in (1, -1) for c in (0, 1, 2, 3)]
def scan(triples, out):
    raw = hits = 0; seen = {}
    with open(out, "w") as fo:
        for name, pos, neg, hk, a0s in triples:
            for vn, a0, h0 in a0s:
                for (e, c) in TYPES:
                    raw += 1; ok = True
                    for n in (5, 6, 7):
                        d = toF(thdet(pos, neg, hk, a0, h0, e, c, n))
                        if d != 0 and not is_smooth(d, sb(n)): ok = False; break
                    if not ok: continue
                    vals = [toF(thdet(pos, neg, hk, a0, h0, e, c, n)) for n in range(1, 11)]
                    if not round_seq(vals, min_big=3): continue
                    key = tuple(abs(v) for v in vals); dup = seen.get(key); seen.setdefault(key, f"{name}|{vn}|{e:+d}H{c}")
                    hits += 1
                    fo.write(json.dumps({"name": name, "a0": vn, "eps": e, "c": c, "dup_of": dup, "vals": [str(v) for v in vals]}) + "\n"); fo.flush()
    return raw, hits, len(seen)
if __name__ == "__main__":
    P = {k: [Q(v) for v in s] for k, s in pool().items()}
    names = list(P)
    which = sys.argv[1]
    t0 = time.time()
    if which == "1":
        with budget("S2-round", "wave2 scanB1: non-symmetric Toeplitz symbol (pos seq p, neg seq q) +- Hankel(p), 8 a(0) variants, 8 types") as b:
            def gen():
                for p in names:
                    if p == "zero": continue
                    for q in names:
                        if q == p: continue
                        a, bq = P[p][0], P[q][0]
                        yield (f"{p} || {q}", P[p], P[q], P[p], [("p0", a, a), ("q0", bq, bq), ("p0+q0", a + bq, a + bq), ("p0+q0-1", a + bq - 1, a + bq - 1), ("0", fq(0), fq(0)), ("p0+1", a + 1, a + 1), ("p0-1", a - 1, a - 1), ("T:p0+q0-1,H:p0", a + bq - 1, a)])
            raw, hits, distinct = scan(gen(), "out/scanB1%s.jsonl" % SUF); b["raw_hypotheses"] = raw
    else:
        with budget("S2-round", "wave2 scanB2: symmetric Toeplitz(p) +- Hankel(h), h != p, a(0) variants, 8 types") as b:
            def gen():
                for p in names:
                    if p == "zero": continue
                    for h in names:
                        if h == p: continue
                        a, bh = P[p][0], P[h][0]
                        yield (f"T:{p} H:{h}", P[p], P[p], P[h], [("p0,h0", a, bh), ("p0+1,h0", a + 1, bh), ("p0-1,h0", a - 1, bh), ("p0+2,h0", a + 2, bh), ("p0,h0+1", a, bh + 1), ("p0,h0-1", a, bh - 1), ("2p0-1,h0", 2 * a - 1, bh), ("2p0,h0", 2 * a, bh)])
            raw, hits, distinct = scan(gen(), "out/scanB2%s.jsonl" % SUF); b["raw_hypotheses"] = raw
    print(f"scanB{which}: pool {len(names)}, raw {raw}, hits {hits}, distinct {distinct}, {time.time()-t0:.0f}s")
