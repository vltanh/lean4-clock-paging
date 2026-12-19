"""Event-level audit of the large-gap proof. Standard library, assertions on."""
from collections import namedtuple
from random import Random
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'bounds'))
from clocks import Clock,construction
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from exact import exact
from fractions import Fraction

Tick=namedtuple('Tick','S L small big req x joint')
def audit(m,M,word):
    """Obtain productive inspections by pairing each gain to its previous eviction."""
    a=m-1
    d=M-a
    A=Clock(m)
    big=[None]*M
    flags=[0]*M
    ticks=[None]
    last_eviction={}
    productive={}
    losses=0
    misses=0
    for n,x in enumerate(word):
        joint=A.access(x)
        if x in big:
            if joint:losses+=1
            flags[big.index(x)]=1
            continue
        misses+=1
        if not joint:
            v=last_eviction[x]
            assert x in ticks[v].small
            productive[v]=(x,n)
        while True:
            j=(len(ticks)-1)%M
            ticks.append(Tick(A.misses,losses,frozenset(A.loc),tuple(big),n,x,joint))
            if not flags[j]:break
            flags[j]=0
        last_eviction[big[j]]=len(ticks)-1
        big[j]=x
    gains=sorted(productive)
    assert len(gains)-losses==misses-A.misses
    if not gains:return (0,0,0,0)
    assert ticks[gains[0]].S>=M+1
    for t,(x,n) in productive.items():
        assert t>M
        b=ticks[t-M]
        assert x in b.small and x not in word[b.req+1:n]
        assert ticks[t].S-b.S<=2*a
        if d>=3*a:
            assert ticks[t].S-b.S<=2*a-1
    groups=[]
    for t in gains:
        if not groups or t>=groups[-1][0]+M:groups.append([])
        groups[-1].append(t)
    stale=late=exception=0
    test=Clock(m);large=Clock(M);pos=0
    last_small={};last_access={}
    for i,G in enumerate(groups):
        t=G[0];k=len(G);T=ticks[t];B=ticks[t-M]
        X={productive[u][0] for u in G}
        assert len(X)==k<=a and X<=T.small and T.x not in X
        e=int(not B.joint)
        exception+=e
        if e:
            assert t>2*M
            assert T.S-B.S>=d-a
            assert B.L-ticks[t-2*M].L>=d-3*a
            assert d<3*a
        if i+1==len(groups):continue
        h=groups[i+1][0];H=ticks[h]
        delta=d-(H.S-T.S)
        ell=T.L-B.L
        if h>=t+2*M:
            assert delta<=0
            continue
        w=h-2*M;s=h-M
        old=(set(H.big)-H.small-T.small)-set(word[T.req+1:H.req+1])
        assert len(old)>=delta
        if not old:continue
        stale+=len(old)
        assert old<=set(T.big)-T.small
        # Exclude those whose final small admission since B was a loss.
        active={};unpaid=set()
        while pos<=T.req:
            z=word[pos]
            sm=test.access(z);bg=large.access(z)
            if sm:last_small[z]=(pos,not bg)
            last_access[z]=pos
            pos+=1
        for x in old|X:
            j=last_access[x]
            ad,is_loss=last_small[x]
            active[x]=(ad,is_loss)
            if x in old:
                assert j>ticks[w].req
                if ad<=B.req or not is_loss:unpaid.add(x)
        if not unpaid:continue
        assert len(unpaid)<=a-1+e
        assert T.S-B.S<=2*a-len(unpaid)
        r=0
        for u in G:
            x=productive[u][0]
            ad,lost=active[x]
            if ad>B.req and not lost:
                assert ad==ticks[u-M].req and u-M>w
                r+=1
        late+=r
        assert delta<=a-k+r+e+ell
        if r:
            assert ticks[s].S-T.S<=m-k
            assert X<=ticks[s].small
            f=int(not ticks[s].joint)
            assert H.S-ticks[s].S<=2*a-r-1+f
            assert 2*(a-k)+ell>=d-2*a-e-f
            assert H.S-ticks[s].S<=2*a-r
        if M>=2*a and (M-2*a)**2>=3*a*a:
            assert a*delta<=d*(a-k+ell)
        if d>=3*a:
            assert e==0 and r<=a-k+ell
            if r:assert H.S-ticks[s].S<=2*a-r-1
            assert delta<=2*(a-k+ell+e)
    if M>=2*a and (M-2*a)**2>=3*a*a:
        assert d*(misses-A.misses)<=a*(A.misses-m)
    return len(gains),stale,late,exception

def mixed(m,M,n,rng):
    A,B=Clock(m),Clock(M)
    w=[]
    for i in range(n):
        S=set(A.loc);L=set(B.loc)
        r=rng.random()
        if S-L and r<.6:x=rng.choice(sorted(S-L))
        elif S and r<.52:x=rng.choice(sorted(S))
        elif L-S and r<.59:x=rng.choice(sorted(L-S))
        else:x=i
        A.access(x);B.access(x)
        w.append(x)
    return w


def main():
    if not __debug__:raise SystemExit('Use Python without -O')
    rng=Random(2026)
    count=0
    accum=[0]*4
    for m in range(2,11):
        for d in sorted({2,3,m,2*m-1,3*(m-1),3*(m-1)+1,4*(m-1),4*(m-1)+1,5*m+1}):
            M=m+d-1
            for trial in range(20):
                w=[rng.randrange(M+rng.randrange(1,m+3)) for _ in range(9*M)]
                out=audit(m,M,w)
                for j,x in enumerate(out):accum[j]+=x
                count+=1
    print('Random words',count,'gains, stale pages, late starts, gain boundaries',accum)
    accum=[0]*4
    rng=Random(1)
    for _ in range(30000):
        m=rng.randrange(2,8);M=rng.randrange(m+1,5*m)
        res=audit(m,M,mixed(m,M,7*M,rng))
        for j,x in enumerate(res):accum[j]+=x
    print('Mixed words 30000, gains, stale pages, late starts, gain boundaries',accum)
    pairs=0
    for m in range(2,14):
        for d in [3*(m-1),3*(m-1)+1,4*(m-1),4*(m-1)+1,6*m+1]:
            M=m+d-1
            value,method=exact(m,M)
            assert value==Fraction(M,d) and 'theorem' in method
            u,v=construction(m,M,4)
            A,B=Clock(m),Clock(M)
            for x in u:A.access(x);B.access(x)
            s,b=A.misses,B.misses
            for x in v:A.access(x);B.access(x)
            assert (A.misses-s,B.misses-b)==(4*d,4*M)
            assert audit(m,M,u+v)[0]>=4*(m-1)
            pairs+=1
    print('Cold constructions and four full rounds checked on',pairs,'pairs')

    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'adjacent'))
    from witness import build as separated
    late=0
    for m in range(6,21):
        prefix,tail=separated(m,6)
        late+=audit(m,m+1,prefix+tail)[2]
    assert late>0
    print('Late joint admissions tested on 15 adjacent constructions')
    from math import isqrt
    for m in range(5,500):
        a=m-1
        M=2*a+isqrt(3*a*a)+1
        assert exact(m,M,lookup=False)[0]==Fraction(M,M-a)
        if m<=32:
            assert M<4*a
            u,v=construction(m,M,5)
            assert audit(m,M,u+v)[0]>=5*a
    print('New exact boundary checked through m = 499, cold replay through m = 32')
    assert exact(5,6,lookup=False)[0]==Fraction(9,2)
    assert exact(3,4,lookup=False)[0]==2
    assert exact(6,7)[0]==Fraction(31,6)
    assert exact(101,10**40)[0]==Fraction(10**40,10**40-100)
    print('Exact solver checks passed for graph, table, and large-gap branches')

if __name__=='__main__':main()
