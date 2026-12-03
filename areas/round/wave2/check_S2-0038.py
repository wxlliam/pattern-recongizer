"""Reproduce S2-0038: see check_gdet.py (same directory).  Usage: .venv/bin/python areas/round/wave2/check_S2-0038.py [NPROVE=12] [NMAX=40]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import check_gdet
check_gdet.main(*(int(a) for a in sys.argv[1:3]))
