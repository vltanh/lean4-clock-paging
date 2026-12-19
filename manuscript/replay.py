"""Independent FIFO-queue simulation of the paper's clear-insertion CLOCK."""
import json
from collections import deque
from fractions import Fraction
from pathlib import Path


class Queue:
    def __init__(self, size):
        self.size = size
        self.q = deque()
        self.marked = set()

    def read(self, word):
        faults = 0
        for x in word:
            if x in self.q:
                self.marked.add(x)
                continue
            faults += 1
            if len(self.q) == self.size:
                while self.q[0] in self.marked:
                    self.marked.remove(self.q[0])
                    self.q.rotate(-1)
                self.q.popleft()
            self.q.append(x)
        return faults

    def bits(self):
        return tuple(int(x in self.marked) for x in self.q)


def signature(s, l):
    assert len(s.q) == s.size and len(l.q) == l.size
    positions = dict(zip(s.q, range(1, s.size+1)))
    return tuple(positions.get(x,0) for x in l.q), s.bits(), l.bits()


def verify(m, names, ratio, prefix, block, verbose=True):
    assert set(prefix+block) == set(range(names))
    s, l = Queue(m), Queue(m+1)
    first = s.read(prefix), l.read(prefix)
    before = signature(s,l)
    costs = s.read(block), l.read(block)
    assert signature(s,l) == before, (m,names)
    assert Fraction(costs[1],costs[0]) == Fraction(ratio)
    if m == 9 and names == 12:
        assert (first,costs) == ((160,53),(16,124))
        assert len(prefix) + 1178*len(block) == 173416
        total = tuple(a+1178*b for a,b in zip(first,costs))
        assert total == (19008,146125)
        assert Fraction(*total[::-1]) > Fraction(123,16)
    if m == 9 and names == 11:
        assert costs == (16,123)
    if verbose:
        print(f"m={m:2}  N={names:2}  prefix {first}  block {costs}  ratio {ratio}")
    return first, costs


def finite_word(m, names, ratio, prefix, block, copies):
    """Apply the boundary permutation, including to names outside both rings."""
    assert copies >= 0
    s, l = Queue(m), Queue(m+1)
    def names_in_order():
        order = list(dict.fromkeys([*s.q,*l.q,*range(names)]))
        assert len(order) == names
        return order
    s.read(prefix)
    l.read(prefix)
    old = names_in_order()
    s.read(block)
    l.read(block)
    perm = dict(zip(old,names_in_order()))
    word = list(prefix)
    for _ in range(copies):
        word.extend(block)
        block = [perm[x] for x in block]
    return word


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run Python with assertions enabled.")
    rows = json.loads(Path(__file__).with_name("witnesses.json").read_text())
    for row in rows:
        first, costs = verify(**row)
        repeats = 1178 if row['m']==9 and row['names']==12 else 3
        word = finite_word(**row,copies=repeats)
        for j in range(2):
            assert Queue(row["m"]+j).read(word) == first[j]+repeats*costs[j]
    cache = Queue(2)
    assert cache.read([0,1]) == 2
    for _ in range(2):
        assert cache.read([1,2,0,2,2,1,0,1]) == 6
        assert list(cache.q) == [0,1] and not cache.marked
    print("Boundary permutations, finite counts and the offline comparison passed.")
