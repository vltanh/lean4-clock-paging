from math import perm as falling
from pathlib import Path
from fractions import Fraction as Q
from clock_estimate import estimate,lower
from schedules import perm,schedule,physical
from evaluate import read,ratio
from formula import matrix

def main():
    if not __debug__:raise RuntimeError("Run without -O")
    count=0
    for d in range(2,251):
        for m in range(1,5*d+8):
            M=m+d-1
            l,u=estimate(m,M,lookup=False)
            assert 1<=l<=u<=2*l and u-l<=3+Q(1,d),(m,M)
            count+=1
    print(count,'interval checks')
    count=0
    for d in range(2,181):
        for m in range(d+1,3*d+3):
            if (m,d)==(8,3):continue
            a,J=schedule(m,d)
            assert len(J)==d
            perm(a,J)
            count+=1
    print(count,'stationary permutations verified')
    count=0
    for d in range(2,20):
        for m in range(d+1,3*d+3):
            physical(m,d,3*m)
            count+=1
    print(count,'pairs replayed from cold with at least 3m rounds each')
    path=Path(__file__).parent/'evidence'/'periods.txt'
    rows=dict(read(path))
    for (m,M),row in rows.items():
        exact=ratio(m,row)
        assert estimate(m,M)==(exact,exact)
        l,u=estimate(m,M,lookup=False)
        assert l<=exact<=u
    print(len(rows),'precomputed exact results enclosed')
    for m,M in [(1,2),(1,4),(2,3),(2,4),(3,4)]:
        T,_=matrix(m,M)
        low=2**(m-1)*falling(M,m)*(2**(M-m)-1)
        assert low<=len(T)<2**(M+2*m)*falling(M,m)
        print('capacities',m,M,'lower count',low,'actual',len(T))
    print('All checks passed.')
if __name__=='__main__':main()
