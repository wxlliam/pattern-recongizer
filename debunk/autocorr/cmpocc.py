import sys, collections
g = collections.defaultdict(set); viol = 0; words = 0
for line in sys.stdin:
    r, n, B, ac, s, x, v = line.split(); g[(r, n, ac)].add((s, x)); viol += int(v); words += 1
bad = [k for k, v in g.items() if len(v) > 1]
print("words", words, "classes", len(g), "classes with differing history-distribution:", len(bad), bad[:5], "| lemma violations:", viol)
