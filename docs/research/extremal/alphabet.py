"""Worst amplification of clear CLOCK on at most N page names."""
import argparse
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from exact import exact, matrix, reset, karp
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "estimate"))
from clock_estimate import adjacent_lower


def candidates(N):
    if N < 1:
        raise ValueError("require N >= 1")
    if N <= 3:
        return [(1, 2)]
    return [(N-2,N-1)]


def graph(N):
    """Exact finite formula, including prefixes and terminal hits. Very expensive."""
    if N < 1:
        raise ValueError("require N >= 1")
    if N <= 3:
        return Fraction(1)
    m,M = candidates(N)[0]
    T,f = matrix(m,M,names=N)
    return karp(reset(T,f,m))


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
    return adjacent_lower(n), Fraction(2*n-1,2)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("N",type=int)
    cli.add_argument("--enumerate",action="store_true",
                     help="force full graph enumeration even for known pairs (tiny N only)")
    opts = cli.parse_args()
    if opts.N < 1:
        cli.error("require N >= 1")
    N = opts.N
    if N >= 4:
        print("Unique worst pair", *candidates(N))
    if opts.enumerate:
        print(f"E({N}) = {graph(N)}")
    else:
        lo,hi = bounds(N)
        print(f"E({N}) = {lo}" if lo==hi else f"{lo} <= E({N}) < {hi}")
