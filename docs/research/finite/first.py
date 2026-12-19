"""Attained finite value at exactly M+1 small misses, for every m<M."""
from formula import advance

def first(m,M):
    if not 1<=m<M:raise ValueError("require 1 <= m < M")
    d=M-m+1
    w=list(range(m))
    for i in range(d):
        if i<=max(0,d-m):
            w.extend(range(i,i+m))
        w.append(m+i)
    w.extend(range(max(m,d),M))
    return w

def replay(w,k):
    q=((None,False),)*k
    cost=0
    for x in w:
        q,t=advance(q,x)
        cost+=t
    return cost

if __name__=='__main__':
    count=0
    for M in range(2,66):
        for m in range(1,M):
            w=first(m,M)
            assert replay(w,m)==M+1
            assert replay(w,M)==M+1+min(m-1,M-m)
            count+=1
    print(count,"initial witnesses checked")

def second(m,M):
    if not 1<=m<M:raise ValueError("require 1 <= m < M")
    h=M-m
    if h>=m-1:return first(m,M)+[M+1]
    # Here labels start at 1, in the notation of the note.
    w=list(range(1,m+1))*2+[m+1]
    if h==1:
        w+=list(range(2,m))+[m+1,1]
        w+=[m+1]+list(range(2,m))+[1,M+1]
        w+=list(range(1,m))
    else:
        b=m-h+1
        w+=list(range(2,b))+list(range(m+2,M+1))
        w+=list(range(2,b))+[M+1]+list(range(m+1,M+1))
        w+=[M+2]+list(range(2,b))
    return w

if __name__=='__main__':
    count=0
    for M in range(2,66):
        for m in range(1,M):
            w=second(m,M)
            assert replay(w,m)==M+2
            assert replay(w,M)==M+2+m-1-int(m>=3 and M==m+1),(m,M)
            count+=1
    print(count,"second witnesses checked")
