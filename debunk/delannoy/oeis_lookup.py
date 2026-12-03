import sys, json
sys.path.insert(0, '.')
from hunter.prior_art import oeis
from flint import fmpz_mat
from math import comb, isqrt
D = [sum(comb(n, k) * comb(n + k, k) for k in range(n + 1)) for n in range(60)]
def det(kind, n):
    def e(i, j):
        a = D[abs(i - j)]
        return {'T': a, 'U': a - D[i+j+1], 'V': a + D[i+j], 'W': a + D[i+j+1], 'X': a - D[i+j+2], 'H0': D[i+j], 'H1': D[i+j+1]}[kind]
    return int(fmpz_mat(n, n, [e(i, j) for i in range(n) for j in range(n)]).det())
N = 11
seqs = {}
for k in 'TUVWX':
    seqs[k] = [det(k, n) for n in range(1, N)]
seqs['|U|/2^n'] = [abs(det('U', n)) // 2**n for n in range(1, N)]
seqs['|U|/2^(2n-1)'] = [abs(det('U', n)) // 2**(2*n-1) for n in range(1, N)]
seqs['|V|/2^(2n-1)'] = [abs(det('V', n)) // 2**(2*n-1) for n in range(1, N)]
seqs['|V|/2'] = [abs(det('V', n)) // 2 for n in range(1, N)]
seqs['S'] = [isqrt(abs(det('W', 2*m+1))) for m in range(0, 7)]
seqs['S/2'] = [isqrt(abs(det('W', 2*m+1)))//2 for m in range(0, 7)]
seqs['|X|/12'] = [abs(det('X', n)) // 12 for n in range(1, N)]
seqs['|X|'] = [abs(det('X', n)) for n in range(1, N)]
seqs['Tnonzero'] = [abs(det('T', n)) for n in range(1, 14) if n % 4]
seqs['Uratio'] = [abs(det('U', n+1)) // abs(det('U', n)) for n in range(1, N)]
seqs['Vratio'] = [abs(det('V', n+1)) // abs(det('V', n)) for n in range(1, N)]
seqs['Xratio'] = [abs(det('X', n+1)) // abs(det('X', n)) for n in range(1, N)]
for k, s in seqs.items():
    r = oeis.lookup_local([abs(v) for v in s], candidate='S2-0004', note='debunk delannoy ' + k)
    print(k, s[:8])
    print('   ->', {kk: (vv if not isinstance(vv, list) else vv[:6]) for kk, vv in r.items() if kk not in ('terms',)})
