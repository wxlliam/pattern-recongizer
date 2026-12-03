"""Helper: run nested_dump and load the sequence as a numpy array (index 0 = a(1))."""
import subprocess, numpy as np, os, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
def seq(N, kind, terms, ic, conv=0):
    """terms = [(s,p),...];  kind 0: a(n) = sum a(n-s-a(n-p));  kind 1: first term is a(a(n-p)-s)."""
    fd, path = tempfile.mkstemp(suffix=".bin"); os.close(fd)
    args = [os.path.join(HERE, "nested_dump"), str(N), path, str(kind), str(len(terms))]
    for s, p in terms: args += [str(s), str(p)]
    args += [str(conv), str(len(ic))] + [str(x) for x in ic]
    out = subprocess.run(args, capture_output=True, text=True).stdout.split()
    a = np.fromfile(path, dtype=np.int32); os.remove(path)
    return a, int(out[1])
