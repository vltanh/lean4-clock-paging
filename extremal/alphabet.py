"""Worst amplification of clear CLOCK on at most N page names."""
import argparse
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from exact import exact, matrix, reset, karp


def candidates(N):
    if N < 1:
        raise ValueError("require N >= 1")
    if N <= 3:
        return [(1, 2)]
    n = N-2
    if n <= 10 or n in (13,17) or n % 2 == 0 or n % 3 == 0 or n % 4 == 3:
        return [(n,n+1)]
    return [(n,n+1),(n-1,n)]


def graph(N):
    """Exact finite formula, including prefixes and terminal hits. Very expensive."""
    if N < 1:
        raise ValueError("require N >= 1")
    if N <= 3:
        return Fraction(1)
    def solve(m,M):
        T, f = matrix(m, M, names=N)
        return karp(reset(T, f, m))
    return max(solve(m,M) for m,M in candidates(N))


def bounds(N):
    """Return equal endpoints for an exact result. Otherwise the upper bound is strict."""
    pairs = candidates(N)
    n = N-2
    if N == 11:
        # A twelfth name raises A(9,10) to 31/4.
        return Fraction(123,16), Fraction(123,16)
    if N <= 12:
        answer, _ = exact(*pairs[0])
        return answer, answer
    if n % 2 == 0:
        lower = Fraction(n-1)
    elif len(pairs) == 1:
        lower = Fraction(2*n-3,2)
    else:
        lower = Fraction(n-2)
    return lower, Fraction(2*n-1,2)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("N",type=int)
    cli.add_argument("--enumerate",action="store_true",
                     help="force full graph enumeration even for known pairs (tiny N only)")
    opts = cli.parse_args()
    if opts.N < 1:
        cli.error("require N >= 1")
    N = opts.N
    print("Candidate pairs", *candidates(N))
    if opts.enumerate:
        print(f"E({N}) = {graph(N)}")
    else:
        lo,hi = bounds(N)
        print(f"E({N}) = {lo}" if lo==hi else f"{lo} <= E({N}) < {hi}")
