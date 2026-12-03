"""The explain-away stage: reasons a true pattern is a lemma rather than a discovery.

`auto_explain` returns tags describing generic structure of a sequence.  The
hunters use them like this:

  * an equality between two sequences that are both C-finite *by construction*
    (transfer matrix, linear recurrence, rational generating function) is proved by
    checking order(A)+order(B) terms  ->  truth = Proven, status = lemma
  * a congruence a(n) mod m for a C-finite or polynomial sequence is automatic
    (eventual periodicity)  ->  lemma
  * "a(p) == a(1) mod p" for a(n) = trace(M^n) or any Gauss-congruence sequence
    is automatic  ->  lemma
  * anything explained by Lucas / Kummer for a single binomial coefficient  ->  lemma

Guessing that a sequence is C-finite is not a proof that it is; the tags say
"guessed" unless the caller certifies the structure.
"""
from __future__ import annotations

from fractions import Fraction

from .detect import recur
from .detect.series import mobius, _divisors

GENERIC_REASONS = {
    "cfinite_equality": "Both sides satisfy linear recurrences with constant coefficients of orders r and s; "
                        "their difference satisfies one of order <= r+s, so agreement on r+s consecutive "
                        "terms proves equality.",
    "cfinite_periodic_mod": "A sequence with a constant-coefficient integer recurrence is eventually periodic "
                            "modulo every m (finitely many states).",
    "polynomial_mod": "A polynomial sequence is periodic modulo every m.",
    "gauss_congruence": "sum_{d|n} mu(n/d) a(d) == 0 (mod n) holds for traces of integer matrix powers and "
                        "for counts of period-n points; a(p) == a(1) (mod p) is a special case.",
    "lucas": "Lucas' theorem: C(n,k) mod p is the product of binomials of the base-p digits.",
    "kummer": "Kummer's theorem: v_p(C(n,k)) is the number of carries when adding k and n-k in base p.",
    "symmetry": "The two objects are exchanged by an obvious symmetry (reverse, complement, inverse, "
                "reflection, conjugation, colour swap).",
    "definition": "The statement is the definition of one side rewritten.",
    "transfer_matrix": "Counts of objects built column by column from a finite state set are C-finite.",
}


def auto_explain(seq: list[int], certified: tuple[str, ...] = ()) -> list[str]:
    """Structural tags for a sequence.  `certified` lists structure known by construction."""
    tags = list(certified)
    poly = recur.polynomial(seq)
    if poly:
        tags.append(f"polynomial(deg={poly['degree']},guessed)")
    cf = recur.cfinite(seq)
    if cf and not poly:
        tags.append(f"cfinite(order={cf['order']},guessed)")
    if not cf:
        hg = recur.hypergeometric(seq)
        if hg:
            tags.append(f"hypergeometric(deg={hg['degree']},guessed)")
        else:
            pr = recur.precursive(seq)
            if pr:
                tags.append(f"precursive(order={pr['order']},deg={pr['degree']},guessed)")
    if len(seq) > 13 and satisfies_gauss(seq):
        tags.append("gauss_congruence(observed)")
    return tags


def satisfies_gauss(seq: list[int], start: int = 1) -> bool:
    """Does sum_{d|n} mu(n/d) a(d) == 0 mod n hold for all available n >= 1?  (seq[n] = a(n))"""
    for n in range(max(start, 1), len(seq)):
        if sum(mobius(n // d) * seq[d] for d in _divisors(n)) % n:
            return False
    return True


def prove_cfinite_equality(a: list[int], b: list[int], order_a: int, order_b: int) -> dict:
    """Finite certificate for a(n) == b(n) when both recurrence orders are certified.

    The caller must know (not guess) that a and b satisfy constant-coefficient linear
    recurrences of orders <= order_a and <= order_b.
    """
    need = order_a + order_b
    if min(len(a), len(b)) < need:
        return {"proved": False, "reason": f"need {need} terms, have {min(len(a), len(b))}"}
    if a[:need] != b[:need]:
        k = next(i for i in range(need) if a[i] != b[i])
        return {"proved": False, "reason": f"differ at index {k}"}
    return {"proved": True, "terms_checked": need, "argument": GENERIC_REASONS["cfinite_equality"]}


def cfinite_recurrence_certificate(seq: list[int], order_bound: int) -> dict | None:
    """Given a certified order bound, the guessed recurrence is exact once 2*order_bound
    terms fit (the minimal recurrence is determined by that many terms)."""
    rec = recur.cfinite(seq, margin=0)
    if rec is None or len(seq) < 2 * order_bound:
        return None
    return {"order": rec["order"], "coeffs": [str(Fraction(c)) for c in rec["coeffs"]],
            "certified_by": f"order bound {order_bound}, {len(seq)} terms"}
