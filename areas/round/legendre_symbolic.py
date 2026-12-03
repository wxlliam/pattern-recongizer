import sympy as sp
x = sp.symbols('x')
P = [sp.legendre(n, x) for n in range(20)]
for name, f in [("Tsym", lambda i, j: P[abs(i - j)]), ("H0+T", lambda i, j: P[i + j] + P[abs(i - j)]),
                ("H1-T", lambda i, j: P[i + j + 1] - P[abs(i - j)]), ("H2-T", lambda i, j: P[i + j + 2] - P[abs(i - j)]),
                ("H1+T", lambda i, j: P[i + j + 1] + P[abs(i - j)]), ("H0-T", lambda i, j: P[i + j] - P[abs(i - j)])]:
    for n in range(1, 6):
        M = sp.Matrix(n, n, f)
        print(name, n, sp.factor(M.det(method='berkowitz')))
