"""Shared helpers: rule symmetries for elementary CA."""
def refl(r):
    out = 0
    for p in range(8):
        a, b, c = (p >> 2) & 1, (p >> 1) & 1, p & 1
        if (r >> p) & 1:
            out |= 1 << (c * 4 + b * 2 + a)
    return out
def comp(r):
    out = 0
    for p in range(8):
        if not (r >> p) & 1:
            out |= 1 << (7 - p)
    return out
def eq_class(r):
    return sorted({r, refl(r), comp(r), refl(comp(r))})
REPS88 = sorted({eq_class(r)[0] for r in range(256)})
# single-seed census: even rules (000 -> 0), up to reflection only
EVEN_REPS = sorted({min(r, refl(r)) for r in range(0, 256, 2)})
assert len(REPS88) == 88
