"""Check the printed formulas, the witness in the note, and the small-budget values."""
from pathlib import Path
from evaluate import read,excess,ratio,Fraction
from audit import decode,state
from first import first,second
from audit import Ring

here=Path(__file__).parent
data=dict(read(here/'evidence'/'periods.txt'))
assert len(data)==18
for (m,M),row in data.items():
    assert all(excess(row,k)==0 for k in range(M-m+1))
    assert excess(row,M+1-m)==min(m-1,M-m)
    assert excess(row,M+2-m)==m-1-int(m>=3 and M==m+1)
print(len(data),'pairs agree with both initial formulas')
for m,p,g,init,period in [
   (5,2,9,[0,0,1,3,4,8,9,13,14],[18,20]),
   (6,6,31,[0,0,1,4,5,10,12],[18,21,26,29,35,38])]:
    row=data[m,m+1]
    assert row[2:]==(p,g) and ratio(m,row)==Fraction(g,p)
    assert row[1]>=len(init)
    for k in range(row[1]+p+1):
        q,r=divmod(k-len(init),p)
        assert excess(row,k)==(init[k] if q<0 else period[r]+q*(g-p))
    assert excess(row,len(init)-1+p)!=init[-1]+g-p
    print('printed recurrence and threshold checked for',m,m+1)

s=(here/'note.in').read_text().split('**Preparation, 24 codes**')[1].split('After preparation')[0].strip().split('\n\n')
p,t=[list(map(int,s[i].split())) for i in (0,2)]
a,b,play,_=decode(p,6,7)
assert (len(p),len(t),a.miss,b.miss)==(24,38,15,12)
expected=((0,1,2,3,4,5,1,2,4,6,7,3,5),(0,)*8+(1,1,1,0,0))
assert state(a,b)==expected
play(t)
assert (a.miss,b.miss)==(21,43) and state(a,b)==expected
print('printed 6-to-7 witness checked, including one return')
for M in range(2,66):
    for m in range(1,M):
        for x,w,e in [(1,first(m,M),min(m-1,M-m)),(2,second(m,M),m-1-int(m>=3 and M==m+1))]:
            a,b=Ring(m),Ring(M)
            for z in w:a.use(z);b.use(z)
            assert (a.miss,b.miss)==(M+x,M+x+e)
print('2 x 2080 hand witnesses checked with the array-based simulator')
