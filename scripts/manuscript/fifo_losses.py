"""Direct FIFO simulation of maximum-loss schedules, including the initial cut."""
from math import gcd
from collections import deque


def run(n, d):
    m, M = n-d, n-1
    K, r = divmod(M,d)
    assert K >= 2 and d >= 2
    g = gcd(n,K)
    if r == 1 and K%2 == 0 and d%2 == 0:
        p = [i*K - (i%2) for i in range(n)]
    elif r == 1 and K%2 == 0:
        marked = {i*d%n for i in range(n//2)}
        p = [i*K + int(i in marked) for i in range(n)]
    else:
        p = [i*K + i//(n//g) for i in range(n)]
    T = n*K
    def at(i):
        return p[i%n] + (i//n)*T
    assert len({v%n for v in p}) == n
    tight = set()
    for i, v in enumerate(p):
        assert v < at(i+1) and at(i+d)-v <= n-1
        if at(i+d)-v == n-1:
            tight.add(v)
    expected = 0 if r==0 else n-1 if r==1 and d%2==1 and K%2==0 else n
    assert n-len(tight)==expected
    start = next(i for i,v in enumerate(p) if at(i+1)-v>=2)
    t0 = p[start]
    a = deque(at(i)%n for i in range(start-m,start))
    b = deque(i%n for i in range(t0-M,t0))
    assert set(a)<=set(b)
    def request(page):
        bt = page not in b
        st = page not in a
        if st:
            a.popleft()
            a.append(page)
        if bt:
            b.popleft()
            b.append(page)
        return (int(st),int(bt))
    assert request(t0%n)==(1,1)
    init = list(a),list(b)
    early = set(p)-tight
    for _ in range(2):
        sm = lg = losses = 0
        for t in range(t0+1,t0+T+1):
            if (t+1)%T in early:
                assert request((t+1)%n)==(1,0)
                losses += 1
                sm += 1
            s,l = request(t%n)
            assert l == 1 and s == (t%T in tight)
            lg += l
            sm += s
        assert (sm,lg,losses)==(n,n*K,expected)
        assert init == (list(a),list(b))


if __name__ == "__main__":
    count = 0
    for n in range(5,85):
        for d in range(2,(n-1)//2+1):
            run(n,d)
            count += 1
    print("Maximum-loss FIFO schedules checked",count)
