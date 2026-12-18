"""Construct witnesses for arbitrary bounded page counters."""
from construct import Clock
def envelope(m,M,b,C,j):
    if not (1<=m<=M and 0<=b<=C and j>=0):
        raise ValueError("require 1 <= m <= M, 0 <= b <= C and j >= 0")
    blocks = max(0,j-m)//(M-m+1)
    return j + (m-1)*(blocks*(C+1)//(b+1))


def extremal(m,M,b,C,j):
    """Stream a word attaining the finite envelope on page names 0,...,M."""
    expected = envelope(m,M,b,C,j)
    g = Clock(M,b,C)
    active = set()
    remaining = set(range(M+1))
    paid = 0
    while g.misses < expected:
        gap = active.difference(g.loc)
        if gap:
            assert len(gap)==1
            x = next(iter(gap))
        else:
            if paid >= j:
                raise AssertionError("construction exhausted its budget")
            if len(active)==m:
                last = g.pages[(g.hand-1)%M]
                assert last in active and g.credits[g.loc[last]]==b
                for _ in range(C-b):
                    g.access(last)
                    yield last
                active.remove(last)
            x = min(remaining)
            active.add(x)
            paid += 1
        remaining.remove(x)
        g.access(x)
        if len(g.loc)==M:
            # Exactly one name from the universe is absent after filling.
            remaining = set(range(M+1)).difference(g.loc)
        yield x
    assert paid==j and not active.difference(g.loc)


def first_anomaly(m,M,b=0,C=1):
    """Cold witness attaining the minimum number of small misses, C >= 1."""
    if not (1 <= m < M and 0 <= b <= C and C >= 1):
        raise ValueError("require 1 <= m < M, 0 <= b <= C, C >= 1")
    if m==1 or (m==2 and b==C):
        raise ValueError("anomaly impossible for these parameters")
    d=M-m+1
    out=list(range(m))
    if b==C:
        # Keep 1 through all small evictions, reload 0 just before M.
        for x in list(range(m,M))+[0,M]:
            out.extend([1]*C)
            out.append(x)
        out.extend([0,1])
    else:
        for i in range(d):
            if i<=max(0,d-m):
                out.extend(list(range(i,i+m))*C)
            out.append(m+i)
        out.append(max(m,d))
    return out
