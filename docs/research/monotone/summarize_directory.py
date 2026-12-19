"""Check replays with a shared ordered directory, or combine three fresh runs."""
import csv
from pathlib import Path
from statistics import median
import sys
from summarize import read

def validate(rows):
    base={(r['trace'],int(r['k'])):r for r in read(Path(__file__).with_name('results.csv'))
          if r['policy']=='clock0'}
    tags=[('clock0',0),('ordered',4096),('ordered',16384),('relink',4096),('relink',16384)]
    index={(r['trace'],int(r['k']),r['policy'],int(r['period'])):r for r in rows}
    assert len(base)==42 and len(index)==len(rows)==len(base)*len(tags)
    for name in {a for a,k in base}:
        for label,period in tags:
            prev=None
            for k in sorted(k for a,k in base if a==name):
                r=index[name,k,label,period]
                n,m,s,b,o=[int(r[f]) for f in ['requests','misses','scan','reset','overflow']]
                assert n==int(base[name,k]['requests']) and 0<m<=n and 0<=o<=m
                if not period:
                    assert m==int(base[name,k]['misses']) and not o and not b
                else:
                    assert 0<=b<=k*((n-1)//period)
                    assert period>k or not o
                    assert prev is None or m<=prev
                    assert s<=m+(1 if label=='ordered' else 2)*n
                prev=m
    return index,tags

def combine(path):
    items=[read(path/f'{i}.csv') for i in (1,2,3)]
    for rows in items:validate(rows)
    out=csv.DictWriter(sys.stdout,fieldnames=list(items[0][0]),lineterminator='\n')
    out.writeheader()
    for a,b,c in zip(*items):
        times=[int(x.pop('ns')) for x in (a,b,c)]
        assert a==b==c
        out.writerow(dict(a,ns=median(times)))

def report(rows):
    index,tags=validate(rows)
    print('policy period total_misses vs_CLOCK0 wins ties losses median_time_ratio visits_per_request')
    for p,e in tags:
        r=[x for x in rows if x['policy']==p and int(x['period'])==e]
        ref=[index[x['trace'],int(x['k']),'clock0',0] for x in r]
        wins=sum(int(x['misses'])<int(y['misses']) for x,y in zip(r,ref))
        ties=sum(x['misses']==y['misses'] for x,y in zip(r,ref))
        misses=sum(int(x['misses']) for x in r)
        diff=100*(misses/sum(int(x['misses']) for x in ref)-1)
        ratio=median(int(x['ns'])/int(y['ns']) for x,y in zip(r,ref))
        work=sum(int(x['scan'])+int(x['reset']) for x in r)/sum(int(x['requests']) for x in r)
        print(p,e,misses,f'{diff:+.3f}%',wins,ties,len(r)-wins-ties,f'{ratio:.3f}',f'{work:.3f}')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Use assertions')
    if len(sys.argv)>1:combine(Path(sys.argv[1]))
    else:report(read(Path(__file__).with_name('directory.csv')))
