"""Compute all expansions of every zoo constant at a given bracket width and run the detectors.

    python areas/constants/run_zoo.py BITS OUTFILE [name-substring]
"""
import sys, json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, zoo

def main():
    bits = int(sys.argv[1]); out = sys.argv[2]; sub = sys.argv[3] if len(sys.argv) > 3 else ""
    t0 = time.time()
    with open(out, "w") as fh:
        for name, (desc, fn) in zoo.ZOO.items():
            if sub and sub not in name:
                continue
            t1 = time.time()
            try:
                lo, hi = fn(bits)
            except Exception as e:
                fh.write(json.dumps({"name": name, "error": repr(e)}) + "\n"); continue
            ex = lib.all_expansions(lo, hi)
            flags = {k: lib.detect_all(v) for k, v in ex.items()}
            flags = {k: v for k, v in flags.items() if v}
            fh.write(json.dumps({"name": name, "desc": desc, "bits": bits, "exp": ex, "flags": flags,
                                 "sec": round(time.time() - t1, 3)}) + "\n")
    print("done", round(time.time() - t0, 1), "s")

main()
