"""Bounds on clear-insertion CLOCK miss amplification. Python 3.10+."""
from fractions import Fraction as Q
from argparse import ArgumentParser

def adjacent_lower(m):
    """Proved lower bound on A_{m+2}(m,m+1) for all m >= 6."""
    if m < 6:
        raise ValueError("require m >= 6")
    if m % 2 == 0:
        return Q(m-1)
    if m < 13:
        return Q(2*m-3, 2)
    k = m//4
    if m % 4 == 1:
        return m-1-Q(3, 2*k)
    return m-1-Q(1, 2*k+2)-Q(1, 2*k+1)


def lower(m,d):
    M=m+d-1
    if m>=3*(d+1):
        return Q(2*(m//(d+1))*(d+1)-3,d)
    if (m,M)==(8,10):
        return Q(4)
    if 2*d+2<=m<3*d and (3*d-m)%2:
        # One protected slot. A collision every (m-2)/2 rounds only for odd d.
        cost=Q(2,m-2) if d%2 else Q(0)
        return Q(M-1)/(d+cost)
    return Q(M,d)

def estimate(m,M,*,lookup=True):
    """Return exact rational lower and upper bounds, or the same value twice."""
    if not (1<=m<M):
        raise ValueError("require 1 <= m < M")
    d=M-m+1
    a=m-1
    if m<=2 or (M>=2*a and (M-2*a)**2>=3*a*a):
        return (Q(M,d),)*2
    if (m,M)==(5,6):
        return (Q(9,2),)*2
    if lookup and d==2 and 7<=m<=10:
        from pathlib import Path
        import sys
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
        from exact import exact
        return (exact(m,M)[0],)*2
    if lookup:
        from evaluate import read,ratio
        from pathlib import Path
        data=dict(read(Path(__file__).parent/'evidence'/'periods.txt'))
        if (m,M) in data:
            return (ratio(m,data[m,M]),)*2
    lo=lower(m,d)
    if d==2 and m>=6:
        lo=max(lo,adjacent_lower(m))
    return lo,1+Q(2*a-int(m>=5 or d==2),d)

def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("m",type=int)
    parser.add_argument("M",type=int)
    parser.add_argument("--no-table",action="store_true")
    a=parser.parse_args()
    if not 1<=a.m<a.M:parser.error("require 1 <= m < M")
    l,u=estimate(a.m,a.M,lookup=not a.no_table)
    if l==u:
        print('Exact ratio',l)
        return
    print('Guaranteed interval',l,'to',u,'(strict upper bound)' if a.M==a.m+1 and a.m>=3 else '')
    print('Arithmetic midpoint',(l+u)/2,'maximum absolute error',(u-l)/2)
    print('Harmonic midpoint',2*l*u/(l+u),'maximum relative error',(u-l)/(u+l))

if __name__=='__main__':main()
