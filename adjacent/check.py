"""Replay the private-page accounting on real CLOCK traces. Run with assertions."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from random import Random
import sys

ROOT=Path(__file__).resolve().parents[1]
for directory in ('bounds','amplification','finite'):
    sys.path.insert(0,str(ROOT/directory))
from clocks import Clock, prepare
from amplify import build
from audit import decode, Ring
from witness import build as adjacent_word, plan


@dataclass
class Account:
    kind: str
    available: int
    used: Fraction = Fraction(0)

    def charge(self, amount=1):
        self.used+=amount
        assert self.used<=self.available, self


@dataclass
class Event:
    tick: int
    arrival: int
    cost: Account
    release: Account
    full: bool
    shared: dict
    private: int
    mark: Account | None = None


def audit(m,M,word,counts):
    assert (m>=5 and M>m) or (m>=3 and M==m+1)
    d=M-m+1
    small=Clock(m)
    big=list(range(-M,0))
    marks={}  # shared marked page -> its endpoint account, filled when known
    bits=set()
    events=[]
    ticks=large=passes=extra=0
    endpoints=[]
    inspections=[]
    arrivals={}

    def potential(x):
        return big.index(x)+1+(m-1)*(x in bits)

    def finish(x,account):
        if x in marks:
            saved=marks.pop(x)
            saved.available=account.available
            saved.kind=account.kind
            assert x in bits
            return saved
        return account

    for x in word:
        order=small.order()
        full=all(small.credits)
        if small.access(x):
            victim=next((v for v in order if v not in small.loc),None)
            price=2*M-d-(potential(victim) if victim in big else 0)
            arrivals.pop(victim,None)
            b=finish(victim,Account('birth',price))
            release=Account('loss',potential(x) if x in big else 0)
            # The old common marks that survive the small update.
            shared={p:marks[p] for p in big[:-3] if p in marks}
            events.append(Event(ticks,x,b,release,full,shared,sum(v not in order for v in big)))
            arrivals[x]=events[-1]
        if x in big:
            bits.add(x)
            if x not in marks:
                marks[x]=Account('pending',0)
                endpoints.append(marks[x])
                if arrivals[x].mark is None:arrivals[x].mark=marks[x]
            continue
        large+=1
        while True:
            n=sum(v not in small.loc for v in big)
            assert n>=d
            extra+=n-d
            inspections.append(Account("tick",n-d))
            ticks+=1
            p=big.pop(0)
            if p not in bits:
                big.append(x)
                break
            if p in small.loc:
                assert p in marks
                finish(p,Account('pass',d))
                passes+=1
            big.append(p)
            bits.remove(p)

    final=sum(potential(p) for p in big if p not in small.loc)
    initial=M*(M+1)//2
    S=len(events)
    paid=sum(e.cost.available+e.release.available for e in events)
    assert (2*M-d)*S-d*large==final-initial+paid+extra+d*passes
    assert d*large<=(2*M-d-1)*S
    for p,account in marks.items():
        assert account.kind=='pending' and p in bits and p in small.loc
        account.available=2+max(0,M-1-big.index(p)-m+1)
    assert sum(a.available-2 for a in marks.values())<=final-(d-1)*d//2

    prev_distribution=-2
    for i,e in enumerate(events):
        b=e.cost
        if i+2<S:assert events[i+2].tick-e.tick<=2*M
        if b.available:
            b.charge()
        elif e.release.available:
            e.release.charge()
        elif i==S-1:
            counts['last']+=1
        elif events[i-1].release.available:
            prev=events[i-1]
            if prev.release.available>=2:
                prev.release.charge()
                counts['loss']+=1
            else:
                # The mark created by a loss is recorded at this admission.
                prev.mark.charge()
                counts['head loss']+=1
        else:
            assert e.full
            nxt=events[i+1]
            delta=nxt.tick-e.tick
            if delta>M:
                account=events[i-1].mark
                assert account.kind=='pass'
                account.charge()
                counts['long']+=1
            elif nxt.cost.available>=2:
                nxt.cost.charge()
                counts['costly']+=1
            else:
                assert nxt.full and delta>=2
                account=e.mark
                if account.kind!='birth' or account.available>=3:
                    account.charge()
                    counts['direct']+=1
                elif d==2:
                    # The two private pages still in the ring in strict.md.
                    assert nxt.private == 1 and delta < M
                    if nxt.release.available:
                        assert nxt.release.available >= m
                        nxt.release.charge()
                        counts['first release']+=1
                    else:
                        later=events[i+2]
                        assert later.tick-nxt.tick<=2 and later.private==2
                        if later.release.available:
                            assert later.release.available>=3
                            later.release.charge()
                            counts['second release']+=1
                        elif later.cost.available==2*m:
                            later.cost.charge()
                            counts['absent']+=1
                        else:
                            tick=inspections[later.tick]
                            assert tick.available==1
                            tick.charge()
                            counts['extra tick']+=1
                    counts['early birth']+=1
                else:
                    assert len(nxt.shared)>=m-3
                    assert nxt.tick-prev_distribution>=2
                    prev_distribution=nxt.tick
                    for a in list(nxt.shared.values())[:m-3]:
                        a.charge(Fraction(1,m-3))
                    counts['distributed']+=1
    assert all(a.used<=a.available for a in endpoints)
    counts['traces']+=1
    return S,large


def cycle(m,M):
    lines=(ROOT/'finite'/'evidence'/f'ratio{m}{M}.txt').read_text().splitlines()
    path=list(map(int,lines[-3].split()[1:]))
    loop=list(map(int,lines[-2].split()[1:]))
    _,_,play,word=decode(path,m,M)
    return list(range(m))+word+play(loop*40)


def sample(m,M,rng):
    a,b=Clock(m),Clock(M)
    w=[]
    for _ in range(8*M):
        small=set(a.loc)
        big=set(b.loc)
        u=rng.random()
        if small-big and u<.51:
            x=rng.choice(sorted(small-big))
        elif small and u<.50:
            x=rng.choice(sorted(small))
        elif big-small and u<.69:
            x=rng.choice(sorted(big-small))
        else:
            x=len(w)
        w.append(x)
        a.access(x)
        b.access(x)
    return w


def main():
    if not __debug__:raise SystemExit('Use Python without -O')
    counts=Counter()
    for m in (5,6):
        audit(m,m+1,cycle(m,m+1),counts)
    for m in (5,9,11,15,30):
        for d in (2,3,4):
            if (m,d)!=(5,2) and m<3*(d+1):continue
            prefix,tail=build(m,m+d-1,8)
            audit(m,m+d-1,prefix+tail,counts)
    # Exercise each of the exceptional charging rules from an empty start.
    for branch,order,tail in [
        ('costly',[5,0,1,4,2,3],[6,5,6,0,1,4,4,5,0,1,7,14,15,16]),
        ('direct',[5,0,3,1,4,2],[6,5,6,0,3,3,4,5,0,7,4,6,5,0,7,8,6,5,0,9]),
        ('early birth',[5,0,3,1,4,2],[6,5,6,0,3,3,4,5,0,7,4,6,5,0,7,3,6,5,0,9]),
        ('long',None,[6,6,4,4,0,4,6,5,2,5,7,5,1,7,4,4,7,5,4,6,6,2,1,1,2,4,3,5,2,
                      2,0,5,5,0,5,0,7,4,1,1,0,7,5,4,11,5,12])]:
        prefix=prepare(list(range(5)),order) if order else []
        before=counts[branch]
        audit(5,6,prefix+tail,counts)
        assert counts[branch]>before
    rng=Random(171)
    for m in (3,4,5):
        for _ in range(1000):
            audit(m,m+1,sample(m,m+1,rng),counts)
    for _ in range(3000):
        m=rng.randrange(5,12)
        M=rng.randrange(m+1,3*m)
        audit(m,M,sample(m,M,rng),counts)
    for m in range(6,10001):
        p,q=next((p,q) for p in (2,3) for q in (m-1,m) if (q-p)%3==0)
        assert m+p-3-2*((q-p)//3)>2
    print('Accounting and progression checks',dict(counts))
    for n in range(6,1025,2):plan(n)
    for m in range(6,51):
        prefix,tail=adjacent_word(m,m)
        a,b=Ring(m),Ring(m+1)
        for x in prefix:a.use(x);b.use(x)
        u,v=a.miss,b.miss
        for x in tail:a.use(x);b.use(x)
        assert (a.miss-u,b.miss-v)==(2*m,2*m*(m-m%2-1))
    print('Cold witness replay for m = 6 through 50 and warm-up plans through 1024')


if __name__=='__main__':main()
