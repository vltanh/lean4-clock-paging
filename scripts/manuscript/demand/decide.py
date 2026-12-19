"""A small trace study for any fixed capacity, using equal-size IDs."""
import argparse
from joint import run
from clocks import offline
from pathlib import Path
def compare(word,k,price):
    print('capacity',k,'calls',len(word),'distinct',len(set(word)),'optimal misses',offline(word,k))
    rows=[]
    for label,b,C in [('FIFO',0,0),('clear',0,1),('marked',1,1),('cap2',1,2),('cap5',1,5)]:
        m,t=run(word,k,b,C)
        cost=m*price+t if price is not None else None
        print(f'{label:>8}  misses={m:>10}  inspections={t:>12}', '' if cost is None else f'proxy={cost:g}')
        rows.append((m,t,label))
    for m,t,label in rows[2:]:
        dm=rows[1][0]-m
        dt=t-rows[1][1]
        if dm>0 and dt>0:
            print(f'{label} beats clear when a miss costs more than {dt/dm:.3f} inspections in the two-cost model.')
        elif dm<0 and dt<0:
            print(f'{label} beats clear when a miss costs less than {dt/dm:.3f} inspections in the two-cost model.')
        elif dm==0 and dt==0: print(f'{label} and clear tie.')
        else: print(f'Compared with {label}, clear is '+('dominated.' if dm>=0 and dt<=0 else 'no worse on either measure.'))
    print()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('file',help='One page ID per line, no header, in request order')
    p.add_argument('K',type=int,nargs='+')
    p.add_argument('--miss-price',type=float,help='incremental miss cost divided by inspection cost')
    a=p.parse_args()
    if min(a.K)<1 or (a.miss_price is not None and a.miss_price<=0):p.error('positive inputs required')
    word=[x.strip() for x in Path(a.file).read_text().splitlines() if x.strip()]
    if not word:p.error('empty trace')
    for k in a.K:compare(word,k,a.miss_price)
if __name__=='__main__':main()
