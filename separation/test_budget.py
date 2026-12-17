"""Independent cold-start checks for the budget construction in Section 6."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'bounds'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'finite'))
from clocks import Clock
from evaluate import read, excess
from budget import budget


def check(m, M):
    a = m-1
    d = M-m+1
    A,B = Clock(m),Clock(M)

    def touch(x):
        A.access(x)
        B.access(x)

    def missing():
        return next(i for i in range(M+1) if i not in B.loc)

    for i in range(m):
        touch(i)
    for q in range(5):
        for e in range(d):
            j = m + q*d + e
            lo,hi = budget(m,M,j)
            assert A.misses+e==j and B.misses+e==lo<=hi
            if e==0 or (d>=3*a and e < d-(a-1)-max(0,a-1-(d-3*a))):
                assert lo==hi
        for i in range(d):
            if i<=d-m:
                for x in A.order():
                    touch(x)
            x=missing()
            assert x not in A.loc
            touch(x)
        for _ in range(a):
            x=missing()
            assert x in A.loc
            touch(x)
    assert (A.misses,B.misses)==(m+5*d,m+5*M)
    return 5*d


if __name__=='__main__':
    if not __debug__:raise SystemExit('Use Python without -O')
    checks=sum(check(m,M) for m in range(2,21) for M in range(4*m-4,4*m+12))
    print('Large-gap budget checks', checks)
    from math import isqrt
    extra=sum(check(m,M) for m in range(5,26)
              for M in range(2*(m-1)+isqrt(3*(m-1)**2)+1,4*(m-1)))
    print('Extended range budget checks',extra)
    data=Path(__file__).resolve().parents[1]/'finite'/'evidence'/'periods.txt'
    for (m,M),row in read(data):
        for j in range(200):
            lo,hi=budget(m,M,j)
            assert lo<=j+excess(row,max(0,j-m))<=hi
    print('18 exact rows checked for budgets 0 through 199')
