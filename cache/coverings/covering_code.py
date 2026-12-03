"""Simple Python helpers for the La Jolla covering-design JSON databases.

The caller loads coverdata.json and (optionally) covers.json.  Points in
stored coverings are numbered 1,...,v.  Only pandas is needed for tables.
"""

from itertools import combinations
import pandas as pd


def _parameters(name):
    """Parse a key such as C(7,3,2)."""
    if not name.startswith('C(') or not name.endswith(')'):
        raise ValueError(f'Invalid covering-design key: {name!r}')
    parts = name[2:-1].split(',')
    if len(parts) != 3:
        raise ValueError(f'Invalid covering-design key: {name!r}')
    return tuple(int(x.strip()) for x in parts)


def get_v(C):
    return _parameters(C)[0]


def get_k(C):
    return _parameters(C)[1]


def get_t(C):
    return _parameters(C)[2]


def _name(v, k, t):
    return f'C({v},{k},{t})'


def print_improvement(imp):
    """Print an improvement [size, method, creator, timestamp]."""
    size, method, creator, timestamp = imp[:4]
    suffix = f' using {method}' if method else ''
    print(f'{size}:  {timestamp} by {creator}{suffix}')


def get_cover_data(coverdata, v, k, t):
    name = _name(v, k, t)
    if name not in coverdata:
        print(f'{name} not in database')
        return
    entry = coverdata[name]
    size, lower = entry['size'], entry['low_bd']
    print(f'{name} = {size}' if size == lower else f'{lower} <= {name} <= {size}')
    improvements = entry.get('imps', [])
    if improvements:
        # The original database convention is newest improvement first.
        print('last update ', end='')
        print_improvement(improvements[0])
    else:
        print('No improvement history recorded')


def get_cover(covers, v, k, t):
    name = _name(v, k, t)
    if name not in covers:
        print(f'{name} not in database')
        return None
    blocks = covers[name]
    print(f'{name} has {len(blocks)} blocks')
    return [v, k, t, blocks]


def show_cover(covers, v, k, t):
    C = get_cover(covers, v, k, t)
    if C is not None:
        for block in C[3]:
            print(block)


def init_tab():
    return {column: [] for column in
            ('v', 'k', 't', 'size', 'lower bd', 'creator', 'method', 'timestamp')}


def add_tab_entry(coverdata, T, C):
    v, k, t = _parameters(C)
    entry = coverdata[C]
    latest = entry.get('imps', [])
    latest = latest[0] if latest else (None, '', '', '')
    values = (v, k, t, entry['size'], entry['low_bd'],
              latest[2], latest[1], latest[3])
    for column, value in zip(T, values):
        T[column].append(value)


def _styled_table(T):
    styler = pd.DataFrame(T).style.set_properties(**{'text-align': 'left'})
    styler = styler.set_table_styles(
        [dict(selector='th', props=[('text-align', 'left')])])
    return styler.hide(axis='index')


def show_tab(T):
    return _styled_table(T)


def show_history(coverdata, v, k, t):
    name = _name(v, k, t)
    if name not in coverdata:
        print(f'{name} not in database')
        return None
    entry = coverdata[name]
    size, lower = entry['size'], entry['low_bd']
    print(f'{name} = {size}' if size == lower else f'{lower} <= {name} <= {size}')
    print('update history:')
    T = {column: [] for column in ('size', 'creator', 'method', 'timestamp')}
    for imp in entry.get('imps', []):
        T['size'].append(int(imp[0]))
        T['creator'].append(imp[2])
        T['method'].append(imp[1])
        T['timestamp'].append(imp[3])
    return _styled_table(T)


def is_cover(C):
    """Verify C=[v,k,t,blocks] as a (v,k,t) covering design.

    Checks block sizes, distinct points, range, and all t-subsets.
    A duplicate block is permitted but redundant.  For large coverings,
    exhaustive verification can take substantial time.
    """
    try:
        v, k, t, blocks = C
        if not all(isinstance(x, int) for x in (v, k, t)):
            return False
        if not 1 <= t <= k <= v:
            return False
        valid_points = set(range(1, v + 1))
        checked = []
        for block in blocks:
            b = set(block)
            if len(block) != k or len(b) != k or not b <= valid_points:
                return False
            checked.append(b)
        for subset in combinations(range(1, v + 1), t):
            if not any(all(x in b for x in subset) for b in checked):
                return False
        return True
    except (TypeError, ValueError):
        return False
