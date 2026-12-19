"""Independent semantic tests using an array CLOCK with a rotating hand."""
from fractions import Fraction
from itertools import product
from pathlib import Path
from formula import matrix,reset,karp,trace_ratio,finite

class Ring:
    def __init__(self,k):
        self.k=k
        self.hand=self.miss=0
        self.x=[None]*k
        self.hit=[False]*k
    def use(self,page):
        if page in self.x:
            self.hit[self.x.index(page)]=True
            return
        self.miss+=1
        while self.hit[self.hand]:
            self.hit[self.hand]=False
            self.hand=(self.hand+1)%self.k
        self.x[self.hand]=page
        self.hand=(self.hand+1)%self.k
    def order(self):
        return self.x[self.hand:]+self.x[:self.hand]
    def bits(self):
        return self.hit[self.hand:]+self.hit[:self.hand]

def state(a,b):
    names={}
    x=[]
    for p in a.order()+b.order():
        x.append(None if p is None else names.setdefault(p,len(names)))
    return (tuple(x),tuple(a.bits()+b.bits()))

def decode(path,m,M):
    a,b=Ring(m),Ring(M)
    def request(x):
        a.use(x);b.use(x)
    for x in range(m):request(x)
    def play(codes):
        w=[]
        for t in codes:
            if t<m:x=a.order()[t]
            elif t<m+M:
                x=b.order()[t-m]
                assert x not in a.x
            else:
                assert t==m+M
                x=min(set(range(m+M))-set(a.x)-set(b.x))
            assert x is not None
            request(x)
            w.append(x)
        return w
    return a,b,play,play(path)

def lower(file):
    lines=Path(file).read_text().splitlines()
    m,M=map(int,lines[0].split()[1:4:2])
    ans=Fraction(1)
    for i,line in enumerate(lines):
        if line.startswith(('lower ','finite ')):
            ans=Fraction(line.split()[1])
            a,b,play,_=decode(list(map(int,lines[i+1].split()[1:])),m,M)
            tail=list(map(int,lines[i+2].split()[1:]))
            if lines[i+2].startswith('cycle'):
                x,y,s=a.miss,b.miss,state(a,b)
                for _ in range(50): play(tail)
                assert state(a,b)==s
                assert Fraction(b.miss-y,a.miss-x)==ans
            else:
                play(tail)
                assert Fraction(b.miss,a.miss)==ans
    assert lines[-1].startswith('upper ')
    assert Fraction(lines[-1].split()[1])==ans
    print('Independent lower replay',m,M,ans)

def words(m,M,maxlen):
    # Restricted growth strings cover all equality patterns.
    best=[0]*(maxlen+1)
    count=0
    def go(seq,n):
        nonlocal count
        a,b=Ring(m),Ring(M)
        for p in seq:a.use(p);b.use(p)
        best[a.miss]=max(best[a.miss],b.miss)
        count+=1
        if len(seq)<maxlen:
            for p in range(n+1):go(seq+[p],max(n,p+1))
    go([],0)
    return best,count

def check():
    for m,M in [(1,2),(1,3),(2,3),(2,4),(3,4)]:
        T,f=matrix(m,M)
        R=reset(T,f,m)
        ans=karp(R)
        if len(R)<=60:assert trace_ratio(R)==ans
        assert ans==Fraction(M,M-m+1)
        best,count=words(m,M,9)
        assert all(x<=finite(T,f,m,j) for j,x in enumerate(best))
        if m<=2:
            for j in range(200):
                expected=j if m==1 else j+max(0,j-2)//(M-1)
                assert finite(T,f,m,j)==expected
        print('Transfer',m,M,len(T),'Karp ratio',ans,'string patterns checked',count,flush=True)

if __name__=='__main__':
    import sys
    if not __debug__:raise SystemExit('Use Python without -O')
    if len(sys.argv)>1:
        for fn in sys.argv[1:]:lower(fn)
    else:check()
