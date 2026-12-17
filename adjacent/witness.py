"""Cold adjacent witnesses for m >= 6. All indices in the construction are one-based."""
from pathlib import Path
from argparse import ArgumentParser
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bounds'))
from clocks import Clock, prepare


def stationary(m):
    """Large hand order of small positions. Zero denotes the private page."""
    assert m>=6 and m%2==0
    f=[None]*(m+2)
    f[2]=0
    for p,x in [(4,m-1),(6,m)]:
        while x>0:
            assert f[p] is None
            f[p]=x
            if x>2:
                p={m-2:1,m:3}.get(p,p+4)
            x-=2
    assert f[m-1]==1 and f[m+1]==2
    assert sorted(f[1:])==list(range(m+1))
    return f[1:]


def predecessor(out,marks):
    """Undo one ordinary transition from private position 1, with no trailing slots."""
    m=len(out)-1
    s=out.index(0)+1
    assert s in (1,2)
    v=m+1-s
    H=set(marks)
    assert H<=set(range(2,v))
    clear=[i for i in range(2,v) if i not in H]
    assert clear and out[s+clear[0]]==m
    t=m+1-out[s+1]
    assert 2<=t<=m
    dest={i:s+1+j for i,j in zip(clear,clear[1:])}
    dest[clear[-1]]=3-s
    for i in H:dest[i]=s+1+i
    if s==2:dest[m]=3
    f=[0]+[(out[dest[i]-1]+t-1)%m+1 for i in range(2,v)]
    f+=[1]+[(out[dest[i]-1]+t-1)%m+1 for i in range(v+1,m+1)]+[t]
    assert sorted(f)==list(range(m+1))
    assert set(range(2,t))<={f[i-1] for i in H}
    return f,t


def plan(m):
    """Return initial warm target and forward rounds, including the stationary order."""
    f=stationary(m)
    if m==6:back=[[2,4],[2,3,5]]
    elif m==8:back=[[2,4,6],[2,4,5],[2,3,4,6]]
    elif m==10:back=[[2,4,5,6,7,8],[2,3,4,6,8,9]]
    else:back=[[2,4,6,7,8,9,10],[2,3,4,6]]
    rounds=[]
    for H in back:
        old,t=predecessor(f,H)
        rounds.append((t,H,f))
        f=old
    j=f.index(m)+1
    assert j in (2,3) and set(range(2,j+1))<=set(rounds[-1][1])
    return f,rounds[::-1]


def build(m,repeats):
    if m<6 or repeats<0:raise ValueError('require m >= 6 and nonnegative repeats')
    n=m-m%2
    K,rounds=plan(n)
    j=K.index(n)+1
    t=n+1-K[j]
    # Cold all-marked round. The two marked victims are at v,v+1.
    v=n+2-j
    src=[None,0]+[0]*n
    src[v],src[v+1]=1,t
    for i in range(2,n+2):
        if i in (v,v+1):continue
        dest=i-v if i>v+1 else j+i
        src[i]=(K[dest-1]+t-1)%n+1
    assert sorted(src[1:])==list(range(n+1))
    pad=[n+1] if m>n else []
    offsets=[0,t]
    for advance,_,_ in rounds:offsets.append((offsets[-1]+advance)%n)
    cut=next(i for i in range(1,n) if i not in offsets and (i-offsets[-1])%2)
    small=list(range(1,cut+1))+pad+list(range(cut+1,n+1))
    big=[0]+pad+src[2:]
    word=prepare(small,big)
    A,B=Clock(m),Clock(m+1)
    for x in word:A.access(x);B.access(x)

    def active(c):
        return [x for x in c.order() if x not in pad]

    def request(x):
        for y in pad:
            assert y in A.loc and y in B.loc
            A.access(y);B.access(y)
            word.append(y)
        A.access(x);B.access(x);word.append(x)

    def missing():
        x,=set(range(m+2))-B.loc.keys()
        request(x)

    def verify(f):
        a,b=active(A),active(B)
        assert [a.index(x)+1 if x in a else 0 for x in b]==f
        assert not any(B.credits[B.loc[x]] for x in b)

    def run(t,H,target,cold=False,steady=False):
        a,b=active(A),active(B)
        if not cold:
            for x in [a[0],a[t-1]]+[b[i-1] for i in H]:request(x)
        assert all(A.credits[A.loc[x]] for x in a)
        u,z=A.misses,B.misses
        missing()
        if steady:missing()  # gain at the private slot in position 2
        assert set(A.loc)<=set(B.loc)
        for x in a[1:t-1]:request(x)
        missing()
        while not set(A.loc)<=set(B.loc):
            assert B.misses-z<2*n
            missing()
        assert A.misses-u==2
        if steady:assert B.misses-z==2*n-2
        verify(target)

    run(t,[],K,cold=True)
    for t,H,f in rounds:run(t,H,f)
    split=len(word)
    for _ in range(repeats):run(2,[],f,steady=True)
    return word[:split],word[split:]


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('m',type=int)
    parser.add_argument('rounds',type=int)
    parser.add_argument('--emit',action='store_true')
    opt=parser.parse_args()
    if not __debug__:raise SystemExit('Run with assertions enabled')
    prefix,tail=build(opt.m,opt.rounds)
    if opt.emit:print(*prefix,*tail)
    else:
        print('Prefix length',len(prefix),'repeat length',len(tail))
        print('Repeating misses',2*opt.rounds,2*(opt.m-opt.m%2-1)*opt.rounds)
