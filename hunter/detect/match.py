"""Sequence matching and the evidence accounting ("surplus bits").

Surplus bits is the engine's guard against the look-elsewhere effect.  A pattern
found by comparing a million pairs of sequences needs about 20 more bits of
agreement than one found by comparing a single pair, before it means anything.
"""
from __future__ import annotations

import math
from collections import defaultdict
from typing import Callable, Iterable


def info_bits(terms: Iterable[int]) -> float:
    """Rough information content of a list of integers: sum of log2(|t|+2)."""
    return sum(math.log2(abs(int(t)) + 2) for t in terms)


def surplus_bits(matched_terms: Iterable[int], fitted_params: int = 0, hypotheses_tried: int = 1,
                 bits_per_param: float = 8.0) -> float:
    """Evidence in a match beyond what chance and fitting would give.

    matched_terms    the values that agreed and were NOT used to fit anything
    fitted_params    number of free parameters chosen to make the pattern fit
    hypotheses_tried number of (object, pattern) combinations examined in the search
    """
    return (info_bits(matched_terms) - fitted_params * bits_per_param
            - math.log2(max(hypotheses_tried, 1)))


# ---------------------------------------------------------------- transforms

def t_identity(s): return list(s)
def t_shift1(s): return list(s[1:])
def t_shift2(s): return list(s[2:])
def t_abs(s): return [abs(x) for x in s]
def t_diff(s): return [s[i + 1] - s[i] for i in range(len(s) - 1)]
def t_psum(s):
    out, t = [], 0
    for x in s:
        t += x
        out.append(t)
    return out
def t_binomial(s):
    """b(n) = sum_k C(n,k) a(k)"""
    out = []
    for n in range(len(s)):
        c, t = 1, 0
        for k in range(n + 1):
            t += c * s[k]
            c = c * (n - k) // (k + 1)
        out.append(t)
    return out
def t_inv_binomial(s):
    out = []
    for n in range(len(s)):
        c, t = 1, 0
        for k in range(n + 1):
            t += (-1) ** (n - k) * c * s[k]
            c = c * (n - k) // (k + 1)
        out.append(t)
    return out
def t_bisect0(s): return list(s[0::2])
def t_bisect1(s): return list(s[1::2])

TRANSFORMS: dict[str, Callable] = {
    "id": t_identity, "shift1": t_shift1, "shift2": t_shift2, "abs": t_abs, "diff": t_diff,
    "psum": t_psum, "binomial": t_binomial, "inv_binomial": t_inv_binomial,
    "bisect_even": t_bisect0, "bisect_odd": t_bisect1,
}


def is_boring(s: list[int], min_distinct: int = 5) -> bool:
    """Constant, tiny-valued or near-empty sequences match everything; skip them."""
    tail = s[2:]
    return len(set(tail)) < min_distinct or max((abs(x) for x in s), default=0) < 6


def cluster_equal(seqs: dict[str, list[int]], min_terms: int = 10, skip_boring: bool = True
                  ) -> list[list[str]]:
    """Group names whose sequences agree on their common prefix (>= min_terms terms)."""
    buckets = defaultdict(list)
    for name, s in seqs.items():
        if len(s) < min_terms or (skip_boring and is_boring(s)):
            continue
        buckets[tuple(s[:min_terms])].append(name)
    out = []
    for names in buckets.values():
        if len(names) < 2:
            continue
        # refine by full common prefix
        groups: list[list[str]] = []
        for nm in names:
            for g in groups:
                ref = seqs[g[0]]
                k = min(len(ref), len(seqs[nm]))
                if ref[:k] == seqs[nm][:k]:
                    g.append(nm)
                    break
            else:
                groups.append([nm])
        out.extend(g for g in groups if len(g) > 1)
    return out


def cross_match(seqs: dict[str, list[int]], min_terms: int = 10,
                transforms: Iterable[str] = ("id", "shift1", "diff", "psum", "binomial", "inv_binomial"),
                ) -> list[dict]:
    """Find pairs (A, T(B)) that agree on >= min_terms terms, T from a small transform menu.

    Returns hits with the number of agreeing terms and surplus bits already corrected
    for the size of the comparison family.
    """
    index = defaultdict(list)          # prefix -> [(name, offset)], offset = terms dropped from the front
    for name, s in seqs.items():
        for off in (0, 1):
            t = s[off:]
            if len(t) >= min_terms and not is_boring(t):
                index[tuple(t[:min_terms])].append((name, off))
    tlist = list(transforms)
    tried = max(len(seqs) * (len(seqs) - 1) * len(tlist), 1)
    hits = []
    for name, s in seqs.items():
        for tn in tlist:
            if tn == "id":
                continue
            t = TRANSFORMS[tn](s)
            if len(t) < min_terms or is_boring(t):
                continue
            for other, off in index.get(tuple(t[:min_terms]), []):
                if other == name:
                    continue
                ref = seqs[other][off:]
                k = min(len(t), len(ref))
                if t[:k] == ref[:k]:
                    hits.append({"a": other, "a_offset": off, "b": name, "transform": tn, "terms": k,
                                 "surplus_bits": surplus_bits(t[2:k], 0, tried)})
    return hits
