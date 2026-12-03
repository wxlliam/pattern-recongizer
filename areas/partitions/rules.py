"""Parse rule names back into (tables, w, A, wts, ban) so any hit can be recomputed from its name."""
import re
from core import count, table_from_pred
BAN1 = {"none": frozenset(), "no1": frozenset({(1, 1)}), "no12": frozenset({(1, 1), (2, 1)})}


def g1_rule(name):
    m = re.match(r"G1(?:w(\d))?\|m=(\d+)\|D=\[(.*)\]\|(.*)", name)
    opts = m.group(3).split(",")
    W = 1 + max([int(ch) for o in opts for ch in o if ch.isdigit()] + [1])
    W = max(W, 2)
    tabs = []
    for o in opts:
        if o == "X":
            tabs.append(table_from_pred(lambda w: not w[0], W, 2))
        else:
            ds = [int(ch) for ch in o.strip("{}")]
            tabs.append(table_from_pred(lambda w, ds=ds: not (w[0] and any(w[d] for d in ds)), W, 2))
    return tabs, W, 2, [0, 1], BAN1[m.group(4)]


def census_rule(name):
    m = re.match(r"C\|K=(\d+)\|w=(\d+)\|m=(\d+)\|T=\[(.*)\]\|(.*)", name)
    K, w = int(m.group(1)), int(m.group(2))
    A = K + 1
    ban = {"none": frozenset(), "f1=0": frozenset((1, f) for f in range(1, A)),
           "f1<=1": frozenset((1, f) for f in range(2, A))}[m.group(5)]
    return [int(x) for x in m.group(4).split(",")], w, A, list(range(A)), ban


def rule(name):
    return g1_rule(name) if name.startswith("G1") else census_rule(name)


def counts(name, N, B=128):
    tabs, w, A, wts, ban = rule(name)
    return count(tabs, w, A, wts, N, ban=ban, B=B)
