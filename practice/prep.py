"""Decode public read traces. Requests are converted to inclusive page intervals."""
import struct, subprocess, sys
from pathlib import Path

def convert(name):
    Path('decoded').mkdir(exist_ok=True)
    n=pages=0
    with open('decoded/'+name,'wb') as out:
        def put(lo,hi):
            nonlocal n,pages
            assert 0 <= lo <= hi < 2**28
            out.write(struct.pack('<II',lo,hi))
            n+=1
            pages+=hi-lo+1
        if name=='Cloud':
            b=Path('raw/cloudPhysicsIO.vscsi').read_bytes()
            for _,size,_,op,v,lbn,ts in struct.iter_unpack('<IIIHHQQ',b):
                assert v>>8==1 and op in (40,42) and size>0
                if op==40:
                    put(lbn//8,(lbn*512+size-1)//4096)
        else:
            with subprocess.Popen(['zstd','-dc','raw/'+name+'.lis.zst'],stdout=subprocess.PIPE) as p:
                for row in p.stdout:
                    a,k,_,_=map(int,row.split())
                    unit=1 if name=='OLTP' else 8
                    put(a//unit,(a+k-1)//unit)
                assert p.wait()==0
    print(name,n,pages)

if __name__=='__main__':
    for name in sys.argv[1:]:convert(name)
