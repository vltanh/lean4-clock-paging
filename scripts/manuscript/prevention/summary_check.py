"""Independent, finite checks for the batch-summary and capped-hit theorems."""
from itertools import permutations
from collections import defaultdict


def frontier(k, e, h):
    if k == 1 or e <= 2 * h:
        return 0, 0, 0
    a = min(k - 1, (e - 1) // h - 1)
    b = min(k - 1, (e - 1) // (h + 1))
    c = max(min(k - 1, e - h * (p + 1)) + p
            for p in range(1, k) if (h + 1) * p + h <= e)
    if k >= e and h >= 2:
        assert max(a, b, (c + 1) // 2) == e // 2 - h + 1
    return a, b, c


def records(e, h):
    # Restricted-growth words. Revealed first occurrences fix the naming.
    def visit(count, recent, record):
        if len(record) == e:
            yield record, recent
            return
        for x in range(len(count) + 1):
            c = list(count)
            if x == len(c):
                c.append(0)
            c[x] += 1
            yield from visit(c, (x,) + tuple(y for y in recent if y != x),
                             record + (x if c[x] <= h else -1,))
    yield from visit([], (), ())


def ranks_possible(cases):
    """For each a, minimize b over every permutation, via subset DP."""
    n = len(next(iter(cases)))
    lo = [min(p.index(x) for p in cases) for x in range(n)]
    hi = [max(p.index(x) for p in cases) for x in range(n)]
    best = []
    for a in range(n):
        dp = {0: 0}
        for j in range(n):
            nxt = {}
            for mask, b in dp.items():
                for x in range(n):
                    if mask >> x & 1 or j - lo[x] > a:
                        continue
                    t = mask | (1 << x)
                    nxt[t] = min(nxt.get(t, n), max(b, hi[x] - j))
            dp = nxt
        best.append(dp.get((1 << n) - 1, n))
    return best


def bounds(z, h):
    """Return 0-based best/worst possible ranks in linear time, given dense labels."""
    d = 1 + max(z)
    counts = [0] * d
    last = [-1] * d
    eligible = 0
    forced = [-1] * d
    only = -1
    final_blank = -1
    for t, x in enumerate(z):
        if x < 0:
            assert eligible
            final_blank = t
            if eligible == 1:
                forced[only] = t
        else:
            counts[x] += 1
            last[x] = t
            if counts[x] == h:
                eligible += 1
                only = x
    # before[t] counts saturated names whose final revelation is strictly before t.
    # after[t] counts distinct names whose final revelation is strictly after t.
    before = [0] * len(z)
    after = [0] * len(z)
    blanks = [0] * len(z)
    next_blank = [len(z)] * len(z)
    named = missing = 0
    nxt = len(z)
    for t in range(len(z) - 1, -1, -1):
        x = z[t]
        after[t], blanks[t], next_blank[t] = named, missing, nxt
        if x < 0:
            nxt = t
            missing += 1
        elif last[x] == t:
            named += 1
            eligible -= int(counts[x] == h)
        before[t] = eligible
    lo, hi = [], []
    for x, v in enumerate(last):
        if counts[x] == h and v < final_blank:
            lo.append(after[final_blank])
        elif blanks[v]:
            # A later revealed name can absorb every remaining blank iff it
            # is already eligible at the first of those blanks.
            lo.append(after[v] + int(before[next_blank[v]] == before[v]))
        else:
            lo.append(after[v])
        t = max(v, forced[x])
        hi.append(after[t] + min(blanks[t], before[t] - int(t > v)))
    return lo, hi


def match(lo, hi, a, b):
    """Earliest deadline among available names. None signals infeasibility."""
    from heapq import heappush, heappop
    jobs = sorted((v - b, u + a, x) for x, (u, v) in enumerate(zip(lo, hi)))
    q, order = [], []
    pos = 0
    for j in range(len(jobs)):
        while pos < len(jobs) and jobs[pos][0] <= j:
            heappush(q, jobs[pos][1:])
            pos += 1
        if not q or q[0][0] < j:
            return None
        order.append(heappop(q)[1])
    return order


def lift():
    # Independently simulate every size 1..4. Each queue has its most recent
    # member first. Every request temporarily moves its name to the front.
    # After each batch, re-sort only its surviving names by the chosen summary.
    count = 0
    for e in range(1, 7):
        for first in (False, True):
            a, b = (max(0, e - 2), (e - 1) // 2) if first else (e - 1, e - 1)
            start = (((), (), (), ()), (), (), 0)
            todo = [start]
            seen = {start}
            while todo:
                queues, order, names, j = todo.pop()
                for x in range(4):
                    count += 1
                    actual = (x,) + tuple(y for y in order if y != x)
                    new = names if x in names else names + (x,)
                    resolution = new[::-1] if first else sorted(new, reverse=True)
                    nxt = []
                    prev = set()
                    for k, queue in enumerate(queues, 1):
                        q = ((x,) + tuple(y for y in queue if y != x))[:k]
                        if j + 1 == e:
                            q = tuple(y for y in resolution if y in q) + tuple(y for y in q if y not in new)
                        here = set(q)
                        assert prev <= here
                        assert set(actual[:max(1, k-a)]) <= here <= set(actual[:k+min(k-1,b)])
                        nxt.append(q)
                        prev = here
                    state = (tuple(nxt), actual, new if j + 1 < e else (), (j+1) % e)
                    if state not in seen:
                        seen.add(state)
                        todo.append(state)
    print(count, "joint transitions over four names with sizes 1..4, E=1..6")


def crossings():
    count = 0
    for d in range(1, 9):
        for p in permutations(range(d)):
            count += 1
            plus = max(j - x for j, x in enumerate(p))
            minus = max(x - j for j, x in enumerate(p))
            assert plus == max(sum(y > x for y in p[:j]) for j, x in enumerate(p))
            assert minus == max(sum(y < x for y in p[j+1:]) for j, x in enumerate(p))
    print(count, "relative permutations checked for directional rank displacement")


def compare(e, h):
    groups = defaultdict(set)
    for z, perm in records(e, h):
        groups[z].add(perm)
    observed = [[0] * k for k in range(e + 1)]
    for z, cases in groups.items():
        lo, hi = bounds(z, h)
        d = len(lo)
        assert lo == [min(p.index(x) for p in cases) for x in range(d)]
        assert hi == [max(p.index(x) for p in cases) for x in range(d)]
        if len(cases) == 1:
            continue
        row = ranks_possible(cases)
        for a, b in enumerate(row):
            if b < d:
                schedule = match(lo, hi, a, b)
                assert sorted(schedule) == list(range(d))
                for i, x in enumerate(schedule):
                    assert hi[x] - b <= i <= lo[x] + a
            if b:
                assert match(lo, hi, a, b - 1) is None
        for k in range(d, e + 1):
            for a, b in enumerate(row + [row[-1]] * (k - d)):
                observed[k][a] = max(observed[k][a], k if b == d else b)
    for k in range(1, e + 1):
        a0, b0, c = frontier(k, e, h)
        for a in range(k):
            b = k if a < a0 else min(k, max(b0, c - a))
            assert observed[k][a] == b, (k, e, h, a, observed[k], (a0, b0, c))
    return len(groups)


if __name__ == "__main__":
    crossings()
    lift()
    tests = sum(compare(e, h) for e in range(1, 11) for h in range(1, 6))
    print(tests, "capped-hit records checked through E=10 and h=5")
