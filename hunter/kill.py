"""The kill stage: extend the computation far past the range that suggested the pattern.

A pattern is "unconfirmed" until it has survived a holdout range that was not
looked at when the pattern was formed.  The rule enforced here: the holdout must
at least double the number of data points, unless the caller states that the
compute frontier was reached (and then says so in the ledger).
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable, Iterable


@dataclass
class KillResult:
    survived: bool
    tested_from: object
    tested_to: object          # last index checked (inclusive)
    n_checked: int
    counterexample: object = None
    detail: str = ""
    hit_time_limit: bool = False

    @property
    def truth(self) -> str:
        return "Tested to N" if self.survived else "Refuted"

    def truth_detail(self, unit: str = "n") -> str:
        if self.survived:
            lim = " (stopped by time limit)" if self.hit_time_limit else ""
            return f"holds for every {unit} from {self.tested_from} to N = {self.tested_to}{lim}"
        return f"fails at {unit} = {self.counterexample}: {self.detail}"


def extend(check: Callable[[object], object], indices: Iterable, time_limit_s: float = 600.0
           ) -> KillResult:
    """Run `check(i)` over `indices` (the holdout range, in increasing difficulty).

    `check` returns True / None for "holds", or False / a string describing the
    failure.  Stops at the first failure or when the time limit is exceeded.
    """
    t0 = time.time()
    first = last = None
    n = 0
    for i in indices:
        if first is None:
            first = i
        r = check(i)
        n += 1
        if r is False or isinstance(r, str):
            return KillResult(False, first, i, n, counterexample=i,
                              detail=r if isinstance(r, str) else "predicate false")
        last = i
        if time.time() - t0 > time_limit_s:
            return KillResult(True, first, last, n, hit_time_limit=True)
    return KillResult(True, first, last, n)


def compare_sequences(a: Callable[[int], int], b: Callable[[int], int], indices: Iterable[int],
                      time_limit_s: float = 600.0) -> KillResult:
    """Kill test for an equality a(n) == b(n)."""
    def check(n):
        x, y = a(n), b(n)
        return True if x == y else f"left = {x}, right = {y}"
    return extend(check, indices, time_limit_s)


def holdout_ok(discovery_points: int, holdout_points: int, frontier_reached: bool = False) -> bool:
    """The doubling rule."""
    return frontier_reached or holdout_points >= discovery_points
