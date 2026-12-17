"""Merge three rotated replays, check evidence and summarize paired comparisons."""
from pathlib import Path
from statistics import median
import sys
import csv

here=Path(__file__).resolve().parent
def read(p):
    with open(p) as f:
        rows=list(csv.DictReader(f))
    ret={}
    for line in rows:
        r={k:v if k in ('policy','trace') else int(v) for k,v in line.items()}
        key=(r['trace'],r['k'],r['policy'],r['E'])
        assert key not in ret
        ret[key]=r
    return ret

def verify(t):
    sources=read_dir()
    sizes=(4096,4097,16384)
    names={k[0] for k in sources}
    assert len(names)==7 and len(t)==210
    assert sum(t[x,4096,'clock0',0]['n'] for x in names)==12101637
    for x in names:
        for r in ['clock0','lru','scan','packed','first','lazy']:
            for e in ([0] if r in ('lru','clock0') else [256,4096]):
                prev=None
                for k in sizes:
                    u=t[x,k,r,e]
                    n=u['n']
                    assert n==int(sources[x,k,'clock0',0]['requests'])
                    assert 0<u['misses']<=n and u['overflow']==0
                    assert prev is None or u['misses']<=prev
                    prev=u['misses']
                    b=(n-1)//e if e else 0
                    assert u['pulses']==b and u['total_ns']>=u['sweep_ns']
                    if r=='clock0':
                        assert u['misses']==int(sources[x,k,'clock0',0]['misses'])
                    if r=='scan' and e==4096:
                        assert u['misses']==int(sources[x,k,'relink',4096]['misses'])
                    if r=='packed':
                        for col in ['misses','probes','overflow','marked']:
                            assert u[col]==t[x,k,'scan',e][col]
                        assert u['entries']<=4*u['marked']
                        assert u['words']<=2*b*((k+63)//64) and u['radix']<=4*u['marked']
                    if r in ('first','lazy'):
                        for col in ('misses','probes','moves'):
                            assert u[col]==t[x,k,'first',e][col]
                        assert u['probes']<=u['misses']
                        assert u['words']==b*(1 if r=='lazy' else (k+63)//64)
                        assert u['moves']<=t[x,k,'lru',0]['moves']
    return t

def read_dir():
    with open(here.parent/'directory.csv') as f:
        return {(u['trace'],int(u['k']),u['policy'],int(u['period'])):u for u in csv.DictReader(f)}

def combine(p):
    a,b,c=[verify(read(p/f'{r}.csv')) for r in range(3)]
    writer=csv.DictWriter(sys.stdout,fieldnames=list(next(iter(a.values()))),lineterminator='\n')
    writer.writeheader()
    for key,x in a.items():
        row=x.copy()
        for col in x:
            vals=x[col],b[key][col],c[key][col]
            if col.endswith('_ns'):row[col]=median(vals)
            else:assert len(set(vals))==1
        writer.writerow(row)

def report(t):
    print('policy E misses excess_pct time/clock time/scan pulse/scan median_p99_us hit_moves words entries')
    for r,e in [('clock0',0),('lru',0)]+[(r,e) for e in [256,4096] for r in ['scan','packed','first','lazy']]:
        a=[v for (x,k,p,b),v in t.items() if p==r and b==e]
        def comp(p,b,field):
            return median(v[field]/t[v['trace'],v['k'],p,b][field] for v in a)
        def total(f):return sum(v[f] for v in a)
        ref=sum(t[v['trace'],v['k'],'clock0',0]['misses'] for v in a)
        print(r,e,total('misses'),'%.3f'%(100*(total('misses')/ref-1)),
              '%.3f'%comp('clock0',0,'total_ns'),
              '%.3f'%comp('scan',e,'total_ns') if e else '-',
              '%.5f'%comp('scan',e,'sweep_ns') if e else '-',
              '%.3f'%(median(v['p99_ns'] for v in a)/1000),total('moves') if r not in ('packed','scan') else '-',
              total('words'),total('entries'))
    for e in (256,4096):
        for k in (4096,4097,16384):
            a=[v for (x,z,p,b),v in t.items() if p=='packed' and b==e and k==z]
            print('packed',e,k,'medians sweep/scan, total/scan, p99/scan',
                *[round(comp('scan',e,f),4) for f in ['sweep_ns','total_ns','p99_ns']])

if __name__=='__main__':
    if not __debug__:raise SystemExit('Use assertions')
    if len(sys.argv)>1:combine(Path(sys.argv[1]))
    else:report(verify(read(here/'results.csv')))
