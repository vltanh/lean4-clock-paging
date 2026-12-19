"""Verify extremal clear CLOCK cycles on M+1 and M+2 page names."""
from fractions import Fraction
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bounds"))
sys.path.insert(0, str(ROOT / "adjacent"))
from clocks import Clock, prepare
from witness import build as even_build


def boundary(a, b):
    p, q = a.order(), b.order()
    return (tuple(p.index(y)+1 if y in p else 0 for y in q),
            tuple(a.credits[a.loc[y]] for y in p),
            tuple(b.credits[b.loc[y]] for y in q))


def inverse(m, marks):
    """Input labels by slot, zero for the private slot. Return destination positions."""
    M = m+1
    queue = [0]+list(range(2, M+1))
    pending = -1
    for tick in range(1, M+m):
        i = (tick-1) % M
        if tick in marks or tick in (m-1, m):
            continue
        queue[i], pending = pending, queue[i]
        if pending == 0:
            pending = -2
    assert pending == m-1
    return {old: j for j, old in enumerate(queue[m-1:]+queue[:m-1], 1)}


def odd_plan(m):
    assert m % 4 == 3 and m >= 11
    k = m//4
    F = [0]
    for i in range(k):
        F.extend([2*k+2-2*i, 2*k+1-2*i, m-1-2*i, m-2*i])
        if i: F[-2:] = F[-2:][::-1]
    F.extend([2, 1, 2*k+3])

    def undo(f, marks):
        dest = inverse(m, marks)
        assert f[dest[-1]-1] == m-1 and f[dest[-2]-1] == m
        result = [0]
        for p in range(2, m+2):
            if p in (m-1, m):
                result.append(p-m+2)
            else:
                result.append((f[dest[p]-1]+1) % m+1)
        assert sorted(result) == list(range(m+1))
        return result

    stationary = undo(F, [5])
    stationary[m-2:m] = [2,1]
    assert stationary == F, (stationary,F)
    H = [5, 7, 8]
    G = undo(F, H)
    K = undo(G, [2, m+4])
    assert K[1] == m
    return K, G, F, H


def odd_word(m, periods=3):
    if m == 7:
        K = [0, 7, 4, 3, 6, 5, 1, 2]
        G = [0, 3, 6, 5, 7, 2, 1, 4]
        F = [0, 3, 4, 6, 7, 1, 2, 5]
    else:
        K, G, F, H = odd_plan(m)

    # Start with all common marks. This first round produces K.
    t = m+1-K[2]
    src = [0]+[(K[j+1]+t-1) % m+1 for j in range(2, m)]+[1, t]
    assert len(src) == m+1 and sorted(src) == list(range(m+1))
    a, b = Clock(m), Clock(m+1)
    word = []

    def request(x):
        a.access(x)
        b.access(x)
        word.append(x)

    for x in prepare(list(range(1, m+1)), src):
        request(x)

    def missing():
        x, = set(range(m+2)) - b.loc.keys()
        request(x)

    def pair(t, marks, target, cold=False, remark=False):
        p, q = a.order(), b.order()
        if not cold:
            for x in [p[0], p[t-1]]+[q[h-1] for h in marks]:
                request(x)
        assert all(a.credits)
        small, large = a.misses, b.misses
        missing()
        for y in p[1:t-1]:
            request(y)
        missing()
        if remark:
            # The second miss passed slot 2 and installed at slot 3.
            assert b.order()[-1] == a.order()[-1]
            request(b.order()[-1])
        while not set(a.loc) <= set(b.loc):
            assert b.misses-large < 2*m+2
            missing()
        assert a.misses-small == 2
        assert boundary(a,b)[0] == tuple(target)
        assert not any(b.credits)
        return b.misses-large

    pair(t, [], K, cold=True)
    if m == 7:
        pair(2, [2], G)
        pair(4, [2, 4, 6], F)
    else:
        pair(2, [2], G, remark=True)
        pair(2, H, F)
    split = len(word)
    ref = boundary(a, b)
    assert all(a.credits)
    for _ in range(periods):
        if m == 7:
            assert pair(2, [], [0,5,3,6,7,1,2,4]) == 12
            assert pair(2, [], [0,5,2,6,7,3,1,4]) == 12
            assert pair(4, [3,6], [0,3,4,7,5,1,2,6]) == 11
            assert pair(2, [], F) == 12
        else:
            assert pair(2, [5], F) == 2*m-3
        assert boundary(a, b) == ref
    return word[:split], word[split:]


def nine(periods):
    K=[0,9,4,6,8,2,7,1,5,3]
    t=10-K[2]
    src=[0]+[(K[j+1]+t-1)%9+1 for j in range(2,9)]+[1,t]
    a,b=Clock(9),Clock(10)
    word=[]
    def request(y):
        a.access(y);b.access(y);word.append(y)
    for x in prepare(list(range(1,10)),src):request(x)
    def missing():
        x,=set(range(11))-b.loc.keys()
        request(x)
    def check(S):
        p,q=a.order(),b.order()
        zz=''.join(str(p.index(y)+1) if y in p else '0' for y in q)
        assert zz==S and not any(b.credits)
    def pair(t,H,S,cold=False):
        p,q=a.order(),b.order()
        if not cold:
            request(p[0]);request(p[t-1])
            for h in H:request(q[h-1])
        assert all(a.credits)
        missing()
        while not set(a.loc)<=set(b.loc):missing()
        for h in H:request(q[h-1])
        for y in p[1:t-1]:
            if not a.credits[a.loc[y]]:request(y)
        missing()
        while not set(a.loc)<=set(b.loc):missing()
        check(S)
    pair(t,[],'0946827153',True)
    pair(5,[2,3,6,10],'0725489163')
    pair(3,[2,3,5,6],'6037489152')
    assert all(a.credits)
    z=len(word)
    for i in range(periods):
        u,v=a.misses,b.misses
        pair(2,[],'7038491526')
        pair(2,[10],'7043859162')
        pair(2,[],'7048592163')
        pair(3,[7],'6037491528')
        pair(2,[],'7036849152')
        pair(2,[],'7038591462')
        pair(2,[],'7204859163')
        pair(3,[],'6037489152')
        assert all(a.credits)
        assert (a.misses-u,b.misses-v)==(16,123)
    return word[:z],word[z:]


def nine_unrestricted(periods):
    """With twelve names we can request a fresh page even with two private slots."""
    K = [0,9,5,6,8,3,4,7,1,2]
    t = 10-K[2]
    src = [0]+[(K[j+1]+t-1)%9+1 for j in range(2,9)]+[1,t]
    a,b = Clock(9),Clock(10)
    word = []

    def request(x):
        a.access(x)
        b.access(x)
        word.append(x)

    for x in prepare(list(range(1,10)),src):
        request(x)

    def missing():
        x, = set(range(11))-b.loc.keys()
        request(x)

    def pair(t,H,target,cold=False):
        p,q = a.order(),b.order()
        if not cold:
            for y in [p[0],p[t-1]]+[q[i-1] for i in H]:
                request(y)
        assert all(a.credits)
        missing()
        for x in p[1:t-1]:
            request(x)
        missing()
        while not set(a.loc)<=b.loc.keys():
            missing()
        assert boundary(a,b)[0] == tuple(target) and not any(b.credits)

    pair(t,[],K,cold=True)
    pair(2,[2],[0,5,8,7,9,3,4,6,1,2])
    pair(2,[4],[0,4,8,9,3,5,6,7,1,2])
    assert all(a.credits)
    ref = boundary(a,b)
    split = len(word)
    # Each group ends in a large miss. The preceding digits are common hits.
    # 1..9 = small positions. 0 = least unused page in the twelve-name set.
    codes = """
    120 0 2 6 7 1 3 4 5 8 9 2 6 7 1 3
    130 10 1 2 5 86 3 4 7 9 1 2
    120 7 4 5 0 1 2 75 8 6 3 4 9 1 2 7
    120 0 3 6 4 1 2 7 5 8 9 3 6 4 1 2
    120 0 5 3 6 7 1 4 2 8 9 5 3 6 7 1 4
    140 120 4 5 1 32 6 7 9 4 5 8 1 3
    130 10 3 4 6 1 2 5 7 8 9 3 4 6 1 2
    120 0 3 5 6 7 1 2 4 8 9 3 5 6 7 1 2
    """
    for _ in range(periods):
        u,v = a.misses,b.misses
        for group in codes.split():
            for pos,digit in enumerate(group):
                i = int(digit)
                x = a.order()[i-1] if i else min(set(range(12))-a.loc.keys()-b.loc.keys())
                assert (x not in b.loc) == (pos==len(group)-1)
                request(x)
        assert boundary(a,b) == ref
        assert (a.misses-u,b.misses-v) == (16,124)
    return word[:split],word[split:]


def longer(m, periods):
    """Two additional odd sizes. Remarks refer to original large slot numbers."""
    M = m+1
    if m == 13:
        K = [0,7,8,13,5,6,11,12,3,9,4,10,1,2]
    else:
        assert m == 17
        K = [0,10,11,9,17,8,16,7,14,5,15,6,3,12,4,13,1,2]
    j = K.index(m)+1
    v = m+2-j
    t = M-K[j]
    order = [0]
    for i in range(2,M+1):
        if i in (v,v+1):
            order.append(1 if i==v else t)
        else:
            d = j+i if i<v else i-v
            order.append((K[d-1]+t-1) % m+1)
    a,b = Clock(m),Clock(M)
    word = []

    def request(x):
        a.access(x)
        b.access(x)
        word.append(x)

    for x in prepare(list(range(1,m+1)), order):
        request(x)

    def missing():
        x, = set(range(M+1))-b.loc.keys()
        request(x)

    def pair(t, marks, remark=0, cold=False):
        p,q,hand = a.order(),b.order(),b.hand
        if not cold:
            for x in [p[0],p[t-1]]+[q[i-1] for i in marks]:
                request(x)
        assert all(a.credits)
        u,v = a.misses,b.misses
        missing()
        while not set(a.loc)<=b.loc.keys():
            missing()
        for i in marks:
            request(q[i-1])
        if remark and (b.hand-hand)%M >= remark:
            request(b.pages[(hand+remark-1)%M])
            remark = 0
        for y in p[1:t-1]:
            if not a.credits[a.loc[y]]:
                request(y)
        missing()
        for i in marks:
            y = q[i-1]
            if y in b.loc and b.credits[b.loc[y]]:
                request(y)
        while not set(a.loc)<=b.loc.keys():
            if remark and (b.hand-hand)%M >= remark:
                request(b.pages[(hand+remark-1)%M])
                remark = 0
            missing()
        assert a.misses-u == 2 and not any(b.credits)
        return b.misses-v

    pair(t,[],cold=True)
    assert boundary(a,b)[0] == tuple(K)
    pair(2,[2,3,4,5])
    if m == 17:
        pair(2,[4,5,8,9,10])
        target = (2,0,8,16,17,9,6,7,14,5,15,4,12,13,3,10,1,11)
    else:
        target = (0,8,12,5,6,11,3,13,4,9,10,1,7,2)
    ref = boundary(a,b)
    assert ref[0] == target and all(a.credits)
    split = len(word)
    for _ in range(periods):
        if m == 13:
            assert pair(2,[]) == 24
            assert pair(2,[12]) == 22
            assert pair(2,[]) == 25
            assert pair(2,[]) == 23
            assert pair(3,[14],remark=2) == 21
        else:
            assert pair(3,[],remark=6) == 30
            assert pair(2,[11]) == 30
            assert pair(2,[11]) == 32
            assert pair(2,[15]) == 31
            assert pair(2,[]) == 31
            assert pair(2,[]) == 32
        assert boundary(a,b) == ref
    return word[:split],word[split:]


def replay(m, prefix, cycle, names=None):
    """Independent hand-ordered list implementation."""
    assert set(prefix+cycle) == set(range(names or m+2))
    counts = []
    for k in (m,m+1):
        q, marked = [], set()
        for part in (prefix,cycle):
            misses = 0
            for x in part:
                if x in q:
                    marked.add(x)
                else:
                    misses += 1
                    if len(q) == k:
                        while q[0] in marked:
                            marked.remove(q[0])
                            q.append(q.pop(0))
                        q.pop(0)
                    q.append(x)
        counts.append(misses)
    return Fraction(counts[1], counts[0])


# Hand-relative codes from the one-spare search. Each row has a
# preparation and a repeat, both following the m distinct initial requests.
CODES = {
    2: ("1 0 5 5",
        "1 0 0 5 5"),
    3: ("0 7 0 4 1 2 0 3 7",
        "1 2 1 0 0 7 7"),
    4: ("3 2 1 0 9 0 4 9",
        "0 3 0 2 1 1 9 9 0 2 3 1 0 1 9 9 3 0 1 2 0 1 9 9 3 0 0 1 1 2 9 9"),
    5: ("0 11 6 7 8 9 1 0 5 4 3 2 11 7 4 0 1 6 8 4 3 2 1 1 9 11 11",
        "0 1 2 3 4 0 0 1 1 11 11"),
    6: ("13 0 6 8 1 0 9 12 0 7 8 5 4 3 1 13 10 9 2 3 4 0 0 1 13 9 13",
        "0 1 2 3 5 0 0 1 1 4 13 13 0 1 3 2 4 5 0 0 1 1 13 13 1 0 2 3 4 5 1 0 0 2 2 13 0 13"),
}


def small_cycle(m):
    a,b = Clock(m),Clock(m+1)
    prefix,period = CODES[m]
    alphabet = set(range(m+2))

    def send(x):
        a.access(x)
        b.access(x)
        return x

    def play(codes):
        word = []
        for c in map(int, codes.split()):
            if c < m:
                y = a.order()[c]
            elif c == 2*m+1:
                y = min(alphabet - a.loc.keys() - b.loc.keys())
            else:
                y = b.order()[c-m]
                assert y not in a.loc
            assert y in alphabet
            word.append(send(y))
        return word

    first = [send(i) for i in range(m)] + play(prefix)
    state = boundary(a,b)
    block = play(period)
    assert boundary(a,b) == state
    return first,block


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    for n,ratio in enumerate(("3/2","2","5/2","9/2","31/6"),2):
        first,block = small_cycle(n)
        assert replay(n,first,block) == Fraction(ratio)
        print(n,n+1,"ratio",ratio,"names",n+2,"prefix",len(first),"period",len(block))
    for n in (7,8,9,10,13,17):
        if n == 7:
            (a,b), expected = odd_word(7,1), Fraction(47,8)
        elif n == 9:
            (a,b), expected = nine(1), Fraction(123,16)
        elif n in (13,17):
            (a,b), expected = longer(n,1), Fraction(2*n-3,2)
        else:
            (a,b), expected = even_build(n,1), Fraction(n-1)
        assert replay(n,a,b) == expected
        print(n, n+1, "ratio", expected, "names", n+2, "prefix", len(a), "period", len(b))
    a,b = nine_unrestricted(1)
    assert replay(9,a,b,12) == Fraction(31,4)
    print(9,10,"ratio",Fraction(31,4),"names",12,"prefix",len(a),"period",len(b))
    a,b = nine_unrestricted(1178)
    assert len(a+b) == 173416
    assert replay(9, [], a+b, 12) == Fraction(146125,19008) > Fraction(123,16)
    print("Finite separation on 12 names verified at length", len(a+b))
    for n in range(11, 68, 4):
        assert replay(n, *odd_word(n)) == Fraction(2*n-3,2)
    for n in range(11, 1024, 4):
        odd_plan(n)
    print("All 4k+3 plans through 1023 and cold replays through 67 passed.")
