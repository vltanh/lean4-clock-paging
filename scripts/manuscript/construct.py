"""Produce explicit request words for both infinite families in the article."""
import argparse
import json
from fractions import Fraction
from replay import verify


def lower(m):
    if m%2 == 0 and m >= 6:
        return Fraction(m-1)
    if m < 13:
        raise ValueError("Choose even m >= 6 or odd m >= 13.")
    k = m // 4
    if m%4 == 1:
        return m - 1 - Fraction(3,2*k)
    return m - 1 - Fraction(1,2*k+2) - Fraction(1,2*k+1)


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
    # With all bits clear, overwrite a chosen physical frame using
    # one loss. Chase permutation cycles with a single spare.
    slot = {key:i for i,key in enumerate(want)}
    def write(key, i):
        old = small.pages[i]
        replace(key, (i-small.hand) % m)
        assert small.pages[i] == key
        return old
    for i, key in enumerate(want):
        if small.pages[i] == key:
            continue
        v = write(spare, i)
        while v != spare:
            v = write(v, slot[v])
    if small.hand != 0:
        v = write(spare, m-1)
        recovered = write(v, m-1)
        assert recovered == spare
    assert small.misses <= 2*M + 1 + m + m + m//2 + 2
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


def stationary(m):
    """Large hand order of small positions. Zero denotes the private page."""
    assert m>=6 and m%2==0
    f=[None]*(m+2)
    f[2]=0
    for p,x in [(4,m-1),(6,m)]:
        while x>0:
            assert f[p] is None
            f[p]=x
            if x>2:
                p={m-2:1,m:3}.get(p,p+4)
            x-=2
    assert f[m-1]==1 and f[m+1]==2
    assert sorted(f[1:])==list(range(m+1))
    return f[1:]


def predecessor(out,marks):
    """Undo one ordinary transition from private position 1, with no trailing slots."""
    m=len(out)-1
    s=out.index(0)+1
    assert s in (1,2)
    v=m+1-s
    H=set(marks)
    assert H<=set(range(2,v))
    clear=[i for i in range(2,v) if i not in H]
    assert clear and out[s+clear[0]]==m
    t=m+1-out[s+1]
    assert 2<=t<=m
    dest={i:s+1+j for i,j in zip(clear,clear[1:])}
    dest[clear[-1]]=3-s
    for i in H:dest[i]=s+1+i
    if s==2:dest[m]=3
    f=[0]+[(out[dest[i]-1]+t-1)%m+1 for i in range(2,v)]
    f+=[1]+[(out[dest[i]-1]+t-1)%m+1 for i in range(v+1,m+1)]+[t]
    assert sorted(f)==list(range(m+1))
    assert set(range(2,t))<={f[i-1] for i in H}
    return f,t


def even_plan(m):
    """Return initial warm target and forward rounds, including the stationary order."""
    f=stationary(m)
    if m==6:back=[[2,4],[2,3,5]]
    elif m==8:back=[[2,4,6],[2,4,5],[2,3,4,6]]
    elif m==10:back=[[2,4,5,6,7,8],[2,3,4,6,8,9]]
    else:back=[[2,4,6,7,8,9,10],[2,3,4,6]]
    rounds=[]
    for H in back:
        old,t=predecessor(f,H)
        rounds.append((t,H,f))
        f=old
    j=f.index(m)+1
    assert j in (2,3) and set(range(2,j+1))<=set(rounds[-1][1])
    return f,rounds[::-1]


def period(m):
    """Length in rounds of two small admissions."""
    if m < 13 or m % 2 == 0:
        raise ValueError("require odd m >= 13")
    k = m//4
    return 2*k if m % 4 == 1 else (k+1)*(2*k+1)


def order(m, j, core):
    """Predicted large order in current small coordinates before round j."""
    k = m//4
    d = (m-1)//2
    # The distinguished small position runs through 2,m-1,m-3,...,4.
    f = 2 + 2*((-j) % d)
    q = [x+(x >= f) for x in core]
    if m % 4 == 1:
        r = j % k
        if r == 0:
            q.append(q[0])
            q[0] = f
        elif r == 1:
            q[3], q[4] = q[4], q[3]
            q.insert(5, f)
        else:
            q.insert(4*r+2, f)
    else:
        r = j % (k+1)
        q.insert(4*r-1 if r else m+1, f)
        if j % period(m) == 1:
            q[2], q[3] = q[3], q[2]
    return q


def start(m):
    """Return the first preparation target and the list of forward rounds."""
    if m%2 == 0:
        return stationary(m), *even_plan(m)
    core = stationary(m-1)
    F = order(m,0,core)
    assert [F[i-1] for i in (4,6,8,10,14)] == [m-1,m,m-3,m-2,m-4]
    H, h = [2,4,6,7,8,9,10], [2,3,4,6]
    G,t = predecessor(F,H)
    K,u = predecessor(G,h)
    assert t == u == 2 and K[2] == m
    return core,K,[(2,h,G),(2,H,F)]


def build(m):
    ratio = lower(m)
    k, M = m//4, m+1
    core,K,warm = start(m)
    j = K.index(m)+1
    assert j in (2,3)
    v = m+2-j
    t = m+1-K[j]
    src = [0]
    for i in range(2,M+1):
        if i in (v,v+1):
            src.append(1 if i == v else t)
        else:
            dest = j+i if i < v else i-v
            src.append((K[dest-1]+t-1) % m+1)
    assert sorted(src) == list(range(M))
    a,b = Clock(m), Clock(M)
    word = []
    alphabet = set(range(M+1))

    def touch(x):
        a.access(x)
        b.access(x)
        word.append(x)

    for x in prepare(list(range(1,m+1)), src):
        touch(x)

    def missing():
        x, = alphabet - b.loc.keys()
        touch(x)

    def check(target, full=True):
        small = {x:i for i,x in enumerate(a.order(),1)}
        assert [small.get(y,0) for y in b.order()] == target
        assert not any(b.credits)
        if full:
            assert all(a.credits)

    def play(t, marks, *, cold=False, steady=False, rehit=0):
        p,q,start = a.order(),b.order(),b.hand
        u,z = a.misses,b.misses
        if not cold:
            for y in [p[0],p[t-1]]+[q[i-1] for i in marks]:
                touch(y)
        assert all(a.credits)
        missing()
        if steady:
            missing()  # Gain at the clear private slot in position two.
        assert set(a.loc) <= b.loc.keys()
        if not steady or (m%4 == 3 and t == 3):
            for x in p[1:t-1]:
                touch(x)
        missing()
        if steady and m%4 == 3 and t == 3:
            touch(p[1])  # Restore the small bit after skipping this page.
        while not set(a.loc) <= b.loc.keys():
            if rehit and b.hand == (start+rehit) % M:
                # Skip the newly installed page on the second turn.
                touch(b.pages[(start+rehit-1) % M])
                rehit = 0
            assert b.misses-z < 2*M
            missing()
        assert not rehit and a.misses-u == 2
        return b.misses-z

    play(t, [], cold=True)
    check(K,full=False)
    for advance,marks,target in warm:
        play(advance,marks)
        check(target)
    split = len(word)
    if m%2 == 0:
        assert play(2,[],steady=True) == 2*m-2
        check(core)
    else:
        R = period(m)
        moving = a.order()[1]
        u,z = a.misses,b.misses
        for j in range(R):
            skip = j % ((m-1)//2) == 0
            assert (a.order()[1] == moving) == skip
            if m%4 == 1:
                r = j % k
                marks = [5,7] if r == 1 else []
                rehit = 0
            else:
                r = j % (k+1)
                p = 4*r if r else M
                marks = [4] if j == 1 else [p] if skip else []
                rehit = p+1 if skip and r else 0
            large = play(2+skip, marks, steady=True, rehit=rehit)
            assert large == 2*m-2-(r == 0)-len(marks)-bool(rehit)
            assert moving in a.loc
            check(order(m,j+1,core))
        assert a.misses-u == 2*R and Fraction(b.misses-z,2*R) == lower(m)
    return dict(m=m,names=m+2,ratio=str(ratio),prefix=word[:split],block=word[split:])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("m",type=int,help="even m >= 6 or odd m >= 13")
    cli.add_argument("--emit",action="store_true",help="print a JSON witness")
    opts = cli.parse_args()
    if not __debug__:
        cli.error("Run Python with assertions enabled.")
    row = build(opts.m)
    verify(**row,verbose=not opts.emit)
    if opts.emit:
        print(json.dumps(row))
