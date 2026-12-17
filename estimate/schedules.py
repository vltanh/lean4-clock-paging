"""Construct and replay the additional lower-bound schedules in clock_estimate.pdf."""
from clocks import Clock,prepare
from fractions import Fraction as Q
from clock_estimate import lower

def schedule(m,d):
    # Only for d < m < 3(d+1), except (m,d)=(8,3).
    assert d<m<3*(d+1)
    q,r=divmod(m,d)
    if r<=1:return m,list(range(1,d+1))
    if q==1:return m,list(range(1,2*r,2))+list(range(2*r,m))
    if q==3:
        assert r==2
        return m,[1]+list(range(d+3,2*d+2))
    assert q==2
    a=m-((d-r)%2)
    R=a-2*d
    return a,[1+3*j for j in range(R)]+[3*R+k+4*j for j in range((d-R)//2) for k in (1,2)]

def perm(a,J):
    d=len(J);q,r=divmod(a,d);t=J[-1]
    assert J[0]==1 and sorted(set(J))==J and t<=a
    # Concatenate prior batches, newest first, keeping only pages still alive.
    F=[];victims=set(J)
    for h in range(1,q+2):
        for i in [d]+list(range(1,d)):
            lifetime=q+int(r>0 and (i==d or i<r))
            if h>lifetime:continue
            pos=(J[i-1]-1-h*t)%a+1
            assert (pos in victims)==(h==lifetime)
            F.append(pos)
    assert sorted(F)==list(range(1,a+1)) and set(F[-d:])==victims
    return F

def physical(m,d,rounds=4):
    M=m+d-1
    special=(m,d)==(8,3)
    if special:
        a=m
        forms=[[2,3,6,7,8,1,4,5],[8,4,7,5,6,1,2,3],[2,6,7,5,8,4,1,3],[2,5,7,6,8,3,1,4]]
        clears=[[],[2,4],[2],[2,4]]
        F=forms[0]
    else:
        a,J=schedule(m,d)
        F=perm(a,J)
    pad=[a] if m>a else []
    small=[0]+pad+list(range(1,a))
    big=list(range(m,M))+pad+[i-1 for i in F]
    w=prepare(small,big)
    A,B=Clock(m),Clock(M)
    for x in w:A.access(x);B.access(x)
    def ask(x):
        w.append(x)
        A.access(x);B.access(x)
    def touch():
        for x in pad:ask(x)
    def fresh():
        touch()
        x,=set(range(M+1))-B.loc.keys()
        ask(x)
    def order(C):return [x for x in C.order() if x not in pad]
    def match(form):
        s,b=order(A),order(B)
        assert b[d-1:]==[s[i-1] for i in form]
        assert all(B.credits[B.loc[p]]==0 for p in b[:d-1])
    collisions=[]
    for n in range(rounds+(3 if special else 0)):
        X=order(A);Y=order(B)[d-1:]
        idx=min(n,3)
        clear=clears[idx] if special else []
        match(forms[idx] if special else F)
        J=sorted(X.index(p)+1 for p in Y[-d:])
        u,v=A.misses,B.misses
        touch()
        for i,x in enumerate(Y,1):
            if i not in clear:ask(x)
            else:assert not B.credits[B.loc[x]]
        assert all(A.credits)
        collision=A.order()[0] in pad
        fresh()
        if collision:
            collisions.append(n)
            assert pad[0] not in A.loc
            ask(pad[0])
        for i in range(1,J[-1]+1):
            if i not in J:ask(X[i-1])
        for _ in range(1,d):fresh()
        while not set(A.loc)<=set(B.loc):
            assert B.misses-v<=2*m
            fresh()
        assert A.misses-u==d+collision and B.misses-v==a+d-1+len(clear)
        match(forms[min(n+1,3)] if special else F)
    if pad and a%2:
        p=(a-1)//2
        assert collisions==list(range(p,rounds,p)),(m,d,collisions)
        assert lower(m,d)==Q(a+d-1)/(d+Q(1,p))
    else:
        assert not collisions
        assert lower(m,d)==(4 if special else Q(a+d-1,d))
    return w
