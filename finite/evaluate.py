"""Read a vector-period certificate log, then evaluate arbitrary finite budgets."""
from pathlib import Path
from fractions import Fraction
import argparse

def read(path):
    for line in Path(path).read_text().splitlines():
        v=line.split()
        if not v:continue
        if v[0]=='budgets':e=list(map(int,v[1:]))
        if v[0]=='rec':
            m,M,t,p,g=map(int,(v[1],v[2],v[4],v[6],v[8]))
            assert len(e)==t+p+1 and e[t+p]-e[t]==g-p
            yield (m,M),(e,t,p,g)

def excess(row,k):
    e,t,p,g=row
    if k<t:return e[k]
    q,r=divmod(k-t,p)
    return e[t+r]+q*(g-p)

def ratio(m,row):
    e,t,p,g=row
    # Along each eventual residue progression, ratios are monotone or constant.
    return max([Fraction(g,p)]+[1+Fraction(e[k],m+k) for k in range(t+p)])

if __name__=='__main__':
    pa=argparse.ArgumentParser(description=__doc__)
    pa.add_argument('m',type=int,nargs='?')
    pa.add_argument('M',type=int,nargs='?')
    pa.add_argument('j',type=int,nargs='?')
    a=pa.parse_args()
    data=dict(read(Path(__file__).parent/'evidence'/'periods.txt'))
    if a.m is None:
        for (m,M),row in data.items():
            print(f'{m} -> {M}   A = {ratio(m,row)}    verified recurrence (t,p,g) = {row[1:]}')
    else:
        if (a.m,a.M) not in data:pa.error("pair outside supplied table, use formula.py or envelope.cpp")
        row=data[a.m,a.M]
        print('A =',ratio(a.m,row))
        if a.j is not None:
            if a.j<0:pa.error('j must be nonnegative')
            print('F =',a.j+excess(row,max(0,a.j-a.m)))
