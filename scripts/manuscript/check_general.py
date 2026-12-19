"""Independent consistency checks for the uniform, finite, and counter theorems."""
from fractions import Fraction
from math import perm
from pathlib import Path
from benchmarks import offline
from replay import Queue
from pages import Ring
from counters import first_anomaly, envelope, extremal
from interval import bounds
from schedules import schedule, perm as rotation, physical
from near import build
from formula import matrix, reset, karp
from budgets.evaluate import read, ratio, excess

def cost(n, b, cap, word):
    q = Ring(n,b,cap)
    for x in word:
        q.access(x)
    return sum(q.miss.values())

def counters():
    firsts = budgets = 0
    for M in range(1,8):
        for m in range(1,M+1):
            for cap in range(6):
                for b in range(cap+1):
                    if cap and 1 < m < M and (b<cap or m>2):
                        w = first_anomaly(m,M,b,cap)
                        j = M+1+(b==cap)
                        assert (cost(m,b,cap,w), cost(M,b,cap,w)) == (j, j+1)
                        firsts += 1
                    for j in range(m+2*(M-m+1)+1):
                        w = list(extremal(m,M,b,cap,j))
                        assert len(set(w)) <= M+1
                        assert cost(M,b,cap,w) == envelope(m,M,b,cap,j)
                        assert offline(w,m) == j
                        budgets += 1
    print(firsts,"first anomalies and",budgets,"offline comparisons verified")

def constructions():
    tests = cases = traces = 0
    for d in range(2,251):
        for m in range(1,5*d+8):
            M=m+d-1
            l,u=bounds(m,M,False)
            L,U=bounds(m,M)
            assert 1<=l<=L<=U<=u<=2*l and u-l<=3
            assert (u-l)/(u+l) <= Fraction(1,3)
            tests += 1
    for d in range(2,181):
        for m in range(d+1,3*d+3):
            if (m,d)!=(8,3):
                p,J = schedule(m,d)
                rotation(p,J)
                cases += 1
            if d<=19:
                physical(m,d,3*m)
                traces += 1
    print(tests,"intervals,",cases,"rotation schedules and",traces,"intermediate pairs verified")
    count=0
    for d in range(2,12):
        for m in range(3*(d+1),5*(d+1)):
            M=m+d-1
            pre,block=build(m,M,3)
            s,l=Queue(m),Queue(M)
            s.read(pre)
            l.read(pre)
            r=(d+1)*(m//(d+1))
            assert s.read(block)==3*d and l.read(block)==3*(2*r-3)
            count+=1
    print(count,"near-equality constructions verified")

def recurrences():
    rows=dict(read(Path(__file__).parent/"budgets"/"expected.txt"))
    for (m,M),row in rows.items():
        seq,t,p,g=row
        assert ratio(m,row)==Fraction(g,p)
        assert all(p*(m+k+x)<g*(m+k) for k,x in enumerate(seq))
        l,u=bounds(m,M)
        assert l<=ratio(m,row)<=u
        for k in range(1000):
            x=excess(row,k)
            if (m,M)==(5,6) and k>=9:
                q,r=divmod(k-9,2)
                assert x == 7*q+(18,20)[r]
            if (m,M)==(6,7) and k>=7:
                q,r=divmod(k-7,6)
                assert x == 25*q+(18,21,26,29,35,38)[r]
    assert 1000000+excess(rows[6,7],1000000-6)==5166629
    print(len(rows),"budget rows checked against theorem bounds and slopes")
    for m,M in [(1,2),(1,4),(2,3),(2,4),(3,4)]:
        T,f=matrix(m,M)
        assert 2**(m-1)*perm(M,m)*(2**(M-m)-1)<=len(T)<2**(M+2*m)*perm(M,m)
        assert karp(reset(T,f,m)) == (1 if m==1 else ratio(m,rows[m,M]))
    print("Small transfer matrices checked")

if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled.")
    counters()
    constructions()
    recurrences()
