"""Standard-library verifier. No search/optimization needed."""
from pathlib import Path
import json, math, itertools, sys

def check(path):
    obj=json.load(open(path))
    assert obj["degree"]==7
    sizes=[]; all_r={}
    for index,f in enumerate(obj["factors"]):
        n=f["n"]; sizes.append(n)
        m,p,q,s=f["factors"]
        def inverse(a):
            assert len(a)==n and set(a)==set(range(n))
            b=[None]*n
            for i,j in enumerate(a):b[j]=i
            return b
        assert inverse(m)==m
        moves=[m,p,inverse(p),q,inverse(q),s,inverse(s)]
        for r,S in f["covers"].items():
            r=int(r); assert r not in all_r
            assert len(set(S))==len(S) and set(S)<=set(range(n))
            T=set(S)
            for v in range(n):
                assert sum(a[v] in T for a in moves)==(0 if v in T else r)
            all_r[r]=(index,len(T))
        # First coordinate guarantees no loops or parallel edges at any product vertex.
        if index==0:
            for v in range(n):
                images=[a[v] for a in moves]
                assert v not in images and len(set(images))==7
    assert set(all_r)==set(range(1,8))
    N=math.prod(sizes)
    L=2*math.lcm(*[a*b for a,b in itertools.combinations(range(8,14),2)])
    L//=math.gcd(L,49)
    assert N==L==1235520
    for r,(i,s) in all_r.items():assert (N//sizes[i])*s*(7+r)==N*r
    print("PASS: product graph is simple undirected 7-regular; all seven exact independent covers; minimum",N)
if __name__=='__main__':check(sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name('certificate.json'))
