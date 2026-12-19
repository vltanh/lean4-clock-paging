"""Cold witnesses for clear-on-insertion, one-bit CLOCK at two capacities."""
from construct import Clock, prepare
import argparse

def two(M,j):
    """Maximize the M-slot misses subject to exactly j two-slot misses."""
    if M<3 or j<0: raise ValueError('require M >= 3 and j >= 0')
    if j<=M:return list(range(j))
    d=M-1
    p=[0,1]; u=set(range(M+1))
    a,b=Clock(2),Clock(M)
    for x in p: a.access(x);b.access(x)
    def get(x):
        p.append(x);a.access(x);b.access(x)
    q,r=divmod(j-2,d)
    for t in range(q):
        for i in range(d):
            if i<d-1:
                for x in a.order():get(x)
            get(min(u-b.loc.keys()))
        x,=u-b.loc.keys()
        assert x in a.loc
        get(x)
    for i in range(r):get(min(u-b.loc.keys()))
    assert (a.misses,b.misses)==(j,j+q)
    return p

def order(n,L):
    """Entry i of the output is the corresponding small position (1-based)."""
    f=[]
    for i in range(n):
        row=(n-1-i)*L
        h=((1-i)%n)*L+2
        f.extend(([row+1,h] if i==1 else [h,row+1])+list(range(row+3,row+L+1)))
    return f

def five(rounds):
    """A 25-request prefix followed by 11 requests per round."""
    word=[0,0,1,1,2,2,3,4,4,5,0,5,3,0,6,4,1,1,2,2,3,3,0,4,0]
    a,b=Clock(5),Clock(6)
    for x in word:a.access(x);b.access(x)
    split=len(word)
    for t in range(rounds+1):
        A,B=a.order(),b.order()
        assert B[1:]==A[2:]+A[:2] and all(a.credits)
        assert [b.credits[b.loc[x]] for x in B]==[0,0,0,0,1,1]
        assert (a.misses,b.misses)==(11+2*t,8+9*t)
        if t==rounds:break
        for _ in range(9):
            x,=set(range(7))-b.loc.keys()
            word.append(x);a.access(x);b.access(x)
        for x in a.order()[:2]:
            word.append(x);a.access(x);b.access(x)
    return word[:split],word[split:]

def build(m,M,rounds=3):
    if not 1<=m<M or rounds<0:raise ValueError('require 1 <= m < M and rounds >= 0')
    if (m,M)==(5,6):return five(rounds)
    d=M-m+1
    L=d+1
    n=m//L
    if n<3:raise ValueError('require m >= 3*(M-m+2)')
    r=n*L;s=r-d
    # F is stationary. K and G are its two startup permutations.
    F=order(n,L)
    K=[r]+F[:L-1]+F[L:]
    G=F[:L-1]+[F[2*L-1],F[L-1],F[L+1],F[L]]+F[L+2:2*L-1]+F[2*L:]
    # The first warm round uses all marked shared slots. Target K has
    # fresh pages at small output positions I, in order of admission.
    I=K[1:d]+[K[0]]
    assert I==sorted(I) and I[-1]==r
    t=r-I[0]+1
    J=[i+t-r for i in I]
    def original(x):
        assert x not in I
        return x+t if x<I[0] else x+t-r
    X=[original(x) for x in K[d:]]
    assert sorted(X+J)==list(range(1,r+1))
    # At the end of the warm round fillers must be just after small position 1.
    pad=list(range(r+1,m+1))
    small=list(range(1,r+1))
    small[t+1:t+1]=pad
    # use physical names 0,...,M-1 for prepare()
    big=list(range(m+1,M+1))+pad+X+J
    word=[x+1 for x in prepare([x-1 for x in small],[x-1 for x in big])]
    a,b=Clock(m),Clock(M)
    for x in word:a.access(x);b.access(x)
    alphabet=set(range(1,M+2))
    fillers=set(pad)
    def get(x):
        for y in pad:
            assert y in a.loc and y in b.loc
            a.access(y);b.access(y);word.append(y)
        a.access(x);b.access(x);word.append(x)
    def ask_gap():
        x,=alphabet-b.loc.keys()
        get(x)
    def ord0(c):
        return [x for x in c.order() if x not in fillers]
    def check(form):
        A,B=ord0(a),ord0(b)
        assert len(A)==r and len(B)==r+d-1
        assert B[d-1:]==[A[i-1] for i in form]
        assert not any(b.credits[b.loc[x]] for x in B)
    def phase(skip,H,goal):
        A,B=ord0(a),ord0(b)
        u,v=a.misses,b.misses
        for x in B[-d:]:get(x)
        for pos in sorted(H):get(B[d-2+pos])
        assert all(a.credits[a.loc[x]] for x in A)
        ask_gap()
        for pos in sorted(skip):get(A[pos-1])
        for _ in range(d-1):ask_gap()
        while not a.loc.keys()<=b.loc.keys():
            assert b.misses-v<=2*r
            ask_gap()
        assert (a.misses-u,b.misses-v)==(d,2*r-1-len(H))
        check(goal)
    phase(set(range(1,t+1))-set(J),set(range(1,s+1)),K)
    phase({2},{1,L+2},G)
    phase({2},{2,*range(L+1,2*L+1)},F)
    split=len(word)
    for _ in range(rounds):phase({2},{2,L+2},F)
    return word[:split],word[split:]
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('m',type=int)
    p.add_argument('M',type=int)
    p.add_argument('count',type=int,help='small misses if m=2, repeating rounds otherwise')
    p.add_argument('--emit',action='store_true',help='write one page per line')
    a=p.parse_args()
    if a.m==2:pre,post=[],two(a.M,a.count)
    else:pre,post=build(a.m,a.M,a.count)
    if a.emit:
        for x in pre+post:print(x)
    else:
        print('requests',len(pre)+len(post),'including startup',len(pre))
        for k in (a.m,a.M):
            c=Clock(k)
            for x in pre:c.access(x)
            cost=c.misses
            for x in post:c.access(x)
            print('slots',k,'total misses',c.misses,'after startup',c.misses-cost)
