import itertools, json, collections
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import csc_matrix
def compositions(n,k):
    if k==1:
        yield (n,); return
    for a in range(n+1):
        for p in compositions(n-a,k-1): yield (a,*p)
def build(d,rs,N):
    K=1<<len(rs)
    variables=[]
    for t in range(K):
        u=[j for j in range(K) if not j&t]
        for p in compositions(d,len(u)):
            if all(sum(q for j,q in zip(u,p) if j&(1<<i))==(0 if t&(1<<i) else r) for i,r in enumerate(rs)):
                v=[0]*K
                for j,q in zip(u,p): v[j]=q
                variables.append((t,tuple(v)))
    rows=[]; b=[]
    rows.append([1]*len(variables)); b.append(N//2)
    for i,r in enumerate(rs):
        rows.append([int(bool(t&(1<<i))) for t,p in variables]); b.append(N*r//(2*(d+r)))
    for i,j in itertools.combinations(range(len(rs)),2):
        rows.append([int(bool(t&(1<<i) and t&(1<<j))) for t,p in variables]); b.append(N*rs[i]*rs[j]//(2*(d+rs[i])*(d+rs[j])))
    for a,b0 in itertools.combinations(range(K),2):
        rows.append([(p[b0] if t==a else 0)-(p[a] if t==b0 else 0) for t,p in variables]); b.append(0)
    A=np.asarray(rows,dtype=int); B=np.asarray(b,dtype=int)
    print('variables',len(variables),'equalities',len(B),flush=True)
    z=milp(np.zeros(len(variables)),integrality=np.ones(len(variables)),bounds=Bounds(np.zeros(len(variables)), np.full(len(variables),N//2)),constraints=LinearConstraint(csc_matrix(A),B,B), options={'time_limit':60})
    print('status',z.status,z.message,flush=True)
    if z.x is None: return
    x=np.rint(z.x).astype(int)
    assert np.array_equal(A@x,B) and np.min(x)>=0
    classes=[[] for _ in range(K)]
    specs=[]
    for (t,p),n in zip(variables,x):
        if n: print('pattern',t,p,int(n),flush=True)
        for _ in range(int(n)):
            classes[t].append(len(specs)); specs.append((t,p))
    half=len(specs)
    # Bipartite Havel-Hakimi, one degree sequence per pair of types.
    edges=[]
    for a in range(K):
        for b0 in range(K):
            l=sorted([(specs[i][1][b0],i) for i in classes[a]],reverse=True)
            rem={j:specs[j][1][a] for j in classes[b0]}
            for k,i in l:
                cand=sorted(rem,key=lambda j:(rem[j],j),reverse=True)[:k]
                if len(cand)!=k or any(rem[j]<=0 for j in cand):
                    print('non-graphical pair',a,b0,flush=True);return
                for j in cand:
                    rem[j]-=1;edges.append((i,half+j))
            assert not any(rem.values())
    S=[[i+s*half for i,(t,p) in enumerate(specs) for s in range(2) if t&(1<<k)] for k,r in enumerate(rs)]
    S.append(list(range(half)))
    adj=[set() for _ in range(N)]
    for u,v in edges: adj[u].add(v);adj[v].add(u)
    assert N==2*half and len(set(edges))==len(edges)==N*d//2 and all(len(a)==d for a in adj)
    for r,s in zip([*rs,d],S):
        s=set(s); assert all(len(a&s)==(0 if i in s else r) for i,a in enumerate(adj));print('verified',r,len(s),flush=True)
    pth=f'graph_{N}.json'
    json.dump({'degree':d,'n':N,'edges':edges,'covers':dict(zip([*rs,d],S))},open(pth,'w'));print('saved',pth,flush=True)
if __name__=='__main__':
    build(3,[1,2],40)
    build(7,[1,3,5],960)
