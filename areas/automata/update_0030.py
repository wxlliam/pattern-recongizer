"""Kill-stage extension of S6-0030 recorded in the ledger (run once, after the extension runs)."""
import sys, subprocess; sys.path.insert(0, '.')
from hunter import Ledger, budget
led = Ledger("S6-automata")
files = ["coven_all_16.txt", "coven_all_23.txt", "coven_all_26.txt", "coven_all_r78.txt", "coven_all_r9.txt", "coven_all_r9b.txt", "coven_all_r10.txt"]
with budget("S6-automata", "S6-0030 kill-stage summary (autocorrelation grouping)") as b:
    out = subprocess.run([sys.executable, "areas/automata/coven_autocorr.py"] + ["areas/automata/data/" + f for f in files], capture_output=True, text=True).stdout
    last = out.strip().splitlines()[-1]; print(last)
    assert last.endswith("classes where some statistic differs: 0")
    ncls = int(last.split()[1]); multi = int(last.split()[7])
    ngraphs = sum(1 for f in files for ln in open("areas/automata/data/" + f) if len(ln.split()) == 9)
    b["raw_hypotheses"] = ngraphs
    nmax5 = max(int(ln.split()[1]) for ln in open("areas/automata/data/coven_all_26.txt") if len(ln.split()) == 9)
c = led.update("S6-0030",
    truth_detail=f"Binary alphabet: all 1022 words of length 2..10 starting with 1 ({ncls} length/autocorrelation classes, {multi} with more than one word, most pairs not related by reversal or complement): identical statistics (unreachable states, states on cycles, number of cycles, longest cycle, longest transient, fixed points, hash of the multiset of cycle lengths) for every ring width n up to N = 23 (lengths <= 6; up to {nmax5} for the words of length <= 5 finished in time), N = 19 (lengths 7, 8, 10), N = 21 (length 9); {ngraphs} functional graphs, 0 differences. Discovery used lengths <= 5, n <= 14; everything else is holdout. Generalisation x_i -> x_i + [window = B] mod q also tested: q = 3, all words of length 2..4, n <= 10 (747 graphs) and q = 4, length 2..3, n <= 8 (416 graphs), 0 differences. Two independent implementations (C, pure Python).",
    discovery_range="binary words of length <= 5, ring widths n <= 14",
    script=".venv/bin/python areas/automata/check_S6-0030.py 5 13   (full binary range: areas/automata/run_coven_all.sh 2 6 7 23 > out.txt; .venv/bin/python areas/automata/coven_autocorr.py out.txt ; larger alphabets: .venv/bin/python areas/automata/coven3.py 3 4 10)")
shift_last = open("areas/automata/data/coven_shift.txt").read().strip().splitlines()[-1]; print(shift_last)
assert "'shift+1': 0, 'shift-1': 0" in shift_last
old = led.get("S6-0030")
c = led.update("S6-0030",
    truth_detail=c.truth_detail + " Extension: the same holds for shift o G_B and shift^-1 o G_B (the rule-154-like automata; unreachable states, cyclic states, longest transient, cycle-length multiset) for all words of length <= 7, n <= 17, 0 differences (coven_shift.py).",
    notes=old.notes + " IMPORTANT refinement (S6-0035): the functional graphs are NOT isomorphic in general. For B = 100 and B = 110 on a ring of 6 cells the in-degree histograms are {0:6, 1:52, 2:6} and {0:6, 1:54, 2:3, 4:1}, while unreachable states (6), cyclic states (55), cycle lengths (19 fixed points, 18 two-cycles) and longest transient (2) coincide. So no conjugacy can exist and the claim is about these statistics only. In-degree histograms differ only at widths n that are multiples of a period of the word (wrap-around self-overlap).")
print(c.id, c.truth_detail[:200])
if len(led.all()) == 34:
    k = led.add(area="cellular automata and sandpiles", kind="structure",
        statement="Stronger guess: two words with the same self-overlaps give flip-if-you-see-B maps whose state diagrams are the same picture (isomorphic graphs). False already on a ring of 6 cells.",
        formal="G_B as in S6-0030. Hypothesis: if |B| = |B'| and AC(B) = AC(B') then for every n the functional graphs of G_B and G_B' on {0,1}^(Z_n) are isomorphic (equivalently, the maps are conjugate by a bijection of the state set).",
        source="follow-up kill test of S6-0030: in-degree histograms (coven_shift.py)", discovery_range="implied by S6-0030 statistics, words of length <= 5, n <= 14",
        truth="Refuted", truth_detail="fails at B = 100, B' = 110, n = 6: in-degree histogram {0:6, 1:52, 2:6} versus {0:6, 1:54, 2:3, 4:1} (one state of G_110 has 4 preimages, no state of G_100 has more than 2). 14 of the 16 multi-word classes of length <= 7 show a difference at some n <= 17, always at a width that is a multiple of a period of the word.",
        novelty="Not found by us", novelty_detail="no searches run: refuted first", status="killed",
        drop_reason="counterexample at n = 6; shows that S6-0030 is not a conjugacy statement", surplus_bits=0.0, hypotheses_tried=3,
        script=".venv/bin/python areas/automata/coven_shift.py 3 6", notes="Keeps S6-0030 honest: the equal statistics are not forced by an isomorphism.")
    print(k.id, k.status)
