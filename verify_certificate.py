import json, itertools, math
from pathlib import Path
import numpy as np
p=Path(__file__).parent
C=json.load(open(p/'certificate.json'));d=C['degree'];F=C['factors'];ns=[f['n'] for f in F];n=math.prod(ns)
assert d==7 and n==1235520
# Independent validation of permutations and involution, then of each listed cover
neigh=[]
for f in F:
    m,*pp=f['factors'];q=f['n'];assert len(pp)==3
    for a in f['factors']:assert sorted(a)==list(range(q))
    assert all(m[m[j]]==j for j in range(q))
    inv=[list(np.argsort(a)) for a in pp]
    data=np.asarray([m]+[a for pair in zip(pp,inv) for a in pair],dtype=np.int64)
    for rs,S in f['covers'].items():
        r=int(rs);b=np.isin(np.arange(q),S)
        assert len(set(S))==len(S) and all(0<=v<q for v in S)
        assert np.all(np.sum(b[data],axis=0)==np.where(b,0,r))
    neigh.append(data)
# Verify all actual product vertices by mixed-radix enumeration in chunks.
# Every labeled move is inverse to the matching label (0 self, pairs 1/2,3/4,5/6).
cover_location={}
for i,f in enumerate(F):
    for r,S in f['covers'].items():
        r=int(r);assert r not in cover_location
        cover_location[r]=(i,np.isin(np.arange(f['n']),S))
assert set(cover_location)==set(range(1,8))
count={r:0 for r in range(1,8)}
strides=[math.prod(ns[i+1:]) for i in range(len(ns))]
for start in range(0,n,50000):
    vertices=np.arange(start,min(n,start+50000),dtype=np.int64)
    xs=[vertices//s%q for s,q in zip(strides,ns)]
    ys=[N[:,x] for N,x in zip(neigh,xs)]
    dest=sum(s*y for s,y in zip(strides,ys))
    assert np.all(dest!=vertices)
    assert np.all(np.diff(np.sort(dest,axis=0),axis=0)>0)
    assert np.all((dest>=0)&(dest<n))
    for k,j in enumerate([0,2,1,4,3,6,5]):
        back=sum(s*N[j,y[k]] for s,N,y in zip(strides,neigh,ys))
        assert np.array_equal(back,vertices)
    for r,(i,B) in cover_location.items():
        inside=B[xs[i]]; count[r]+=int(inside.sum())
        assert np.array_equal(np.sum(B[ys[i]],axis=0),np.where(inside,0,r))
assert all(count[r]*(d+r)==n*r for r in count)
lower=2*math.lcm(*[(d+a)*(d+b) for a,b in itertools.combinations(range(1,d),2)])
lower//=math.gcd(lower,d*d)
assert lower==n
print('EXHAUSTIVE CHECK PASS',n,'vertices',n*d//2,'undirected edges','cover sizes',count,'lower divisor',lower)
