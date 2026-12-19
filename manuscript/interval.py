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


def bounds(m, M, improve=True):
    """Return a certified pair. Pass improve=False for the uniform interval alone."""
    if not 1 <= m < M:
        raise ValueError("require 1 <= m < M")
    d, a = M-m+1, m-1
    lo, hi = lower(m,d), 1+Q(2*a-int(m>=5),d)
    assert 1 <= lo <= hi <= 2*lo and hi-lo <= 3
    if improve:
        if m<=2 or (M>=2*a and (M-2*a)**2>=3*a*a):
            return (Q(M,d),)*2
        if d==2:
            if m<=10:
                # The values here concern unrestricted alphabets.
                return (Q(['3/2','2','5/2','9/2','31/6','47/8','7','31/4','9'][m-2]),)*2
            lo = max(lo, adjacent_lower(m))
    return lo, hi


if __name__ == "__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("m",type=int)
    ap.add_argument("M",type=int)
    ap.add_argument("--uniform",action="store_true")
    args=ap.parse_args()
    lo,hi=bounds(args.m,args.M,not args.uniform)
    print("Interval",lo,hi)
    print("Arithmetic midpoint",(lo+hi)/2,"error at most",(hi-lo)/2)
    print("Harmonic midpoint",2*lo*hi/(lo+hi),"relative error at most",(hi-lo)/(hi+lo))
