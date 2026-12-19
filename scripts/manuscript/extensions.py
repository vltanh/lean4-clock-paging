"""Independent checks for the extensions. No external packages or traces."""
from itertools import permutations, combinations, product
from collections import deque
from prices import canon, step


class Ring:
    def __init__(self, size, b, cap):
        self.q = deque()
        self.size, self.b, self.cap = size, b, cap
        self.misses = self.ticks = 0

    def touch(self, name):
        for i, (key, c) in enumerate(self.q):
            if key == name:
                self.q[i] = key, min(self.cap, c+1)
                return
        self.misses += 1
        if len(self.q) == self.size:
            while True:
                self.ticks += 1
                key, c = self.q.popleft()
                if not c:
                    break
                self.q.append((key, c-1))
        self.q.append((name, self.b))

    def order(self):
        return [key for key, c in self.q]


def reverse(m, d, b, cap, rounds=4):
    """Build from empty and check exact costs. Return prefix and round words."""
    assert 3 <= m and 2 <= d <= m and 0 <= b <= cap and cap > 0
    M = m+d-1
    s, l = Ring(m,b,cap), Ring(M,b,cap)
    word = []

    def request(key):
        for _ in range(cap+1):
            s.touch(key)
            l.touch(key)
            word.append(key)

    def full():
        for key in s.order():
            request(key)

    for x in range(M):
        request(x)
    spare = 0

    def rotate_left(t):
        nonlocal spare
        for _ in range(t % (m+1)):
            full()
            y = s.q[0][0]
            request(spare)
            spare = y

    # Adjacent interchanges, keeping the spare at position zero.
    for t in range(m-1,0,-1):
        for u in range(t):
            rotate_left(u)
            full()
            x, y, z = s.order()[:3]
            request(spare)
            request(y)
            request(x)
            spare = z
            rotate_left(-3-u)
            assert spare == 0
    full()
    chunks = [word]
    for _ in range(rounds):
        p = l.order()[:d-1]
        f = l.order()[d-1:]
        assert s.order() == f[::-1]
        assert all(c == cap for _, c in s.q)
        assert all(c == cap for _, c in list(l.q)[d-1:])
        outside, = set(range(M+1))-set(l.order())
        word = []
        s.misses = l.misses = s.ticks = l.ticks = 0
        for key in p[::-1]+[outside]+p+f[:m-d]:
            request(key)
        assert len(word) == (cap+1)*M
        assert (s.misses,l.misses,s.ticks,l.ticks) == (d,m,cap*m+d,cap*M+m)
        chunks.append(word)
    return chunks


def scans(n, m):
    # The large ring misses throughout. Check every recurrent small order.
    M, d = n-1, n-m
    K = M//d
    assert K >= 2
    done = set()
    optimal = 0
    for start in permutations(range(n), m):
        if start in done:
            continue
        q, path, hits = start, {}, []
        # Shift all names by -1 at each step to keep the next request zero.
        while q not in done and q not in path:
            path[q] = len(path)
            hits.append(int(0 not in q))
            q = q[1:]+(0,) if hits[-1] else q
            q = tuple((v-1)%n for v in q)
        done.update(path)
        if q not in path:
            continue
        period = hits[path[q]:]
        assert len(period) <= K*sum(period)
        if len(period) == K*sum(period):
            optimal += 1
            h = period*(1+3*n*K//len(period))
            assert h[:n*K] == h[n*K:2*n*K]
            p = [i for i in range(2*n*K) if h[i]]
            assert len(p)==2*n and len(set(j%n for j in p[:n]))==n
            assert all(p[i+d]-p[i] < n for i in range(n))
            if M == K*d:
                assert all(j-i==K for i,j in zip(p,p[1:]))
    assert optimal
    return len(done)


def budget(m, M):
    """Exhaust all quotiented prefixes with fewer than m+2d small misses."""
    d = M-m+1
    limit = m+2*d
    root = ((), (), 0)
    value = {root: (0,0)}
    q = deque([root])
    best = [0]*limit
    while q:
        node = q.popleft()
        s,l,j = node
        big, gains = value[node]
        assert gains <= m-1
        best[j] = max(best[j], big)
        choices = set(x for x,_ in s+l)
        choices.add((0,len(choices)))
        for x in choices:
            a,sm = step(s,x,m,0,1)
            if j+sm >= limit:
                continue
            b,lg = step(l,x,M,0,1)
            dest = (*canon(a,b), j+sm)
            before = value.get(dest, (-1,-1))
            v = (max(big+lg,before[0]), max(gains+lg*(1-sm),before[1]))
            if v != before:
                value[dest] = v
                q.append(dest)
    for j in range(limit):
        predicted = (j if j<=M else j+min(m-1,d-1) if j==M+1 else
                     j+m-1-int(d==2 and m>=3))
        assert best[j] == predicted
    return len(value)


def partitions():
    # Binary old/new partitions on six keys, including empty shards.
    count = 0
    keys = range(6)
    for old_size in range(1,6):
        old = [int(i>=old_size) for i in keys]
        for new in product(range(2), repeat=6):
            if len(set(new))<2:
                continue
            for sizes in [(1,2),(2,2),(2,3)]:
                h = [sum(min(sizes[i],sum(old[x]==i and new[x]==j for x in keys))
                         for i in (0,1)) for j in (0,1)]
                for j in (0,1):
                    feasible = [p for n in range(7) for p in combinations(keys,n)
                                if all(new[x]==j for x in p) and
                                all(sum(old[x]==i for x in p)<=sizes[i] for i in (0,1))]
                    assert max(map(len,feasible))==h[j]
                    if h[j]>=3:
                        scan = next(p for p in feasible if len(p)==3)
                        a = [Ring(k,0,1) for k in sizes]
                        z = Ring(2,0,1)
                        for x in scan*5:
                            a[old[x]].touch(x)
                            z.touch(x)
                        assert sum(c.misses for c in a)==3 and z.misses>=7
                    count += 1
    return count


def overflow(k):
    # All possible larger victims and surviving small sets, up to relabeling.
    D = tuple(range(2*k))
    x = D[0]
    suffix = (x,) + tuple(range(2*k,3*k-1))
    for Y in combinations(D[1:], k):
        def rank(word, y):
            return 1+len(set(word[len(word)-word[::-1].index(y):]))
        assert rank(D,x) == 2*k
        for y in Y:
            perm = (y,)+tuple(z for z in Y if z!=y)
            assert rank(D+perm+suffix,y) == 2*k
            assert len(D+perm+(x,)) == 3*k+1


if __name__ == "__main__":
    count = 0
    for m in range(3,11):
        for d in range(2,m+1):
            for cap in (1,2,3,5):
                for b in range(cap+1):
                    reverse(m,d,b,cap)
                    count += 1
    print("Reversed orders from empty",count,"parameter tuples, four rounds each")
    print("FIFO scan orders",sum(scans(n,m) for n in range(5,10)
                                for m in range(2,n-1) if (n-1)//(n-m)>=2))
    print("Initial budget states",sum(budget(m,M) for m in range(2,5)
                                       for M in range(m+1,8)))
    print("Partition tests",partitions())
    for k in range(2,9):
        overflow(k)
    print("Overflow rank checks passed")
