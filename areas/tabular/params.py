"""Run parameters.  Every threshold the search uses lives here, so a run records exactly what it used."""
from __future__ import annotations

import dataclasses
from dataclasses import dataclass


@dataclass
class Params:
    threshold_bits: float = 10.0   # surplus bits needed on the holdout, after subtracting log2(hypotheses tried)
    min_effect: float = 0.10       # smallest |effect| (rank-biserial / rank correlation) worth reporting
    disc_p: float = 1e-3           # discovery screen: two-sided p-value
    holdout_frac: float = 0.40     # last 40% by time is the holdout
    min_group: int = 20            # smallest group on either side of a comparison
    max_lag: int = 3               # lead-lag: X at t versus Y at t+1..max_lag
    cost: float = 0.0005           # per-period cost charged against trading-like lead-lag effects
    scramble_k: int = 5            # scrambled copies for the shuffled-data control
    seed: int = 0
    outlier_k: float = 8.0         # robust sigmas for an "unusual value"
    rule_rate: float = 0.90        # an exact rule "holds" if it matches at least this share of rows
    sign_rate: float = 0.99        # a sign convention needs 99%: a column with 1 row in 30 of the other sign
                                   # is a mix of debits and credits (refunds, salary), not a broken convention
    min_rule_rows: int = 20
    max_series: int = 40           # cap on series entering the lead-lag pair search
    max_threshold_cols: int = 25   # cap on numeric columns used as threshold features
    regime_grid: int = 20          # candidate shift dates per column

    def to_json(self) -> dict:
        return dataclasses.asdict(self)
