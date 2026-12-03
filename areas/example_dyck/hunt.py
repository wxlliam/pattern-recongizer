"""Worked example of one pass through the pipeline (dry run by default).

    python -m hunter hunt example_dyck            # print what would be recorded
    python -m hunter hunt example_dyck --write    # also append to ledger/shards/S0-example.jsonl

The "discovery": Dyck paths counted by brute force satisfy a two-term recurrence.
It is of course known; the point is to show every stage doing its job.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hunter import Ledger, budget, kill, explain
from hunter.detect import recur, match
from hunter.prior_art import oeis


def dyck(n: int) -> int:
    """Lattice paths of 2n up/down steps that never go below 0, by dynamic programming."""
    row = {0: 1}
    for _ in range(2 * n):
        nxt: dict[int, int] = {}
        for h, c in row.items():
            nxt[h + 1] = nxt.get(h + 1, 0) + c
            if h:
                nxt[h - 1] = nxt.get(h - 1, 0) + c
        row = nxt
    return row.get(0, 0)


def main(write: bool) -> None:
    strategy = "S0-example"
    with budget(strategy, "dyck paths") as b:
        # 1. generate, on a discovery range
        disc = [dyck(n) for n in range(20)]
        # 2. detect
        rec = recur.hypergeometric(disc)
        b["raw_hypotheses"] = 1
        assert rec, "no pattern"
        (c0, c1), (d0, d1) = rec["polys"]
        formal = f"({d0} + {d1}*n) * a(n+1) + ({c0} + {c1}*n) * a(n) = 0 for all n >= 0, a(n) = number of Dyck paths of semilength n"
        # 3. kill: holdout range n = 20..200, never looked at above
        cache = {}
        a = lambda n: cache.setdefault(n, dyck(n))
        res = kill.extend(lambda n: (d0 + d1 * n) * a(n + 1) + (c0 + c1 * n) * a(n) == 0, range(20, 200))
        # 4. explain away
        tags = explain.auto_explain(disc)
        # 5. prior art
        look = oeis.lookup_local(disc[:12], candidate="S0-example", note="example area")
        known = [h for h in look["hits"] if h[0] == "A000108"]
        fields = dict(
            area="lattice paths", kind="recurrence",
            statement="The number of mountain ranges with n upstrokes and n downstrokes grows by the rule "
                      "(n+2) * next = (4n+2) * current.",
            formal=formal, source="recur.hypergeometric on brute-force Dyck path counts",
            discovery_range="n = 0..19", truth=res.truth, truth_detail=res.truth_detail(),
            novelty="Known" if known else "Not found by us",
            novelty_detail=(f"OEIS {known[0][0]}: {known[0][1]}" if known else f"searches: {look['qid']}"),
            status="known" if known else "survivor",
            drop_reason="Catalan numbers; textbook" if known else "",
            surplus_bits=round(match.surplus_bits(disc[6:], fitted_params=4), 1), hypotheses_tried=1,
            searches=[look["qid"]], script="python -m hunter hunt example_dyck", notes="tags: " + ", ".join(tags),
        )
    for k, v in fields.items():
        print(f"{k:16} {v}")
    if write:
        print("recorded as", Ledger(strategy).add(**fields).id)


if __name__ == "__main__":
    main("--write" in sys.argv)
