"""Deterministic checks. Run python3 verify.py with a C compiler on PATH."""
from clocks import *
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run


def graph(m,M,b,C,jmax):
    # Store the CLOCK queue starting at the hand. Each occupied slot carries
    # (is also in the comparator, counter), with vacant slots marked (-1,0).
    # The comparator has no recency constraints. Its occupied count is known
    # from the miss budget, so the private names can be reconstructed up to
    # renaming. Iterate every request class and every possible victim.
    states={((-1,0),)*M:0}
    visited=0
    for j in range(jmax+1):
        pending=list(states)
        nxt={}
        for q in pending:
            common=sum(a==1 for a,t in q)
            extras=min(j,m)-common
            # x=M denotes a page private to the comparator. M+1 is new.
            for x in range(M+2):
                if x<M and q[x][0]<0 or x==M and not extras:
                    continue
                paid=(x==M+1 or x<M and q[x][0]==0)
                if paid and j==jmax:
                    continue
                victims=[M]
                if paid and j>=m:
                    victims=[i for i,(a,t) in enumerate(q) if a==1]
                    if extras:
                        victims.append(M)
                for victim in victims:
                    r=list(q)
                    if victim<M:
                        r[victim]=(0,r[victim][1])
                    if x>=M:
                        while r[0][1]:
                            a,t=r.pop(0)
                            r.append((a,t-1))
                        r=r[1:]+[(1,b)]
                    else:
                        r[x]=(1,min(C,r[x][1]+1))
                    r=tuple(r)
                    out=nxt if paid else states
                    reward=states[q]+int(x>=M)
                    if out.get(r,-1)<reward:
                        out[r]=reward
                        if not paid:
                            pending.append(r)
        visited+=len(states)
        assert max(states.values())==envelope(m,M,b,C,j),(m,M,b,C,j)
        states=nxt
    return visited


def main():
    count=0
    for M in range(1,12):
        for m in range(1,M+1):
            for C in range(6):
                for b in range(C+1):
                    for j in range(m+4*(M-m+1)+1):
                        w=list(extremal(m,M,b,C,j))
                        assert offline(w,m)==j
                        assert replay(w,M,b,C)==envelope(m,M,b,C,j)
                        assert len(set(w))<=M+1
                        count+=1
    print(count,"finite witnesses checked using farthest-in-future replay",flush=True)
    witnessed=0
    for C in range(1,7):
        for b in range(C+1):
            for M in range(3,34):
                for m in range(2+int(b==C),M):
                    w=first_anomaly(m,M,b,C)
                    k=M+1+int(b==C)
                    assert replay(w,m,b,C)==k
                    assert replay(w,M,b,C)==k+1
                    assert len(set(w))==M+1
                    witnessed+=1
    print(witnessed,"first-anomaly witnesses checked through M=33 and C=6",flush=True)
    jobs=[]
    counts=[]
    def test(m,M,w):
        jobs.append(f"{m} {M} {len(w)} "+' '.join(map(str,w))+'\n')
        counts.append((replay(w,m),replay(w,M)))
        return counts[-1]
    pairs=0
    for M in range(3,34):
        for m in range(2,M):
            d=M-m+1
            r=m if m<=d else m-m%d
            assert test(m,M,first_anomaly(m,M))==(M+1,M+2)
            p,w=construction(m,M,3*m)
            a,b=test(m,M,p)
            x,y=test(m,M,p+w)
            assert (x-a,y-b)==(3*m*d,3*m*(d+r-1))
            pairs+=1
    print(pairs,"same-policy pairs checked through M=33, with 3m rounds each",flush=True)
    for m,M,t in [(2,100,1),(8,9,100),(32,33,2000),(64,65,3000)]:
        if t==1:
            w=first_anomaly(m,M)
            print("cold",m,M,"requests",len(w),"misses",test(m,M,w))
        else:
            p,w=construction(m,M,t)
            a,b=test(m,M,p)
            x,y=test(m,M,p+w)
            print("cold",m,M,"rounds",t,"prefix length",len(p),"misses",a,b,
                  "suffix length",len(w),"misses",x-a,y-b,"total misses",x,y)
    for j in (6,8,10):
        w=list(extremal(2,2,0,1,j))
        u,v=test(2,2,w)
        print("two slots, calls",len(w),"OPT",offline(w,2),"CLOCK-0",u,
              "CLOCK-1",replay(w,2,1,1))
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'ring'
        run(['cc','-std=c11','-Wall','-Wextra','-Werror','-O2','replay.c','-o',exe],check=True)
        out=run([exe],input=''.join(jobs),text=True,capture_output=True,check=True)
        assert [tuple(map(int,line.split())) for line in out.stdout.splitlines()]==counts
    print(len(jobs),"independent C circular-list replays agree",flush=True)
    count=nodes=0
    for C in range(4):
        for b in range(C+1):
            for M in range(1,5):
                for m in range(1,M+1):
                    nodes+=graph(m,M,b,C,10)
                    count+=11
    print(count,"finite maxima checked by exhaustive dynamic programming,",nodes,"state-budget pairs")


if __name__=='__main__':
    if not __debug__:
        raise SystemExit("Use python3 without -O.")
    main()
