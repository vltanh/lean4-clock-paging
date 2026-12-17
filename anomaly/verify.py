"""Reproduce the pagewise separation, crossing example and numerical examples.
All lists are in victim-hand order. No project simulator is imported.
"""
from collections import Counter
from functools import lru_cache


class Ring:
    def __init__(self, size, b, cap):
        self.size, self.b, self.cap = size, b, cap
        self.queue = []
        self.credit = {}
        self.miss = Counter()

    def access(self, x):
        if x in self.credit:
            self.credit[x] = min(self.cap, self.credit[x] + 1)
            return
        if len(self.queue) == self.size:
            while self.credit[self.queue[0]]:
                p = self.queue.pop(0)
                self.credit[p] -= 1
                self.queue.append(p)
            del self.credit[self.queue.pop(0)]
        self.queue.append(x)
        self.credit[x] = self.b
        self.miss[x] += 1


def witness(m, M, b, cap, periods):
    # x=0 and z=M. R has M-1 other names.
    assert 2 <= m < M and (b < cap or m >= 3) and 0 <= b <= cap and cap > 0
    small, large = Ring(m, b, cap), Ring(M, b, cap)
    R = tuple(x for y in range(1, M) for x in (0,) * cap + (y,))
    warm = (M,) + R
    block = R * cap + (0,) * cap + (M,) + R
    for t in range(periods + 1):
        for x in block if t else warm:
            small.access(x)
            large.access(x)
        assert large.queue == list(range(M))
        assert small.miss[0] == 1 and large.miss[0] == 1 + t
        assert sum(small.miss.values()) == M + 1 + t * (1 + (cap + 1) * (M - 1))
        assert sum(large.miss.values()) == (t + 1) * (M + 1)
        assert all(large.credit[y] == 0 for y in range(1, M-1))
        assert large.credit[M-1] == b
        assert large.credit[0] == cap - b


def offline(word, m):
    @lru_cache(None)
    def dp(t, resident):
        if t == len(word):
            return 0
        x = word[t]
        if x in resident:
            return dp(t+1, resident)
        if len(resident) < m:
            return 1 + dp(t+1, resident | {x})
        return 1 + min(dp(t+1, resident - {y} | {x}) for y in resident)
    return dp(0, frozenset())


def examples():
    for n in range(1, 10):
        w = [0, 1] + n * [1, 2, 0, 2, 2, 1, 0, 1]
        ring = Ring(2, 0, 1)
        for x in w:
            ring.access(x)
        assert offline(w, 2) == 2 + 2*n
        assert sum(ring.miss.values()) == 2 + 6*n
    for cap in (4, 5):
        c = Ring(cap, 0, 0)
        for x in [1, 2, 3, 4, 5, 0, 1, 2, 3, 5, 0, 4, 1, 3, 5]:
            c.access(x)
        assert sum(c.miss.values()) == (15 if cap == 4 else 11)
        old = c.queue[:]
        steps = []
        for t, x in enumerate(list(range(6))*2):
            if x not in c.credit:
                steps.append(t)
            c.access(x)
        assert old == c.queue
        assert steps == ([0, 2, 4, 7, 9, 11] if cap == 4 else list(range(12)))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    examples()
    cases = 0
    for M in range(3, 26):
        for m in range(2, M):
            for cap in range(1, 7):
                for b in range(cap + 1):
                    if m == 2 and b == cap:
                        continue
                    witness(m, M, b, cap, 4)
                    cases += 1
    print(cases, "capacity and counter combinations passed with four periods each")
    print("FIFO example and two-frame offline comparison passed")
