"""Executable examples and small finite checks, independent of the C++ policy code."""
from pathlib import Path
from statistics import median
import csv
import sys
import subprocess
import tempfile

here = Path(__file__).resolve().parent
base = here.parent/'monotone'/'maintenance'
def clock(word,k):
    items,flags=[],[]
    misses=0
    for x in word:
        if x in items:
            flags[items.index(x)]=1
        else:
            misses+=1
            if len(items)==k:
                while flags[0]:
                    items.append(items.pop(0))
                    flags.pop(0)
                    flags.append(0)
                items.pop(0)
                flags.pop(0)
            items.append(x)
            flags.append(0)
    return misses,items,flags

def examples():
    prefix=list(map(int,'0011223445053064112233040'))
    a,A,ba=clock(prefix,5)
    b,B,bb=clock(prefix,6)
    assert (a,b,ba,bb)==(11,8,[1]*5,[0,0,0,0,1,1])
    assert B[1:]==A[2:]+A[:2]
    z,=set(range(7))-set(B)
    step=[z,*B[:4],z,*B[:3],B[1],B[2]]
    # Z, P, C, D, E, Z, P, C, D, C, D
    x,X,bx=clock(prefix+step,5)
    y,Y,by=clock(prefix+step,6)
    assert (x-a,y-b,bx,by)==(2,9,ba,bb)
    assert X==A[2:]+[z,B[0]] and Y==[A[1],A[-1],z,B[0],A[2],A[3]]
    print('5- and 6-frame prefix and recurrence passed')
    for k in range(3,33):
        for e in (2,3,8,21):
            for z in range(k):
                for x in range(k):
                    if x==z:continue
                    if x>z:
                        y=z
                        fresh=k-1
                    else:
                        y=next(j for j in range(k) if j!=z and j!=x)
                        fresh=k-2
                    warm=list(range(k))
                    warm+= [0]*(-k%e)
                    suffix=list(range(k,k+fresh))
                    early=warm+[x]+[z]*(e-1)+[y]*e+suffix
                    late=warm+[z]*e+[x]+[y]*(e-1)+suffix
                    def victim_test(w):
                        t={v:i//e for i,v in enumerate(w[:len(w)-fresh])}
                        # All pre-suffix names fit. Each fresh key has a later
                        # batch so it cannot leave before any original name.
                        return x in sorted(t,key=lambda v:(t[v],v))[fresh:]
                    assert not victim_test(early)
                    assert victim_test(late)
    print('Both probe continuations passed for every ordered pair through k=32')

def frontier():
    count=0
    for k in range(1,5):
        for e in range(1,7):
            for first in (False,True):
                a=max(0,min(k-1,e-(2 if first else 1)))
                b=min(k-1,(e-1)//2 if first else e-1)
                # Exhaust the finite transition graph over five fixed page IDs.
                start=((),(),(),0)
                work=[start]
                seen={start}
                while work:
                    res,recent,run,done=work.pop()
                    for x in range(5):
                        count+=1
                        r=list(res)
                        h=list(run)
                        if x not in r:
                            if len(r)==k:r.pop(0)
                            r.append(x)
                            h=[]
                        elif x not in h:
                            h.append(x)
                            if not first:h.sort()
                            r=[y for y in r if y not in h]+h
                        l=[x]+[y for y in recent if y!=x]
                        assert set(l[:k-a])<=set(r)<=set(l[:k+b])
                        d=(done+1)%e
                        fresh=(tuple(r),tuple(l),tuple(h) if d else (),d)
                        if fresh not in seen:
                            seen.add(fresh)
                            work.append(fresh)
    print(count,'refinement transitions over five page names')

def evidence():
    with tempfile.TemporaryDirectory() as tmp:
        for i in range(3):
            (Path(tmp)/f'{i}.csv').write_bytes((here/'evidence'/f'run{i}.csv').read_bytes())
        raw=subprocess.check_output([sys.executable,'-B',str(base/'report.py'),tmp])
        assert raw==(base/'results.csv').read_bytes()
    with (base/'results.csv').open() as f:
        t={(r['trace'],int(r['k']),r['policy'],int(r['E'])):r for r in csv.DictReader(f)}
    with (here/'evidence'/'decisions.csv').open() as f:
        r=list(csv.DictReader(f))
    assert len(r)==84 and len({(v['trace'],v['k'],v['E'],v['policy']) for v in r})==84
    for v in r:
        tr,k,p,e=v['trace'],int(v['k']),v['policy'],int(v['E'])
        assert p in ('packed','first') and e in (256,4096)
        q=t[tr,k,p,e]
        assert (v['misses'],v['n'])==(q['misses'],q['n'])
        assert int(v['extra'])-int(v['saved'])==int(q['misses'])-int(t[tr,k,'lru',0]['misses'])
        assert int(v['extra'])+int(v['saved'])<=int(v['band'])
    for e in (256,4096):
        for p in ('packed','first'):
            rows=[v for v in r if v['policy']==p and int(v['E'])==e]
            print(e,p,{j:sum(int(v[j]) for v in rows) for j in ('n','extra','saved','band')})
        for f in ('sweep_ns','total_ns'):
            rates=[int(v[f])/int(t[tr,k,'scan',e][f]) for (tr,k,p,n),v in t.items() if p=='packed' and n==e]
            print(e,f,'median',median(rates),'wins',sum(i<1 for i in rates))
    print('Raw timing reconstruction, LRU differences and band checks passed')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    examples()
    frontier()
    evidence()
