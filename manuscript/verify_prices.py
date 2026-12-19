"""Upper certificate for the entire price envelope at m=2, M=3.
Elements of Z[sqrt(11)] are represented by the pair (a,b) for a+b*sqrt(11).
"""
from prices import build, step

def add(p, q):
    return p[0]+q[0], p[1]+q[1]

def scale(k, p):
    return k*p[0], k*p[1]

def mul(p, q):
    a, b = p
    c, d = q
    return a*c+11*b*d, a*d+b*c

def positive(x):
    a, b = x
    if a >= 0 and b >= 0:
        return a+b > 0
    if a <= 0 and b <= 0:
        return False
    return a*a > 11*b*b if a > 0 else a*a < 11*b*b

zero, one, r = (0, 0), (1, 0), (3, 1)
def first(h, sm, lg, x, y):
    # Symmetric polarization, without dividing by two
    def part(t, z):
        return mul(z if h else one,
                   add(scale(lg, add(one, t)), scale(-sm, add(one, scale(2, t)))))
    return add(part(x, y), part(y, x))

def second(h, sm, lg, mode):
    if mode == "value":
        return mul(r if h else one, add(scale(5*lg, one),
                                         scale(-sm, add((3, 0), r))))
    if mode == "derivative":
        return add((5*h*lg, 0), scale(-sm, add((3, 0), scale(2, r)) if h else one))
    assert mode == "quadratic"
    return -h*sm, 0

def certify(g, cost):
    rows = [[(w, cost(h, sm, lg)) for w,h,sm,lg in row] for row in g]
    v = [zero]*len(g)
    for count in range(1, len(g)+1):
        changed = False
        for u, row in enumerate(rows):
            for w, c in row:
                z = add(v[w], c)
                if positive(add(z, scale(-1,v[u]))):
                    v[u] = z
                    changed = True
        if not changed:
            break
    assert not changed and v[0] == zero
    for u, row in enumerate(rows):
        assert not positive(scale(-1,v[u]))
        for w, cost in row:
            assert not positive(add(add(v[w], cost), scale(-1,v[u])))
    return count

def lower():
    s = l = ()
    for name in "aaXXYb":
        s, _ = step(s, name, 2, 0, 1)
        l, _ = step(l, name, 3, 0, 1)
    start = s, l
    a,b,x,y,z = "abXYZ"
    for i in range(6):
        assert s == ((y,0),(b,0)) and l == ((a,0),(x,0),(b,0))
        counts = [0]*4
        for name in (b,y,y,z,a):
            s, sm = step(s, name, 2, 0, 1)
            l, lg = step(l, name, 3, 0, 1)
            high = int(name.isupper())
            counts[high] += lg
            counts[2+high] += sm
        assert counts == [1,2,1,1]
        a,b,x,y,z = b,a,y,z,x
    assert (s,l) == start
    s = l = ()
    for name in "zxyxw":
        s, _ = step(s, name, 2, 0, 1)
        l, _ = step(l, name, 3, 0, 1)
    for _ in range(6):
        counts = [0]*4
        for name in "xyxwxzxyxw":
            s, sm = step(s, name, 2, 0, 1)
            l, lg = step(l, name, 3, 0, 1)
            high = int(name == 'x')
            counts[high] += lg
            counts[2+high] += sm
        assert counts == [3,1,5,0]

if __name__ == "__main__":
    lower()
    g = build(2,3,0,1)
    assert (len(g), sum(map(len,g))) == (877,3844)
    passes = [certify(g,lambda *e:first(*e,x,y)) for x,y in [(one,one),(one,r),(r,r)]]
    passes += [certify(g,lambda *e:second(*e,m)) for m in ("value","derivative","quadratic")]
    print("All real price ceilings checked at (2,3), 877 vertices, 3844 edges, passes", passes)
