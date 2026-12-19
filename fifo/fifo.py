"""Sharp FIFO miss ratio, cold-start witness generator, and replay. No packages."""
import argparse
from collections import deque
from math import gcd


def bound(m, M):
    if not 1 <= m < M:
        raise ValueError("require 1 <= m < M")
    return M // (M - m + 1)


def marks(m, M):
    """The n miss instants in a period of length n*k, numbered from zero."""
    k = bound(m, M)
    n = M + 1
    h = n // gcd(n, k)
    return [i * k + i // h for i in range(n)]


def warmup(m, M):
    """Yield a prefix ending with large queue (1,...,M) and the planned small queue."""
    target = [p % (M + 1) for p in marks(m, M)[1:]]
    circle = deque(range(1, M + 1))
    yield from circle
    rank = {x: j for j, x in enumerate(target)}
    # The last m elements are the small queue. An ordinary rotation
    # requests the first spare page, moving it to the tail on a small miss.
    for v in range(M + 1):
        victim = (v + 1) % (M + 1)
        if v < 2:
            before = victim
        else:
            # Insert before the next already placed nonzero page.
            before = min(range(1, v), key=lambda x: (rank[x] - rank[v]) % M)
        while circle[0] != before:
            yield circle[0]
            circle.rotate(-1)
        yield v
        circle.append(v)
        while circle[0] != victim:
            yield circle[0]
            circle.rotate(-1)
        circle.popleft()
    while circle[0] != target[0]:
        yield circle[0]
        circle.rotate(-1)
    assert list(circle) == target


def period(m, M):
    """One steady-state period. The generator keeps constant working space."""
    for _ in range(bound(m, M)):
        yield from range(M + 1)


def trace(m, M, repeats):
    yield from warmup(m, M)
    for _ in range(repeats):
        yield from period(m, M)


class Cache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.q = deque()
        self.resident = set()
        self.misses = 0

    def access(self, x):
        if x in self.resident:
            return False
        if len(self.q) == self.capacity:
            self.resident.remove(self.q.popleft())
        self.resident.add(x)
        self.q.append(x)
        self.misses += 1
        return True


def check(m, M):
    """Simulate both caches independently and check the whole orbit."""
    a, b = Cache(m), Cache(M)
    n = M + 1
    k = bound(m, M)
    times = marks(m, M)
    for x in warmup(m, M):
        assert a.access(x)
        b.access(x)
    assert b.misses == 2 * M + 1
    state = (tuple(a.q), tuple(b.q))
    assert state == (tuple(p % n for p in times[-m:]), tuple(range(1, n)))
    prefix = a.misses, b.misses
    assert prefix[0] <= 2*M*M + 3*M - 2
    seen = []
    for i, x in enumerate(period(m, M)):
        if a.access(x):
            seen.append(i)
        assert b.access(x)
    assert seen == times
    assert (tuple(a.q), tuple(b.q)) == state
    assert (a.misses-prefix[0], b.misses-prefix[1]) == (n, k*n)
    return prefix


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Please run without -O to enable assertions.")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("m", type=int)
    p.add_argument("M", type=int)
    p.add_argument("--repeats", type=int, default=1)
    p.add_argument("--emit", action="store_true", help="print one page number per line")
    args = p.parse_args()
    m, M, r = args.m, args.M, args.repeats
    if r < 1:
        p.error("repeats must be positive")
    k = bound(m, M)
    if args.emit:
        for page in trace(m, M, r):
            print(page)
    else:
        a, b = check(m, M)
        n = M+1
        print(f"capacities {m}, {M} | sharp multiplier {k}")
        print(f"warmup misses {a}, {b} | per period {n}, {n*k}")
        print(f"cold-start misses {a+r*n}, {b+r*k*n} | ratio {(b+r*k*n)/(a+r*n):.9f}")
