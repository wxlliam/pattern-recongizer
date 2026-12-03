"""Calibration: the counter must rediscover Rogers-Ramanujan, Schur 1926, Gollnitz-Gordon, Gordon, Capparelli."""
from core import count, table_from_pred, brute, product_coeffs
from hunter.detect import series

N = 60
# Rogers-Ramanujan 1: f_i + f_{i+1} <= 1
t = table_from_pred(lambda w: w[0] + w[1] <= 1, 2, 2)
rr1 = count([t], 2, 2, [0, 1], N)
print("RR1", series.periodic_product(rr1))
assert rr1[:25] == brute(lambda l: all(l[j] - l[j + 1] >= 2 for j in range(len(l) - 1)), 24)
rr2 = count([t], 2, 2, [0, 1], N, ban={(1, 1)})
print("RR2", series.periodic_product(rr2))
# Schur: diff >= 3, no consecutive multiples of 3
ts = [table_from_pred(lambda w, r=r: not (w[0] and (w[1] or w[2] or (r == 0 and w[3]))), 4, 2) for r in range(3)]
sch = count(ts, 4, 2, [0, 1], N)
print("Schur", series.periodic_product(sch))
assert sch[:25] == brute(lambda l: all(l[j] - l[j + 1] >= (4 if l[j] % 3 == 0 else 3) for j in range(len(l) - 1)), 24)
# Gollnitz-Gordon: diff >= 2, no consecutive even parts
tg = [table_from_pred(lambda w, r=r: not (w[0] and (w[1] or (r == 0 and w[2]))), 3, 2) for r in range(2)]
gg = count(tg, 3, 2, [0, 1], N)
print("GG1", series.periodic_product(gg))
gg2 = count(tg, 3, 2, [0, 1], N, ban={(1, 1), (2, 1)})
print("GG2", series.periodic_product(gg2))
# Gordon k=3, a=3: f_i+f_{i+1} <= 2  -> parts not 0,+-3 mod 7
t3 = table_from_pred(lambda w: w[0] + w[1] <= 2, 2, 3)
g = count([t3], 2, 3, [0, 1, 2], N)
print("Gordon k=3", series.periodic_product(g))
# Capparelli: no 1, diff>=2, diff 2 only if i==2 mod 3 (smaller part i), diff 3 only if i == 0 mod 3
tc = [table_from_pred(lambda w, r=r: not (w[0] and (w[1] or (w[2] and r != 2) or (w[3] and r != 0))), 4, 2) for r in range(3)]
cap = count(tc, 4, 2, [0, 1], N, ban={(1, 1)})
print("Capparelli", series.periodic_product(cap))
print("all calibrations ran")
