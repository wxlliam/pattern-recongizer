"""Division recurrences: exact integrality tests.

padic_first_fail : Goebel-type recurrences (doubly exponential growth), tested one prime at a time
                   modulo p^e, giving up one power of p for each p divided out.  Exact.
direct_first_fail: Somos-type recurrences (quadratic-exponential growth), exact big integers.
"""
import sys, json, itertools
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hunter.detect import congr

def vp(n, p):
    v = 0
    while n % p == 0:
        n //= p; v += 1
    return v

def padic_first_fail(step, init, n0, nmax, denom=lambda n: n):
    """x(n) = step(n, state, M) / denom(n) for n = n0..nmax, state = tuple of the previous values
    (step returns the tuple of numerators of the new state's *new* components; see callers).
    Returns the first n at which some component is not an integer, or None."""
    worst = None
    for p in congr.primes_upto(nmax):
        top = nmax if worst is None else worst - 1
        if top < n0: break
        vs = {n: vp(denom(n), p) for n in range(n0, top + 1)}
        e = sum(vs.values()) + 1
        M = p ** e
        state = tuple(x % M for x in init)
        for n in range(n0, top + 1):
            nums = step(n, state, M)
            v = vs[n]
            if v:
                q = p ** v
                if any(num % q for num in nums):
                    worst = n; break
                e -= v; M = p ** e
                inv = pow(denom(n) // q, -1, M)
                state = tuple((num // q) * inv % M for num in nums)
            else:
                inv = pow(denom(n), -1, M)
                state = tuple(num * inv % M for num in nums)
    return worst

def goebel(m, a, nmax, d=0):
    """x(1) = a, (n+d) x(n) = x(n-1) * (x(n-1)^(m-1) + n + d - 1)  [= (n+d-1) x(n-1) + x(n-1)^m]."""
    return padic_first_fail(lambda n, s, M: ((s[0] * (pow(s[0], m - 1, M) + n + d - 1)) % M,), (a,), 2, nmax,
                            denom=lambda n: n + d)

def direct_first_fail(k, rhs, init, nmax, maxbits=400000):
    """x(n) * x(n-k) = rhs(x(n-1), ..., x(n-k+1)); init = x(0..k-1).  Returns (first failing n or None, list)."""
    x = list(init)
    for n in range(k, nmax + 1):
        num = rhs(*[x[n - i] for i in range(1, k)])
        den = x[n - k]
        if den == 0: return ("zero", n), x
        q, r = divmod(num, den)
        if r: return n, x
        x.append(q)
        if q.bit_length() > maxbits: return None, x
    return None, x

if __name__ == "__main__":
    # calibration
    print("Goebel m=2..7:", [goebel(m, 2, 300) for m in range(2, 8)], "expected 43, 89, 97, 214, 19, 239")
    f, x = direct_first_fail(4, lambda a, b, c: a * c + b * b, [1, 1, 1, 1], 200)
    print("Somos-4:", f, x[:12])
    for k in range(4, 10):
        def rhs(*m, k=k):
            return sum(m[i - 1] * m[k - i - 1] for i in range(1, k // 2 + 1))
        f, x = direct_first_fail(k, rhs, [1] * k, 400)
        print("Somos-%d first non-integer index (0-based):" % k, f, "computed", len(x))
