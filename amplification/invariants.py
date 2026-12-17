"""Check each two-slot invariant on all states satisfying it, reachable or not."""
from itertools import product,permutations
def trans(u,m=2,c=1,b=0):
 M=len(u[1])
 def transitions(u):
  s,g = u
  for x in list(range(m))+[m+i for i,(p,t) in enumerate(g) if p<0]+[M+m]:
   y=next((i for i,(p,t) in enumerate(g) if p==x),x-m if x>=m else M)
   sm=x>=m
   bg=y>=M
   t=list(s);h=list(g)
   if sm:
    j=0
    while t[j]:t[j]-=1;j=(j+1)%m
    t=t[j+1:]+t[:j]+[b]
    h=[(-1 if p in (-1,j) else (p-j-1)%m,z) for p,z in g]
    nx=m-1
   else:t[x]=min(t[x]+1,c);nx=x
   if bg:
    j=0
    while h[j][1]:h[j]=(h[j][0],h[j][1]-1); j=(j+1)%M
    h=h[j+1:]+h[:j]+[(nx,b)]
   else:h[y]=(nx,min(c,h[y][1]+1))
   v=tuple(t),tuple(h)
   yield v,int(sm),int(bg),x
 return transitions(u)

def ok(u):
 (a,b),g=u
 A=next((i for i,(p,t) in enumerate(g) if p==0),None)
 B=next((i for i,(p,t) in enumerate(g) if p==1),None)
 n=len(g)
 if B==None:return 0
 if g[B][1]==0:
  if not (B==n-1 and b==0 or (B==n-2 and A==n-1 and a==1 and not any(z for _,z in g[:-2]))):return 0
 if A==None:
  if any(z for p,z in g if p<0):return 0
  if (a,b)==(1,0) and g[B][1]:return 0
 if A!=None and (a,b)==(1,0) and g[A][1]==0:
  if any(z for _,z in g[A+1:]):return 0
 return 1
def enum(n):
 for A,B in permutations(range(-1,n),2):
  if B<0:continue
  for x in product((0,1),repeat=n+2):
   g=tuple((0 if i==A else 1 if i==B else -1,x[i]) for i in range(n))
   yield x[-2:],g
for M in range(3,10):
 k=0
 for u in enum(M):
  if ok(u):
   for v,s,l,x in trans(u):
    k+=1
    if not ok(v) or (not s and l and any(z for p,z in v[1] if p<0)):
     raise AssertionError((u,x,v))
 print("M =",M,"checked",k,"transitions")
