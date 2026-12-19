"""Check the ordinary determinant formula by integer substitution, using SymPy."""
from fractions import Fraction
from math import factorial
import sympy as sp
from formula import matrix,reset,karp
def determinant(m,M):
    T,f=matrix(m,M)
    R=reset(T,f,m)
    n=len(R)
    # Each determinant term contributes at most 2^n monomials of size one.
    # Hence the L1 norm of each coefficient polynomial is <= L.
    L=(1<<n)*factorial(n)
    base=4*L+1
    A=sp.zeros(n,n)
    for i,r in enumerate(R):
        for j,w in r.items(): A[i,j]=base**w
    # det(I-y A) has the same coefficients as charpoly, in reverse power order.
    coeffs=A.charpoly().all_coeffs()
    def degree(c):
        # Balanced base digits recover the signed coefficients without carry.
        c=int(c);d=-1
        while c:
            r=(c+base//2)%base-base//2
            assert abs(r)<=L
            c=(c-r)//base
            d+=1
        return d
    ds=[degree(c) for c in coeffs]
    best=max(Fraction(d,i) for i,d in enumerate(ds) if i and d>=0)
    assert best==karp(R)
    print('m',m,'M',M,'dimension',n,'A',best,'degrees (-1 for zero)',ds,flush=True)
if __name__=='__main__':
    for m,M in [(1,2),(1,3),(2,3)]:determinant(m,M)
