"""Exact finite CLOCK-0 formulas. Python 3.10+, only the standard library.
Run 'python3 formula.py 3 4 --budget 100'. Use small parameters here.
"""
from collections import deque
from fractions import Fraction
from functools import lru_cache
import argparse

def advance(queue, x):
    # Each slot is (page, flag). None denotes a still unused slot.
    for j,(p,flag) in enumerate(queue):
        if p==x:
            return queue[:j]+((p,True),)+queue[j+1:],0
    q=deque(queue)
    while q[0][1]:
        p,_=q.popleft()
        q.append((p,False))
    q.popleft()
    q.append((x,False))
    return tuple(q),1

def canonical(a,b):
    # Small pages are numbered first, then private pages in large-hand order.
    names={p:i for i,(p,_) in enumerate(a)}
    def rename(q):
        return tuple((None if p is None else names.setdefault(p,len(names)),t)
                     for p,t in q)
    return rename(a),rename(b)

def edges(s, names=None):
    a,b=s
    fresh=1+max(p for p,t in a+b if p is not None)
    # An outside request is possible exactly when the union has a spare name.
    for x in range(fresh+int(names is None or fresh < names)):
        aa,c=advance(a,x)
        bb,d=advance(b,x)
        v=canonical(aa,bb)
        if not c and not d and v==s: continue
        yield v,c,d

def matrix(m,M, names=None):
    assert 1<=m<M and (names is None or names > M)
    a=tuple((i,False) for i in range(m))
    src=(a,((None,False),)*(M-m)+a)
    states=[src]
    ids={src:0}
    T=[]
    end=[]
    @lru_cache(None)
    def close(u):
        # Return terminal reward, best transitions ending on the next small miss,
        # and the length of a longest non-idling run of small hits.
        row={}
        suffix=hops=0
        for v,c,d in edges(u, names):
            if c:
                if v not in ids:
                    ids[v]=len(states)
                    states.append(v)
                i=ids[v]
                row[i]=max(d,row.get(i,-1))
            else:
                f,t,l=close(v)
                suffix=max(suffix,d+f)
                hops=max(hops,l+1)
                for i,r in t.items():
                    row[i]=max(row.get(i,-1),r+d)
        return suffix,row,hops
    for s in states:
        g,row,h=close(s)
        assert g<=2*m-2 and h<=6*m
        assert row and max(row.values())<=2*m-1
        end.append(g)
        T.append(row)
    close.cache_clear()
    return T,end

def reset(T,end,m):
    # One unit of small cost per edge, including each of m startup charges.
    R=[r.copy() for r in T]
    n=len(T)
    for i,r in enumerate(R):
        j=n if m>1 else 0
        r[j]=max(r.get(j,-1),end[i]+1)
    for j in range(m-1):
        R.append({0 if j==m-2 else n+j+1:1})
    return R

def product(T,f):
    return [max(w+f[j] for j,w in row.items()) for row in T]

def finite(T,end,m,j):
    if j<m:return j
    for _ in range(j-m): end=product(T,end)
    return m+end[0]

def karp(R):
    # Karp on the reversed reset graph (strongly connected).
    n=len(R)
    def iterate(f):
        return [max((w+f[j] for j,w in r.items() if f[j]!=None),default=None)
                for r in R]
    initial=[0]+[None]*(n-1)
    g=initial
    for _ in range(n): g=iterate(g)
    f=initial
    best=[None]*n
    for k in range(n):
        for i,b in enumerate(g):
            if b==None or f[i]==None: continue
            num=b-f[i]
            if best[i] is None or num*best[i][1]<best[i][0]*(n-k):
                best[i]=(num,n-k)
        f=iterate(f)
    return max(Fraction(*r) for r in best if r is not None)

def trace_ratio(R):
    # Literal finite trace formula. Useful as an independent check on small R.
    n=len(R)
    best=Fraction(0)
    for i in range(n):
        v={i:0}
        for k in range(1,n+1):
            a={}
            for t,x in v.items():
                for j,w in R[t].items():a[j]=max(a.get(j,-1),x+w)
            v=a
            if i in v:best=max(best,Fraction(v[i],k))
    return best

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('m',type=int)
    p.add_argument('M',type=int)
    p.add_argument('--budget',type=int,default=20)
    p.add_argument('--trace',action='store_true')
    a=p.parse_args()
    m,M=a.m,a.M
    if not 1<=m<M or a.budget<0:p.error('need 1 <= m < M and budget >= 0')
    T,end=matrix(m,M)
    print('states',len(T),'transfer entries',sum(map(len,T)),flush=True)
    print('j',a.budget,'max large misses',finite(T,end,m,a.budget),flush=True)
    R=reset(T,end,m)
    ans=karp(R)
    print('A',ans,flush=True)
    if a.trace:
        assert trace_ratio(R)==ans
        print('trace verified')
if __name__=='__main__':main()
