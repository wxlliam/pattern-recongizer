"""Reproduce S2-0050: see check_mrr.py (same directory).  Usage: .venv/bin/python areas/round/wave2/check_S2-0050.py [NMAX=40]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import check_mrr
check_mrr.main(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
