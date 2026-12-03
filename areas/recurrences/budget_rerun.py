"""Re-time the compiled jobs inside the budget API so that CPU and raw-hypothesis counts are logged for S4."""
import sys, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from hunter import budget
H = Path(__file__).parent
def sh(cmd): subprocess.run(cmd, shell=True, cwd=H, check=True, stdout=subprocess.DEVNULL)
with budget("S4-recurrences", "nested grid to 10^6 (C rerun for timing; 16594 runs + 3 feature tests on 3652 distinct survivors + 115600 F_r shift/complement matches)") as b:
    sh("./nested 1000000 < data/specs.txt > /dev/null"); b["raw_hypotheses"] = 16594 + 3 * 3652 + 115600
with budget("S4-recurrences", "mirrored-tree and F_r kill runs (flipcmp to 3*10^7, hofcmp to 10^7)") as b:
    sh("./flipcmp 30000000 16"); sh("./hofcmp 10000000 12"); b["raw_hypotheses"] = 15 + 4 * 11
with budget("S4-recurrences", "gcd grid discovery rerun at 10^4 (the 10^7 kill run cost about 9 CPU-minutes and is not re-timed here)") as b:
    sh("./rowland 10000 < data/rowland_specs.txt > /dev/null"); b["raw_hypotheses"] = 560
with budget("S4-recurrences", "untimed work, hypotheses only: late-failure scan (1539 runs, ~5 CPU-min), initial-condition probes (169+135), OEIS lookups of 2934 grid sequences (~12 min wall)") as b:
    b["raw_hypotheses"] = 1539 + 169 + 135
