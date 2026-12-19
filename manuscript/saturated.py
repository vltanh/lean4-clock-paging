"""Cold starts and equalities for all tested saturated counter configurations."""
from extensions import Ring


def run(m,d,C,rounds=5):
    assert 2 <= d <= C and m >= d+1
    M=m+d-1
    s,l=Ring(m,C,C),Ring(M,C,C)
    u=m-d-1
    h=C-d+1
    def parts():
        keys=l.order()
        return keys[:u],keys[u:-2:2],keys[u+1:-2:2],keys[-2],keys[-1]
    def hit(key,count=1):
        for _ in range(count):
            s.touch(key)
            l.touch(key)
    def full():
        for k in s.order():
            hit(k,C)
    # To install the final small tail with one saturated sweep, first
    # put a private page at the head, followed by all other targets.
    for x in range(M):
        hit(x)
    e,x,p,D,Y=parts()
    want=[p[0],Y]+e+x
    while set(s.order()) != set(want):
        full()
        hit(next(k for k in want if k not in s.order()))
    spare=D
    def rotate(t):
        nonlocal spare
        for _ in range(t%(m+1)):
            full()
            v=s.order()[0]
            hit(spare)
            spare=v
    for i,key in enumerate(want):
        while (j:=s.order().index(key))>i:
            rotate(j-1)
            full()
            a,b,c=s.order()[:3]
            hit(spare)
            hit(b,C)
            hit(a)
            spare=c
            rotate(-3-(j-1))
    assert s.order()==want
    full()
    hit(D)
    hits=[h]*(u+1)+list(range(h,C))+[C]
    for key,n in zip(s.order(),hits):
        hit(key,n)
    for i in range(rounds):
        e,x,p,D,Y=parts()
        assert list(s.q)==list(zip([Y]+e+x+[D],hits))
        assert all(v==C for k,v in l.q)
        z,=set(range(M+1))-set(l.order())
        for r in (s,l):
            r.misses=r.ticks=0
        hit(z)
        for k in e:
            hit(k,d)
        for a,b in zip(x,p):
            hit(a)
            hit(b)
        hit(D,h)
        for k in e:
            hit(k,h)
        assert (s.misses,l.misses)==(d,M)
        assert (s.ticks,l.ticks)==(m*C+d+u,(C+1)*M)
    return True


if __name__=="__main__":
    count=0
    for m in range(3,14):
        for d in range(2,m):
            for cap in sorted({d,d+1,d+3,2*d}):
                run(m,d,cap)
                count+=1
    print("Exact saturated comparisons from empty",count,"parameter tuples")
