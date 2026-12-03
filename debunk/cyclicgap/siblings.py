"""Edge / sibling statements: is each hypothesis needed?"""
from attack1 import A_dp, B_count
def first_diff(m, M, r, N=60):
    a = A_dp(N, m, M, r); b = B_count(N, m, M, r)
    return next((n for n in range(N + 1) if a[n] != b[n]), None)
print("hypotheses satisfied, M=m (vacuous conditions):", first_diff(3, 3, (0, 1, 2)), first_diff(5, 5, (0, 1, 2, 3, 4)))
print("r_j not = j mod m   (m=3,M=6,r=(2,1)):", first_diff(3, 6, (0, 2, 1)))
print("r_j not = j mod m   (m=3,M=6,r=(1,3)):", first_diff(3, 6, (0, 1, 3)))
print("M not multiple of m (m=3,M=7,r=(1,2)):", first_diff(3, 7, (0, 1, 2)))
print("M not multiple of m (m=2,M=5,r=(1)):", first_diff(2, 5, (0, 1)))
print("r_j > M             (m=2,M=4,r=(5)):", first_diff(2, 4, (0, 5)))
print("r_0 != 0            (m=2,M=4,r0=2,r1=1):", first_diff(2, 4, (2, 1)))
