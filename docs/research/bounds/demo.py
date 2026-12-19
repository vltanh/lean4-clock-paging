"""Print trace statistics or generate page numbers for a cache simulator."""
import argparse
from clocks import construction,first_anomaly,extremal,envelope,replay,offline
from fractions import Fraction

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=["first","rounds","opt"])
    p.add_argument("m",type=int)
    p.add_argument("M",type=int)
    p.add_argument("--b",type=int,default=0,help="initial credit, first and opt modes")
    p.add_argument("--cap",type=int,default=1,help="maximum credit, first and opt modes")
    p.add_argument("--budget",type=int,default=12,help="offline misses for opt mode")
    p.add_argument("--rounds",type=int,default=100,help="number of rounds for rounds mode")
    p.add_argument("--emit",action="store_true",help="output one page per line")
    a=p.parse_args()
    m,M=a.m,a.M
    if a.mode=='rounds' and (a.b,a.cap)!=(0,1):
        p.error("Repeated rounds use b=0 and cap=1.")
    if a.mode=='opt':
        g=extremal(m,M,a.b,a.cap,a.budget)
        if a.emit:
            for x in g:print(x)
            return
        w=list(g)
        paid=offline(w,m)
        actual=replay(w,M,a.b,a.cap)
        print("calls",len(w),"offline misses",paid,"CLOCK misses",actual)
        print("finite upper bound",envelope(m,M,a.b,a.cap,a.budget))
        print("sharp worst-case ratio",1+Fraction((a.cap+1)*(m-1),(a.b+1)*(M-m+1)))
    else:
        if a.mode=='first':
            warm,w=[],first_anomaly(m,M,a.b,a.cap)
        else:
            warm,suf=construction(m,M,a.rounds)
            w=warm+suf
        if a.emit:
            for x in w:print(x)
            return
        small,big=replay(w,m,a.b,a.cap),replay(w,M,a.b,a.cap)
        print("cold calls",len(w),"small misses",small,"large misses",big)
        if warm:
            sa,ba=replay(warm,m),replay(warm,M)
            print("warmup calls",len(warm),"small misses",sa,"large misses",ba)
            print("suffix miss ratio",Fraction(big-ba,small-sa))

if __name__=='__main__':
    try:
        main()
    except ValueError as e:
        raise SystemExit(str(e))
