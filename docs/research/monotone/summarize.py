"""Check three runs or the recorded aggregate. Standard library only."""
from pathlib import Path
from statistics import median
import csv
import sys

def read(path):
    with open(path) as stream:
        return list(csv.DictReader(stream))

def key(r):
    return r['policy'],int(r['parameter'])

def verify(rows):
    profiles={('clock0',0),('clock1',0),('pairs',0),('rank',16384),('tier',16384),('two',16384),('three',16384),
              ('epoch',1024),('epoch',16384)}
    expected={r['trace']:int(r['n']) for r in read(Path(__file__).parent.parent/'practice'/'results'/'pages.csv') if r['trace']!='Cloud'}
    assert len(expected)==7 and sum(expected.values())==12101637
    sizes=[1024,2048,4096,4097,8192,16384]
    lookup={(r['trace'],int(r['k']),key(r)):r for r in rows}
    assert len(rows)==len(lookup)==len(expected)*len(sizes)*len(profiles)
    bounds={'rank':(2,3),'two':(2,4),'three':(3,5),'tier':(4,6)}
    for name,n in expected.items():
        for p in profiles:
            last=n
            for k in sizes:
                r=lookup[name,k,p]
                misses=int(r['misses'])
                assert int(r['requests'])==n and 0<misses<=n
                if not p[0].startswith('clock'):assert misses<=last
                last=misses
                if p[0] in bounds:
                    limit,moves=bounds[p[0]]
                    assert int(r['inspect'])<=limit*n
                    assert int(r['moves'])<=moves*n
    return lookup

def merge(folder):
    inputs=[read(folder/f'{i}.csv') for i in (1,2,3)]
    for rows in inputs:verify(rows)
    writer=csv.DictWriter(sys.stdout,fieldnames=list(inputs[0][0]),lineterminator='\n')
    writer.writeheader()
    for a,b,c in zip(*inputs):
        v=[int(x.pop('ns')) for x in (a,b,c)]
        assert a==b==c
        writer.writerow(dict(a,ns=median(v)))

def report(rows):
    index=verify(rows)
    print('policy parameter  total_misses  vs_CLOCK0  wins ties losses  median_time_ratio')
    for p in sorted({key(r) for r in rows}):
        x=[r for r in rows if key(r)==p]
        y=[index[r['trace'],int(r['k']),('clock0',0)] for r in x]
        wins=sum(int(i['misses'])<int(j['misses']) for i,j in zip(x,y))
        ties=sum(i['misses']==j['misses'] for i,j in zip(x,y))
        total=sum(int(i['misses']) for i in x)
        diff=100*(total/sum(int(i['misses']) for i in y)-1)
        ratio=median(int(i['ns'])/int(j['ns']) for i,j in zip(x,y))
        print(*p,total,f'{diff:+.3f}%',wins,ties,len(x)-wins-ties,f'{ratio:.3f}')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Use assertions')
    if len(sys.argv)>1:merge(Path(sys.argv[1]))
    else:report(read(Path(__file__).with_name('results.csv')))
