"""Exploration (floats only, no evidence): enumerate theta1, theta2 in (pi/N)Z, u = sin^2(t2)/sin^2(t1+t2),
v = sin^2(t1)/sin^2(t1+t2); list (b,c) = (u+v, uv) that look rational with denominator <= 400."""
import math, sys
from fractions import Fraction as F
out = {}
for N in (2, 3, 4, 5, 6, 8, 10, 12, 15, 16, 18, 20, 24, 30, 36, 60):
    for i in range(1, N):
        for j in range(i, N):
            if (i + j) % N == 0:
                continue
            t1, t2 = math.pi * i / N, math.pi * j / N
            s0 = math.sin(t1 + t2) ** 2
            u, v = math.sin(t2) ** 2 / s0, math.sin(t1) ** 2 / s0
            b, c = u + v, u * v
            fb, fc = F(b).limit_denominator(400), F(c).limit_denominator(400)
            if abs(fb - b) < 1e-9 and abs(fc - c) < 1e-9:
                out.setdefault((fb, fc), (i, j, N))
for (b, c), w in sorted(out.items()):
    print(f"b={b} c={c}  from theta1={w[0]}pi/{w[2]}, theta2={w[1]}pi/{w[2]}")
print(len(out), "rational (b,c)")
