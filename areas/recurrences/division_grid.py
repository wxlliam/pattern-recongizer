"""Grid search over division recurrences; writes data/division_grid.json."""
import sys, json, itertools, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).parent))
from division import padic_first_fail, goebel, direct_first_fail
from hunter import budget
HERE = Path(__file__).parent
sys.set_int_max_str_digits(0)
NMAX = 2000
out = {"goebel": [], "somos": []}
with budget("S4-recurrences", "division grid") as b:
    t0 = time.time()
    G = out["goebel"]
    for m in range(2, 10):
        for a in range(2, 31):
            G.append(dict(fam="G1", m=m, a=a, d=0, fail=goebel(m, a, NMAX)))
    print("G1 done", time.time() - t0, flush=True)
    for d in (1, 2, 3, 4):
        for m in (2, 3, 4):
            for a in range(1, 13):
                G.append(dict(fam="G1d", m=m, a=a, d=d, fail=goebel(m, a, NMAX, d)))
    for a in range(1, 11):
        for bb in range(a + 1, 11):
            f = padic_first_fail(lambda n, s, M: (((n - 1) * s[0] + s[1] * s[1]) % M, ((n - 1) * s[1] + s[0] * s[0]) % M),
                                 (a, bb), 2, NMAX)
            G.append(dict(fam="G2", a=a, b=bb, fail=f))
    for a in range(1, 9):
        for bb in range(1, 9):
            f = padic_first_fail(lambda n, s, M: (((n - 1) * s[0] + s[0] * s[1]) % M, s[0] * n % M), (bb, a), 3, NMAX)
            G.append(dict(fam="G3", a=a, b=bb, fail=f))
    for a in range(1, 31):
        f = padic_first_fail(lambda n, s, M: ((n - 1) * s[0] * (1 + s[0]) % M,), (a,), 2, NMAX)
        G.append(dict(fam="G8", a=a, fail=f))
    for a, bb, c in itertools.product(range(1, 6), repeat=3):
        if (a, bb, c) != min((a, bb, c), (bb, c, a), (c, a, bb)) or a == bb == c: continue
        f = padic_first_fail(lambda n, s, M: (((n - 1) * s[0] + s[1] * s[1]) % M, ((n - 1) * s[1] + s[2] * s[2]) % M,
                                              ((n - 1) * s[2] + s[0] * s[0]) % M), (a, bb, c), 2, NMAX)
        G.append(dict(fam="G9", a=a, b=bb, c=c, fail=f))
    for a in range(1, 21):
        f = padic_first_fail(lambda n, s, M: (s[0] * (n - 1 + s[0] + s[0] * s[0]) % M,), (a,), 2, NMAX)
        G.append(dict(fam="G12", a=a, fail=f))
    print("goebel done", time.time() - t0, flush=True)
    json.dump(G, open(HERE / "data/goebel_grid.json", "w"))
    S = out["somos"]
    def run(k, name, rhs, inits, nmax=150):
        for init in inits:
            f, x = direct_first_fail(k, rhs, list(init), nmax, maxbits=150000)
            S.append(dict(k=k, name=name, init=list(init), fail=f, n_terms=len(x), terms=[str(t) for t in x[:45] if abs(t).bit_length() < 3000],
                          maxbits=max(abs(t).bit_length() for t in x)))
    # order 2
    for a3, a2, a1, a0 in itertools.product((0, 1), (0, 1, 2), range(-2, 3), range(-3, 4)):
        if a3 == 0 and a2 == 0: continue
        run(2, f"x(n)x(n-2) = {a3}u^3+{a2}u^2+{a1}u+{a0}", lambda u, c=(a3, a2, a1, a0): c[0]*u**3 + c[1]*u*u + c[2]*u + c[3],
            [(1, 1), (1, 2), (1, 3), (2, 3)])
    # order 3
    monos3 = [(i, j) for i in range(0, 4) for j in range(0, 4) if 1 <= i + j <= 3]
    for r in (1, 2):
        for ms in itertools.combinations(monos3, r):
            for c in range(-3, 4):
                run(3, "x(n)x(n-3) = " + " + ".join(f"u^{i}v^{j}" for i, j in ms) + f" + {c}",
                    lambda u, v, ms=ms, c=c: sum(u**i * v**j for i, j in ms) + c, [(1, 1, 1), (1, 1, 2), (1, 2, 3)])
    # order 4: alpha*u*w + beta*v^2 + c  and general pairs of degree-2 monomials
    for al, be, c in itertools.product((1, 2, 3), (1, 2, 3), range(-4, 5)):
        run(4, f"x(n)x(n-4) = {al}uw + {be}v^2 + {c}", lambda u, v, w, al=al, be=be, c=c: al*u*w + be*v*v + c,
            [(1, 1, 1, 1), (1, 1, 1, 2), (1, 2, 3, 5)])
    monos4 = [(1,0,0),(0,1,0),(0,0,1),(2,0,0),(0,2,0),(0,0,2),(1,1,0),(1,0,1),(0,1,1)]
    for ms in itertools.combinations(monos4, 2):
        if set(ms) == {(1,0,1),(0,2,0)}: continue
        for c in range(-2, 3):
            run(4, "x(n)x(n-4) = " + " + ".join(f"u^{i}v^{j}w^{l}" for i, j, l in ms) + f" + {c}",
                lambda u, v, w, ms=ms, c=c: sum(u**i * v**j * w**l for i, j, l in ms) + c, [(1, 1, 1, 1), (1, 1, 1, 2)])
    for al, be, c in itertools.product((1, 2), (1, 2), range(-4, 5)):
        run(5, f"x(n)x(n-5) = {al}x(n-1)x(n-4) + {be}x(n-2)x(n-3) + {c}",
            lambda p, q, r, s, al=al, be=be, c=c: al*p*s + be*q*r + c, [(1,)*5, (1, 1, 1, 1, 2)])
    for c in range(-4, 5):
        run(6, f"x(n)x(n-6) = x(n-1)x(n-5) + x(n-2)x(n-4) + x(n-3)^2 + {c}",
            lambda p, q, r, s, t, c=c: p*t + q*s + r*r + c, [(1,)*6])
        run(7, f"x(n)x(n-7) = x(n-1)x(n-6) + x(n-2)x(n-5) + x(n-3)x(n-4) + {c}",
            lambda p, q, r, s, t, u, c=c: p*u + q*t + r*s + c, [(1,)*7])
    b["raw_hypotheses"] = len(G) + len(S)
    print("somos done", time.time() - t0, len(S), flush=True)
json.dump(out, open(HERE / "data/division_grid.json", "w"))
