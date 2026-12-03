import sys
sys.path.insert(0, ".")
from hunter.prior_art import oeis
from pathlib import Path
D = Path("areas/patterns/data")
seqs = {}
for f in list(D.glob("raw_*.txt")) + list(D.glob("ext_*.txt")) + list((D / "deep").glob("d*.txt")):
    for line in f.read_text().splitlines():
        if ": " not in line: continue
        name, t = line.split(": ")
        v = [int(x) for x in t.split(",")]
        if len(v) > len(seqs.get(name, [])): seqs[name] = v
def cmp(name, an):
    s = seqs[name]; o = oeis.terms(an)
    best = None
    for st in range(0, 6):
        for i in range(0, 4):
            a, b = s[i:], o[st:]
            k = min(len(a), len(b))
            if k >= 6 and a[:k] == b[:k]:
                best = (i, st, k); break
        if best: break
    print(f"{name:40} {an} match={best} len={len(s)} last={s[-1]}")
    return best
if __name__ == "__main__":
    for name, an in [("P|3-4-2-1,4-3-2-1|der","A006603"),("I|0-1-1,12-0|all","A207081"),("R|1-00,2-01|all","A207081"),("A|0-21|all","A047970"),
                     ("A|21-0|all","A000110"),("A|02-1|all","A108304"),("A|2-1-0|all","A108304"),("A|12-0,21-0|all","A005425"),("R|1-0-0|all","A005425"),
                     ("I|0-12,0-21|all","A005425"),("P|132,3-2-1|all","A135307"),("P|1-2-3,231|all","A135307"),("P|23-1,3-2-1|der","A005043"),
                     ("P|1-32,3-2-1|cyc","A001037"),("P|23-1,32-1|totdes","A162970"),("P|3-4-1-2,4-3-2-1|der","A030186"),("P|23-1,32-1|cyc","A000085"),
                     ("Q|2-3-1,3-2-1|sq2","A317553"),("A|0-21,1-1-0|all","A007689"),("A|1-01|all","A098569"),("A|0-00,1-01|all","A121690"),
                     ("I|0-1-1,0-12|all","A121690"),("A|0-0-0,1-01|all","A124380"),("I|01-1|all","A022493"),("P|23-1,3-2-1|fix1","A187306"),
                     ("P|23-1,3-2-1|totfix","A002026"),("P|23-1,3-2-1|all","A001006"),("P|3-2-1,2-4-1-3|cyc","A001037"),("I|0-1-2,0-11|all","A052534")]:
        if name in seqs: cmp(name, an)
        else: print("missing", name)
