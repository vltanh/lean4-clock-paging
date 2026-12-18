"""Recompute paired comparisons from the included CSV files, without raw traces."""
import pandas as pd
from pathlib import Path
from statistics import median
from itertools import product
out=Path('results')
arc=['OLTP','P2','P3','P6','P7','P9','P12']
f=pd.read_csv(out/'pages.csv')
v=pd.read_csv(out/'verified_linux.txt',sep=' ',names=['trace','pct','n','miss','ticks'])
assert f[f.policy=='clear'].merge(v,on=['trace','pct','n','miss','ticks']).shape[0]==48
f=f[f.trace.isin(arc)]
t=f.pivot(index=['trace','pct'],columns='policy')
assert (t.miss.min(axis=1)==t.miss.MIN).all()
assert (t['max'].marked==t.K.marked+1).all()
m=pd.read_csv(out/'metadata.csv')
m['probes']=m.prefetch+m.demand+m.checks
m['absent_rate']=m.absent/m.leaves
m['skip_rate']=m.skipped/m.ios
assert (m.pf_load+m.dem_load==m.loads).all()
assert (m[m['mode']==2].extra<=m[m['mode']==2].leaf_verified).all()
d=m[m.trace.isin(arc[1:])].set_index(['trace','K']).sort_index()
def g(width=64,gate=0,b=0,promote=1,late=0,mode=0):
    return d[(d.width==width)&(d.gate==gate)&(d.b==b)&(d.promote==promote)&(d.late==late)&(d['mode']==mode)]

def changes(a,b,label,col):
    diff=100*(a/b-1)
    return dict(test=label,metric=col,pairs=len(diff),reduced=int((a<b).sum()),tied=int((a==b).sum()),increased=int((a>b).sum()),min_pct=diff.min(),median_pct=diff.median(),max_pct=diff.max())

def main():
    print('Primary demand references',int(t.n['clear'].sum()/6))
    print('Metadata input rows',int(g().ios.sum()/4))
    summary=[]
    for x,y in [('marked','clear'),('cap5','marked'),('cap5','clear'),('cap2','cap5')]:
        for z in ['miss','ticks','p99','last80miss']:
            summary.append(changes(t[z][x],t[z][y],x+' vs '+y,z))
    u=pd.DataFrame({'clear_misses':t.miss.clear,'marked_misses':t.miss.marked,
                   'clear_ticks':t.ticks.clear,'marked_ticks':t.ticks.marked})
    u['pct_more_misses']=100*(u.marked_misses/u.clear_misses-1)
    u['pct_more_ticks']=100*(u.marked_ticks/u.clear_ticks-1)
    u['inspection_costs_per_miss_at_tie']=((u.marked_ticks-u.clear_ticks)/(u.clear_misses-u.marked_misses)).where(u.clear_misses>u.marked_misses)
    u.to_csv(out/'admission.csv',float_format='%.6f')
    n=pd.read_csv(out/'native.csv').pivot(index=['trace','pct'],columns='b')
    for z in ['miss','ticks']:summary.append(changes(n[z][1],n[z][0],'native marked vs clear',z))
    s=pd.read_csv(out/'sizes.csv')
    s=s[s.trace.isin(arc)].copy()
    s['offset']=s.K-s.base
    for b,r in s.groupby('b'):
        r=r.pivot(index=['trace','base'],columns='offset').miss
        summary.append(changes(r[1],r[0],f'add one b={b}','miss'))
        summary.append(changes(pd.Series([row[k] for (_,k),row in r.iterrows()],index=r.index),r[0],f'double b={b}','miss'))
    for l in (0,1):
        def h(*args,**opts):return g(*args,late=l,**opts)
        for desc,a,b in [('64 gate',h(64,1),h()),('1 gate',h(1,1),h(1)),
                         ('64 mark',h(b=1),h()),('64 no prefetch promotion',h(promote=0),h()),
                         ('gated 1 vs 64',h(1,1),h(64,1)),('budget vs gated 1',h(64,1,mode=2),h(1,1)),
                         ('budget vs forward',h(64,1,mode=2),h(64,1,mode=1))]:
            for z in ['probes','loads','absent']:
                summary.append(changes(a[z],b[z],desc+f' late={l}',z))
    table=pd.DataFrame(summary)
    table.to_csv(out/'comparisons.csv',index=False,float_format='%.6f')
    print(table.to_string(index=False,float_format=lambda x:f'{x:.3f}'))
    print('Median gate skip fraction',g(64,1).skip_rate.median())
    print('Largest leaf absence rate increase in points',100*(g(64,1).absent_rate-g().absent_rate).max())
    print('Cap 5 minus clear break-even, median among savings',((t.ticks.cap5-t.ticks.clear)/(t.miss.clear-t.miss.cap5)).where(t.miss.cap5<t.miss.clear).median())

if __name__=='__main__':main()
