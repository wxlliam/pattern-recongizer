"""Standalone evidence for ledger candidate S2-0005 (Toeplitz+-Hankel determinants of central Delannoy numbers).
Recomputes the determinants exactly, checks the product formulas F1-F4 and prints the first terms.
Usage: .venv/bin/python areas/round/check_S2-0005.py [NMAX=40]      (NMAX=130 takes about 5 minutes)
S2-0004 = F1 (U_n), S2-0005 = F2 (V_n), S2-0006 = F3 (W_n), S2-0007 = F4 (X_n); see check_delannoy.py for the statements."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from check_delannoy import main
main(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
