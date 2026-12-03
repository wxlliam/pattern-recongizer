"""Scan det[c*delta_ij + A(i+r, j+s)] for two-index combinatorial arrays A (Andrews-type 'I + M' determinants)."""
import sys, json
from math import comb
from functools import lru_cache
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).parent))
import flint
from detscan import lpf
@lru_cache(None)
def dela(i, j):
    if i == 0 or j == 0: return 1
    return dela(i - 1, j) + dela(i, j - 1) + dela(i - 1, j - 1)
@lru_cache(None)
def schr(i, j):       # Schroeder-type array: paths with steps E, N, NE from (0,0) to (i,j) staying on or below the diagonal (j <= i)
    if j > i or j < 0: return 0
    if i == 0: return 1
    return schr(i - 1, j) + schr(i, j - 1) + schr(i - 1, j - 1)
def ballot(i, j): return (comb(i + j, j) - (comb(i + j, j - 1) if j else 0)) if j <= i else 0
def nara(i, j): return comb(i + j, i) * comb(i + j + 1, i) // (i + j + 1)   # Narayana-type symmetric array
ARR = {"binom(i+j,i)": lambda i, j: comb(i + j, i), "Delannoy(i,j)": dela, "Schroeder-tri(i,j)": schr, "ballot(i,j)": ballot,
       "Narayana(i,j)": nara, "binom(2i+j,j)": lambda i, j: comb(2 * i + j, j), "binom(i+j,i)^2": lambda i, j: comb(i + j, i) ** 2,
       "binom(i+j,i)2^j": lambda i, j: comb(i + j, i) * 2 ** j, "Delannoy(i,j)2^j": lambda i, j: dela(i, j) * 2 ** j,
       "binom(2i+2j,i+j)": lambda i, j: comb(2 * i + 2 * j, i + j), "Delannoy(2i,j)": lambda i, j: dela(2 * i, j), "binom(i+2j,i)": lambda i, j: comb(i + 2 * j, i),
       "trinomial": lambda i, j: sum(comb(i + j, k) * comb(i + j - k, i - k) for k in range(0, min(i, j) + 1) if True) if False else dela(i, j) - 0,
       "Delannoy(i,j)(-1)^j": lambda i, j: dela(i, j) * (-1) ** j, "binom(i+j,i)(-1)^j": lambda i, j: comb(i + j, i) * (-1) ** j,
       "binom(i+j,i)3^j": lambda i, j: comb(i + j, i) * 3 ** j, "sum_k C(i,k)C(j,k)3^k": lambda i, j: sum(comb(i, k) * comb(j, k) * 3 ** k for k in range(min(i, j) + 1)),
       "sum_k C(i,k)C(j,k)2^k": lambda i, j: sum(comb(i, k) * comb(j, k) * 2 ** k for k in range(min(i, j) + 1))}
N = 12; cnt = 0
for name, A in ARR.items():
    for c in (1, -1, 2, -2, 3):
        for r in (0, 1, 2):
            for s in (0, 1, 2):
                cnt += 1
                d = [int(flint.fmpz_mat(n, n, [(c if i == j else 0) + A(i + r, j + s) for i in range(n) for j in range(n)]).det()) for n in range(1, N + 1)]
                if not all(d) or abs(d[-1]).bit_length() < 40: continue
                lps = [lpf(x) for x in d]
                if all(l is not None and l <= 4 * n + 12 for n, l in enumerate(lps, 1)):
                    print(f"{name:24} c={c:2} r={r} s={s} maxlp={max(lps)}", d[:7], flush=True)
print("screened", cnt)
