"""Verify the simultaneous demand-miss and scan bound. Python >=3.9."""
from clocks import extremal, offline, envelope
from itertools import product

def ticks(m,M,C,j):
    if j<=M:return 0
    d=M-m+1
    q,e=divmod(j-m,d)
    return q*(C+1)*M-(d-1-e)

def run(word,M,b,C):
    # Queue in inspection order. Each full miss rotates the positive prefix.
    from collections import deque
    queue=deque()
    ctr={}
    g=t=0
    for x in word:
        if x in ctr:
            ctr[x]=min(C,ctr[x]+1)
        else:
            g+=1
            if len(queue)==M:
                while ctr[queue[0]]>0:
                    t+=1
                    ctr[queue[0]]-=1
                    queue.rotate(-1)
                t+=1
                del ctr[queue.popleft()]
            ctr[x]=b
            queue.append(x)
    return g,t

def graph(m,M,b,C,jmax):
    # State up to renaming. Track three independently maximized costs.
    # On an empty fill there is no charge for the slot.
    states={((-1,0),)*M:(0,0,0)}
    visited=0
    for j in range(jmax+1):
        pending=list(states)
        nxt={}
        for q in pending:
            extras=min(j,m)-sum(a==1 for a,t in q)
            # x=M denotes an OPT-only page. M+1 denotes a new name.
            for x in range(M+2):
                if x<M and q[x][0]<0 or x==M and not extras:
                    continue
                paid=(x==M+1 or x<M and q[x][0]==0)
                if paid and j==jmax:
                    continue
                victims=[M]
                if paid and j>=m:
                    victims=[i for i,(a,t) in enumerate(q) if a==1]
                    if extras:victims.append(M)
                for victim in victims:
                    r=list(q)
                    if victim<M:r[victim]=(0,r[victim][1])
                    h=s=0
                    if x>=M:
                        h=1
                        s=int(r[0][0]>=0)
                        while r[0][1]:
                            a,t=r.pop(0)
                            r.append((a,t-1))
                            s+=1
                        r=r[1:]+[(1,b)]
                    else:r[x]=(1,min(C,r[x][1]+1))
                    r=tuple(r)
                    out=nxt if paid else states
                    old=out.get(r,(-1,-1,-1))
                    u,v,w=states[q]
                    new=max(old[0],u+h),max(old[1],v+s),max(old[2],w+s+h)
                    if new!=old:
                        out[r]=new
                        if not paid:pending.append(r)
        visited+=len(states)
        G,T=envelope(m,M,b,C,j),ticks(m,M,C,j)
        actual=tuple(map(max,zip(*states.values())))
        assert actual==(G,T,G+T),(m,M,b,C,j,actual,G,T)
        states=nxt
    return visited

if __name__=='__main__':
    if not __debug__:raise SystemExit("Please use Python without -O")
    cases=0
    for M in range(1,12):
        for m in range(1,M+1):
            for C in range(6):
                for b in range(C+1):
                    for j in range(m+4*(M-m+1)+1):
                        w=list(extremal(m,M,b,C,j))
                        assert offline(w,m)==j
                        assert run(w,M,b,C)==(envelope(m,M,b,C,j),ticks(m,M,C,j)),(m,M,b,C,j)
                        cases+=1
    print(cases,'traces attain both bounds at the prescribed MIN cost',flush=True)
    visits=n=0
    for M in range(1,5):
        for m in range(1,M+1):
            for C in range(4):
                for b in range(C+1):
                    visits+=graph(m,M,b,C,10)
                    n+=11
    print(n,'parameter sets including j, exhaustive graph search checked max misses, max ticks and max sum')
    print(visits,'state and budget pairs')
