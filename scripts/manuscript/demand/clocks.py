"""Counter CLOCK, finite worst cases, and two-capacity CLOCK traces. Standard library."""
from collections import deque
from heapq import heappop, heappush


class Clock:
    """Circular array. Hand points to the next candidate, all slots eligible."""
    def __init__(self, capacity, admission=0, cap=1):
        if not (capacity >= 1 and 0 <= admission <= cap):
            raise ValueError("invalid CLOCK parameters")
        self.K, self.b, self.C = capacity, admission, cap
        self.pages, self.credits = [None] * capacity, [0] * capacity
        self.loc, self.hand, self.misses = {}, 0, 0

    def access(self, x):
        if x in self.loc:
            j = self.loc[x]
            self.credits[j] = min(self.C, self.credits[j]+1)
            return False
        self.misses += 1
        j = self.hand
        while self.credits[j]:
            self.credits[j] -= 1
            j = (j+1) % self.K
        old = self.pages[j]
        if old is not None:
            del self.loc[old]
        self.pages[j] = x
        self.credits[j] = self.b
        self.loc[x] = j
        self.hand = (j+1) % self.K
        return True

    def order(self):
        return self.pages[self.hand:]+self.pages[:self.hand]


def replay(word, K, b=0, C=1):
    q = Clock(K,b,C)
    for x in word:
        q.access(x)
    return q.misses


def offline(word, m):
    """Belady MIN simulator. Evict the resident used farthest in the future."""
    n = len(word)
    future = [n]*n
    index = {}
    for i in range(n-1,-1,-1):
        x = word[i]
        future[i] = index.get(x,n)
        index[x] = i
    heap, live, cost = [], {}, 0
    for i,x in enumerate(word):
        if x not in live:
            cost += 1
            if len(live)==m:
                while heap:
                    minus_next, z = heappop(heap)
                    if live.get(z)==-minus_next:
                        del live[z]
                        break
        live[x] = future[i]
        heappush(heap, (-future[i],x))
    return cost


def envelope(m,M,b,C,j):
    if not (1<=m<=M and 0<=b<=C and j>=0):
        raise ValueError("require 1 <= m <= M, 0 <= b <= C and j >= 0")
    blocks = max(0,j-m)//(M-m+1)
    return j + (m-1)*(blocks*(C+1)//(b+1))


def extremal(m,M,b,C,j):
    """Stream a word attaining the finite envelope on page names 0,...,M."""
    expected = envelope(m,M,b,C,j)
    g = Clock(M,b,C)
    active = set()
    remaining = set(range(M+1))
    paid = 0
    while g.misses < expected:
        gap = active.difference(g.loc)
        if gap:
            assert len(gap)==1
            x = next(iter(gap))
        else:
            if paid >= j:
                raise AssertionError("construction exhausted its budget")
            if len(active)==m:
                last = g.pages[(g.hand-1)%M]
                assert last in active and g.credits[g.loc[last]]==b
                for _ in range(C-b):
                    g.access(last)
                    yield last
                active.remove(last)
            x = min(remaining)
            active.add(x)
            paid += 1
        remaining.remove(x)
        g.access(x)
        if len(g.loc)==M:
            # Exactly one name from the universe is absent after filling.
            remaining = set(range(M+1)).difference(g.loc)
        yield x
    assert paid==j and not active.difference(g.loc)


def prepare(target, big):
    """Reach target small order, with 'big' in the large cache and only target hot."""
    m,M = len(target),len(big)
    assert m>=2 and m<M and set(target)<=set(big) and len(set(big))==M
    y = big[-1]
    assert y in target
    a = M # external page (big contains 0,...,M-1)
    initial = [a]+big[:-1]
    i = target.index(y)
    head,tail = target[:i],target[i+1:]
    if tail:
        z = next(x for x in big if x not in target)
        want = [a]+tail[1:]+[z]+head
    else:
        want = [a]+head
    small,large = Clock(m), Clock(M)
    prefix = []
    def request(x):
        small.access(x)
        large.access(x)
        prefix.append(x)
    def replace(x, skip=0):
        assert x not in small.loc and not any(small.credits)
        for page in small.order()[:skip]:
            request(page)
        request(x)
        assert not any(small.credits)
    for x in initial*2:
        request(x)
    for x in small.order():
        request(x)
    request(next(x for x in initial if x not in small.loc))
    # Set the membership, leaving the small bits clear.
    for x in want:
        if x not in small.loc:
            skip=next(k for k,p in enumerate(small.order()) if p not in want)
            replace(x,skip)
    spare = next(x for x in initial if x not in small.loc)
    # Swap adjacent elements in the circular list [spare, *queue].
    circle=deque([spare]+small.order())
    def rotate():
        replace(circle[0])
        circle.rotate(-1)
    for x,y_next in zip([spare]+want,want):
        while circle[0]!=x:
            rotate()
        while circle[1]!=y_next:
            # Move y_next one step to the left.
            while circle[1]!=y_next:
                rotate()
            replace(circle[0],1)
            circle[0],circle[1]=circle[1],circle[0]
            circle.rotate(-2)
            while circle[0]!=x:
                rotate()
    while circle[0]!=spare:
        rotate()
    assert small.order()==want and large.order()==initial
    for x in want:
        request(x)
    assert all(large.credits) and all(small.credits)
    request(y)
    for x in tail:
        request(x)
    for x in target:
        request(x)
    assert small.order()==target and large.order()==big
    assert all(small.credits)
    assert all(large.credits[large.loc[x]]==(x in target) for x in big)
    return prefix


def construction(m,M,rounds=1):
    """Return (prefix, suffix) for CLOCK with b=0,C=1 at two capacities."""
    if not (2<=m<M and rounds>=1):
        raise ValueError("require 2 <= m < M and rounds positive")
    d=M-m+1
    r=m if m<=d else m-m%d
    hot=list(range(r,m))
    s=list(range(r))
    # The hot pages sit in a gap inside a group of d positions.
    target=s[:1]+hot+s[1:]
    if m>d:
        order=[]
        for start in range(r-d,-1,-d):
            order.extend([start+d-1]+list(range(start,start+d-1)))
    else:
        order=s[:]
    big=list(range(m,M))+hot+order
    prefix=prepare(target,big)
    large,small=Clock(M),Clock(m)
    for x in prefix:
        small.access(x)
        large.access(x)
    suffix=[]
    universe=set(range(M+1))
    def ask(x):
        small.access(x)
        large.access(x)
        suffix.append(x)
    def keep():
        for x in hot:
            ask(x)
    for _ in range(rounds):
        before=small.misses,large.misses
        for i in range(d):
            if i<=d-r:
                for x in small.order():
                    ask(x)
            keep()
            ask(next(iter(universe.difference(large.loc))))
        for _ in range(r-1):
            keep()
            x=next(iter(universe.difference(large.loc)))
            assert x in small.loc
            ask(x)
        assert (small.misses-before[0],large.misses-before[1])==(d,d+r-1)
        # Restore the reference bits of all common pages.
        assert set(small.loc)<=set(large.loc)
        for x in small.order():
            ask(x)
    return prefix,suffix


def first_anomaly(m,M,b=0,C=1):
    """Cold witness attaining the minimum number of small misses, C >= 1."""
    if not (1 <= m < M and 0 <= b <= C and C >= 1):
        raise ValueError("require 1 <= m < M, 0 <= b <= C, C >= 1")
    if m==1 or (m==2 and b==C):
        raise ValueError("anomaly impossible for these parameters")
    d=M-m+1
    out=list(range(m))
    if b==C:
        # Keep 1 through all small evictions, reload 0 just before M.
        for x in list(range(m,M))+[0,M]:
            out.extend([1]*C)
            out.append(x)
        out.extend([0,1])
    else:
        for i in range(d):
            if i<=max(0,d-m):
                out.extend(list(range(i,i+m))*C)
            out.append(m+i)
        out.append(max(m,d))
    return out
