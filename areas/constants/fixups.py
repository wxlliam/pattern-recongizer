"""Corrections applied to the S7-constants shard after record.py --write (run once each; kept for the record).
Earlier fixups (applied inline): S7-0008 formal (digit index), S7-0032 instance count 29 -> 27, S7-0036 three more rational values."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hunter import Ledger
led = Ledger("S7-constants")
def sub(cid, field, old, new):
    c = led.get(cid); v = getattr(c, field)
    if old not in v:
        print("skip (already applied?)", cid, field); return
    led.update(cid, **{field: v.replace(old, new)}); print("fixed", cid, field)
sub("S7-0007", "formal", "(d in {2,..,23} squarefree-ish list, q <= 7, b <= 4)", "(d in {2,3,5,6,7,10,11,13,14,15,17,19,21,22,23}, 1 <= q <= 7, 1 <= b <= 4, 0 <= a < q, reduced mod 1)")
sub("S7-0017", "novelty_detail", "(A028254, A028257, A059176, A161368, A059177)", "(A028254, A028257, A059176, A161368; sqrt(10) not in the local snapshot)")
sub("S7-0017", "novelty_detail", "sqrt(2), sqrt(3), sqrt(5), sqrt(7), sqrt(10)", "sqrt(2), sqrt(3), sqrt(5), sqrt(7)")
sub("S7-0041", "novelty_detail", "OEIS has e.g. Engel expansions of sinh(1), cosh(1), I_0(2).", "OEIS A068377 (Engel expansion of sinh(1)), A118239 (Engel expansion of cosh(1)); the digits of I_0(2) are the squares A000290.")
sub("S7-0003", "novelty_detail", "OEIS A028310 (Engel expansion of e).", "local OEIS lookup of the digits returns the positive integers A000027.")
sub("S7-0010", "novelty_detail", "; A173995 is about Fermat primes only", "; both continued fractions match A048650 in the local lookup (ours with the first term dropped)")
sub("S7-0027", "novelty_detail", "e.g. Melham & Shannon 1995, Kurosawa-Tachiya-Tanaka 2010 list such products; classical parametric family.", "the factorisations F(2n)+-1 = F(n+-1)L(n-+1) (parity dependent) and their Lucas-sequence analogues are textbook identities (e.g. Koshy, 'Fibonacci and Lucas Numbers with Applications'); classical parametric family, the individual products were not looked up one by one.")
