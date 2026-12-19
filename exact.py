"""Exact amplification of clear-insertion CLOCK. The graph fallback can be very large."""
import argparse
from fractions import Fraction
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'finite'))
from evaluate import read, ratio
from formula import matrix, reset, karp


def exact(m: int, M: int, *, lookup=True) -> tuple[Fraction, str]:
    """Return (supremum, proof method). Only the final branch builds a graph."""
    if not 1 <= m < M:
        raise ValueError('require 1 <= m < M')
    if m <= 2:
        return Fraction(M, M-m+1), 'one- or two-slot theorem'
    a = m-1
    if M >= 2*a and (M-2*a)**2 >= 3*a*a:
        return Fraction(M, M-m+1), 'large-gap theorem'
    if (m, M) == (5, 6):
        return Fraction(9, 2), 'adjacent hand theorem'
    if lookup:
        adjacent = {7: Fraction(47,8), 8: Fraction(7),
                    9: Fraction(31,4), 10: Fraction(9)}
        if M == m+1 and m in adjacent:
            return adjacent[m], 'positive-prefix upper certificate and cold cycle'
        rows = dict(read(ROOT / 'finite' / 'evidence' / 'periods.txt'))
        if (m, M) in rows:
            return ratio(m, rows[m, M]), 'precomputed vector recurrence'
    T, f = matrix(m, M)
    return karp(reset(T, f, m)), 'exact cycle mean on the reset graph'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('m', type=int)
    parser.add_argument('M', type=int)
    parser.add_argument('--no-table', action='store_true',
                        help='bypass the precomputed table, retaining theorem shortcuts')
    opts = parser.parse_args()
    if not 1 <= opts.m < opts.M:
        parser.error('require 1 <= m < M')
    result, method = exact(opts.m, opts.M, lookup=not opts.no_table)
    print(f'A({opts.m},{opts.M}) = {result} ({method})')
