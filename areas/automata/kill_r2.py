"""Kill tests for radius-2 two-colour totalistic rules from one cell (codes 2, 14, 30, 34) and
3-colour totalistic rules with 2-regular counts: closed forms / 2-regular relations on a long run."""
import sys; sys.path.insert(0,'.'); sys.path.insert(0,'areas/automata')
from gen1d import totalistic
from detect import kregular_kill
T = int(sys.argv[1]) if len(sys.argv) > 1 else 4096
wt = lambda n: bin(n).count("1")
d = totalistic(2, 2, 2, T)["nonzero"]
bad = [n for n in range(T+1) if d[n] != (5 if n % 2 else 1) * 2 ** wt(n // 2)]
print("r2 code 2: a(2n)=2^wt(n), a(2n+1)=5*2^wt(n): first mismatch", bad[:1], "tested n <=", T)
for code in (14, 30, 34, 42, 6):
    s = totalistic(code, 2, 2, T)["nonzero"]
    print("r2 code", code, kregular_kill(s[:T], 2, 4, L0=24), s[:20])
for code, key in ((1749,"total"),(1749,"nonzero"),(291,"total"),(453,"total"),(1911,"total"),(129,"total"),(75,"total"),(1533,"total"),(426,"total"),(723,"total"),(1482,"total"),(57,"total"),(15,"total")):
    s = totalistic(code, 3, 1, T)[key]
    print("3c code", code, key, kregular_kill(s[:T], 2, 4, L0=24), s[:16])
