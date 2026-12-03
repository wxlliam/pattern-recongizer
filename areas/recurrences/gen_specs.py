"""Generate the parameter grid for nested.c (spec lines on stdout)."""
import itertools
ICS = [[1]*r for r in range(1, 9)] + [[1,2],[1,1,2],[1,2,3],[1,2,2],[2,1],[3,2,1],[1,2,3,4],[2,2],[2,2,2],
       [1,1,2,2],[1,2,2,3],[1,1,1,2],[1,2,3,4,5],[2,1,1],[1,2,1],[3,1,1],[1,1,2,3],[1,2,3,3],[2,3],[1,3]]
def lines():
    two = [(s, p) for s in range(0, 4) for p in range(1, 5)]
    for A, B in itertools.combinations_with_replacement(two, 2):
        for conv in (0, 1):
            for ic in ICS:
                if len(ic) < max(A[1], B[1]): continue
                yield f"Q2|{A[0]},{A[1]}|{B[0]},{B[1]}|c{conv}|{'.'.join(map(str,ic))} 0 2 {A[0]} {A[1]} {B[0]} {B[1]} {conv} {len(ic)} {' '.join(map(str,ic))}"
    three = [(s, p) for s in range(0, 3) for p in range(1, 4)]
    for T in itertools.combinations_with_replacement(three, 3):
        for conv in (0, 1):
            for ic in ICS:
                if len(ic) < max(t[1] for t in T): continue
                ps = ' '.join(f"{s} {p}" for s, p in T)
                yield f"Q3|{'|'.join(f'{s},{p}' for s,p in T)}|c{conv}|{'.'.join(map(str,ic))} 0 3 {ps} {conv} {len(ic)} {' '.join(map(str,ic))}"
    # Conway type: a(n) = a(a(n-i)-s) + a(n-t-a(n-j))
    for s in range(0, 3):
        for i in range(1, 4):
            for t in range(0, 3):
                for j in range(1, 4):
                    for conv in (0, 1):
                        for ic in ICS:
                            if len(ic) < max(i, j): continue
                            yield f"C2|{s},{i}|{t},{j}|c{conv}|{'.'.join(map(str,ic))} 1 2 {s} {i} {t} {j} {conv} {len(ic)} {' '.join(map(str,ic))}"
if __name__ == "__main__":
    for l in lines(): print(l)
