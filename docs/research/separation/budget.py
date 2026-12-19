"""Certified interval for the maximum large miss count at j small misses."""
from argparse import ArgumentParser


def budget(m: int, M: int, j: int) -> tuple[int, int]:
    if not 1 <= m < M or j < 0:
        raise ValueError("require 1 <= m < M and j >= 0")
    a = m-1
    d = M-a
    if j <= M or m == 1:
        return j, j
    if m == 2:
        return (j+(j-2)//d,)*2
    if j == M+1:
        return (j+min(a, M-m),)*2
    if j == M+2:
        return (j+a-int(M == m+1),)*2
    q, e = divmod(j-m, d)
    if d < 3*a:
        if M>=2*a and (M-2*a)**2>=3*a*a:
            return j+q*a, j+a*(j-m)//d
        upper = j+2*q*a
        if m>=5:
            upper = min(upper, (2*M-d-1)*j//d)
        return j, upper
    x = d-e
    v = min(x, (x+d-3*a+1)//2)
    low = j+q*a
    return low, low+max(0, a-v)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for name in ('m','M','j'):
        parser.add_argument(name, type=int)
    args = parser.parse_args()
    lo,hi = budget(args.m, args.M, args.j)
    print(f'F({args.j}) = {lo}' if lo == hi else f'{lo} <= F({args.j}) <= {hi}')
