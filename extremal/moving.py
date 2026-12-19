"""Odd adjacent CLOCK witnesses from the moving page construction.

Indices in the proof start at one. The alphabet consists of 0,...,m+1.
The order and bit checks in this file are supplementary to the hand proof.
"""
import argparse
from fractions import Fraction
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "adjacent"))
sys.path.insert(0, str(ROOT / "estimate"))
from clock_estimate import adjacent_lower as lower
from witness import Clock, predecessor, prepare, stationary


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


def plan(m):
    period(m)
    core = stationary(m-1)
    F = order(m, 0, core)
    assert [F[i-1] for i in (4,6,8,10,14)] == [m-1,m,m-3,m-2,m-4]
    H = [2,4,6,7,8,9,10]
    h = [2,3,4,6]
    G,t = predecessor(F,H)
    K,u = predecessor(G,h)
    assert t == u == 2 and K[2] == m
    return core,K,[(h,G),(H,F)]


def build(m, repeats=1):
    """Return a concrete cold prefix and the requested number of periods."""
    if repeats < 1:
        raise ValueError("require at least one period")
    R = period(m)
    k, M = m//4, m+1
    core,K,warm = plan(m)
    # Cold inversion for j=3 of the separated-victims preparation.
    v = m-1
    t = m+1-K[3]
    src = [0]
    for i in range(2,M+1):
        if i in (v,v+1):
            src.append(1 if i == v else t)
        else:
            dest = 3+i if i < v else i-v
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
        if cold or (steady and m%4 == 3 and t == 3):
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
    for marks,target in warm:
        play(2, marks)
        check(target)
    split = len(word)
    moving = a.order()[1]
    for _ in range(repeats):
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
    return word[:split],word[split:]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("m",type=int,help="odd smaller capacity, at least 13")
    cli.add_argument("--emit",action="store_true",help="print the concrete word")
    opt = cli.parse_args()
    if not __debug__:
        cli.error("run with assertions enabled")
    if opt.m < 13 or opt.m%2 == 0:
        cli.error("require odd m >= 13")
    a,b = build(opt.m)
    print("frames",opt.m,opt.m+1,"names",opt.m+2,"prefix",len(a),"period",len(b),
          "small misses per period",2*period(opt.m),"ratio",lower(opt.m))
    if opt.emit:
        print(*a,*b)
