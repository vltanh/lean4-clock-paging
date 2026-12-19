"""Exact miss-price ratios or their slope for small credit-CLOCK rings.

Each name is (color, index) with color 0 for cheap, 1 for expensive.
Run python3 prices.py 2 3 10 or python3 prices.py 2 3 slope.
"""
from fractions import Fraction
from argparse import ArgumentParser


def step(q, name, capacity, b, cap):
    for i, (key, c) in enumerate(q):
        if key == name:
            return q[:i] + ((key, min(c + 1, cap)),) + q[i+1:], 0
    if len(q) == capacity:
        while q[0][1]:
            key, c = q[0]
            q = q[1:] + ((key, c-1),)
        q = q[1:]
    return q + ((name, b),), 1


def canon(s, l):
    ids = [{}, {}]
    def normalize(q):
        return tuple(((h, ids[h].setdefault(i, len(ids[h]))), c)
                     for (h, i), c in q)
    return normalize(s), normalize(l)


def build(m, M, b, cap):
    assert 1 <= m < M and 0 <= b <= cap
    initial = ((), ())
    idx = {initial: 0}
    states = [initial]
    edges = []
    for s, l in states:
        keys = set(x for x, c in s+l)
        for h in (0, 1):
            keys.add((h, sum(color == h for color, i in keys)))
        row = []
        for key in sorted(keys):
            a, sm = step(s, key, m, b, cap)
            z, lg = step(l, key, M, b, cap)
            v = canon(a, z)
            if v not in idx:
                idx[v] = len(states)
                states.append(v)
            if v != (s, l) or sm or lg:
                row.append((idx[v], key[0], sm, lg))
        edges.append(row)
    return edges


def optimize(edges, W):
    """W=None restricts to cycles with zero high small misses."""
    slope = W is None
    n = len(edges)
    p, q = (1, 1) if slope else (W.numerator, W.denominator)
    assert p >= q > 0
    bound = p*n
    rows = []
    for row in edges:
        if slope:
            rows.append([(v, h*lg, sm) for v, h, sm, lg in row if not (h and sm)])
        else:
            rows.append([(v, lg*(p if h else q), sm*(p if h else q))
                         for v, h, sm, lg in row])

    def better(f):
        # Maximal score of a continuation from each vertex. All vertices
        # were reached before filtering, so any positive cycle qualifies.
        num, den = f.numerator, f.denominator
        cost = [[(v, a*den - b*num) for v, a, b in row] for row in rows]
        value = [0]*n
        for _ in range(n):
            changed = False
            for u, row in enumerate(cost):
                acc = value[u]
                for v, delta in row:
                    if delta + value[v] > acc:
                        acc = delta + value[v]
                if acc > value[u]:
                    value[u] = acc
                    changed = True
            if not slope and value[0] > 0:
                return True
            if not changed:
                return False
        return True

    low, high = Fraction(0), Fraction(bound)
    while (high-low)*4*bound*bound >= 1:
        mid = (low+high)/2
        if better(mid):
            low = mid
        else:
            high = mid
    answer = ((high+low)/2).limit_denominator(bound)
    assert low <= answer <= high and not better(answer)
    return answer


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("m", type=int)
    ap.add_argument("M", type=int)
    ap.add_argument("W", help="rational price ceiling at least 1, or slope")
    ap.add_argument("--admit", type=int, default=0)
    ap.add_argument("--cap", type=int, default=1)
    args = ap.parse_args()
    W = None if args.W == "slope" else Fraction(args.W)
    g = build(args.m, args.M, args.admit, args.cap)
    print("states", len(g), "edges", sum(map(len, g)), flush=True)
    print("slope" if W is None else "ratio", optimize(g, W))
