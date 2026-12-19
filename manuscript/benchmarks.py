"""Small independent checks of the paper's comparison results. All counts are integers."""
from collections import deque
from replay import Queue


def offline(word, m):
    """Dynamic programming over all resident sets, starting with an empty one."""
    table = {frozenset(): 0}
    for x in word:
        new = {}
        for q, cost in table.items():
            if x in q:
                new[q] = min(new.get(q, cost), cost)
            else:
                for z in (q if len(q) == m else [None]):
                    p = (q - {z}) | {x}
                    new[p] = min(new.get(p, cost + 1), cost + 1)
        table = new
    return min(table.values())


def offline_word(m, big, j):
    if j <= m:
        return list(range(j))
    d = big - m + 1
    names = set(range(big+1))
    word = list(range(m))
    q = Queue(big)
    q.read(word)
    small = set(word)
    for _ in range(j-m):
        tail = q.q[-1]
        assert tail in small
        assert q.read([tail]) == 0
        word.append(tail)
        small.remove(tail)
        x = min(names.difference(q.q))
        small.add(x)
        while True:
            word.append(x)
            assert q.read([x]) == 1
            missing = small.difference(q.q)
            if not missing:
                break
            x, = missing
            assert len(word) <= (2*big+3)*j
    return word


def first(m, big):
    word = list(range(m))
    q = Queue(m)
    q.read(word)
    d = big - m + 1
    for t,x in enumerate(range(m,big+1)):
        if t <= max(0,d-m):
            hits = list(q.q)
            word.extend(hits)
            q.read(hits)
        word.append(x)
        assert q.read([x]) == 1
    word.append(max(m,d))
    return word


def fifo_scan(m, big):
    from math import gcd
    n = big + 1
    k = big // (n-m)
    h = n // gcd(n,k)
    marks = [i*k+i//h for i in range(n)]
    small = deque((t % n for t in marks[-m:]),maxlen=m)
    large = deque(range(1,n),maxlen=big)
    state = list(small), list(large)
    misses = []
    for t in range(n*k):
        x = t % n
        assert x not in large
        large.append(x)
        if x not in small:
            small.append(x)
            misses.append(t)
    assert misses == marks
    assert state == (list(small),list(large))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run Python with assertions enabled.")
    for big in range(1,45):
        for m in range(1,big+1):
            if m < big:
                fifo_scan(m,big)
                if m >= 2:
                    w = first(m,big)
                    assert Queue(m).read(w) == big+1
                    assert Queue(big).read(w) == big+2
            if big <= 8:
                d = big-m+1
                for j in range(m+3*d+1):
                    w = offline_word(m,big,j)
                    assert offline(w,m) == j
                    assert Queue(big).read(w) == j + 2*(m-1)*(max(j-m,0)//d)
    print("FIFO schedules and first anomalies through M=44, offline budgets through M=8 passed.")
