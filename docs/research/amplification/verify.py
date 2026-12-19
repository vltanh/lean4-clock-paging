"""Independent C list replay, checked against Python array transitions."""
from amplify import build,two,Clock
import subprocess,tempfile
from pathlib import Path

if not __debug__:raise SystemExit("Use Python without -O")
with tempfile.TemporaryDirectory() as tmp:
    exe=Path(tmp)/'check'
    subprocess.run(['g++','-std=c++17','-Wall','-Wextra','-O3','five.cpp','-o',exe],check=True)
    subprocess.run([exe],check=True)
    subprocess.run(['cc','-std=c11','-O3','-Wall','-Wextra','replay.c','-o',exe],check=True)
    proc=subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    def check(m,M,w):
        mapping={x:i for i,x in enumerate(dict.fromkeys(w))}
        assert len(mapping)<=M+1
        print(m,M,len(w),*(mapping[x] for x in w),file=proc.stdin,flush=True)
        return tuple(map(int,proc.stdout.readline().split()))
    count=0
    for M in range(3,65):
        for j in range(0,5*(M-1)+4):
            w=two(M,j)
            assert check(2,M,w)==(j,j+max(0,j-2)//(M-1))
            count+=1
    print(count,'finite-budget two-slot witnesses verified',flush=True)
    def pair(m,M,t):
        w,z=build(m,M,t)
        x,y=check(m,M,w)
        a,b=check(m,M,w+z)
        d=M-m+1;r=m//(d+1)*(d+1)
        assert (a-x,b-y)==(t*d,t*(9 if (m,M)==(5,6) else 2*r-3))
        return len(w),len(z),a,b,a-x,b-y
    count=0
    for d in range(2,10):
        for n in range(3,7):
            for pad in range(d+1):
                m=n*(d+1)+pad
                pair(m,m+d-1,2*n+1)
                count+=1
    print(count,'general construction tests, with all residues in the sweep',flush=True)
    print('m M rounds prefix_requests suffix_requests small_total large_total small_suffix large_suffix')
    for m,M,t in [(5,6,10000),(9,10,2000),(12,14,2000),(32,33,2000),(33,34,2000),(64,65,5000),(99,100,5000)]:
        print(m,M,t,*pair(m,M,t),flush=True)
    proc.stdin.close()
    assert proc.wait()==0
