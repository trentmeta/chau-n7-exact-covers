import collections, json, itertools, math
from pathlib import Path
P=Path(__file__).parent
def matching(rows):
    n=len(rows); match=[-1]*n
    def augment(i,seen):
        for j in rows[i]:
            if j not in seen:
                seen.add(j)
                if match[j]<0 or augment(match[j],seen):
                    match[j]=i;return True
        return False
    for i in range(n):
        assert augment(i,set())
    L=[-1]*n
    for j,i in enumerate(match): L[i]=j
    return L

def core_factors(path):
    g=json.load(open(path));N=g['n'];h=N//2;rows=[set() for _ in range(h)]
    for u,v in g['edges']: assert u<h<=v;rows[u].add(v-h)
    ms=[]
    for _ in range(g['degree']):
        x=matching(rows);ms.append(x)
        for i,j in enumerate(x):rows[i].remove(j)
    def inv(x): return [x.index(j) for j in range(len(x))]
    factors=[ [h+j for j in ms[0]]+inv(ms[0]) ]
    for i in range(1,g['degree'],2):
        factors.append([h+j for j in ms[i]]+inv(ms[i+1]))
    return dict(n=N,factors=factors,covers=g['covers'])

def base(d,r):
    n=d+r;E=set()
    for i in range(d):
        for j in range(d,n): E.add((i,j))
    for i in range(d):
        for step in range(1,(d-r-1)//2+1):
            E.add(tuple(sorted((i,(i+step)%d))))
    for i in range((d-1)//2): E.add((i,i+(d-1)//2))
    m=[-1]*n
    def pair(i,j): m[i]=j;m[j]=i
    for i in range(r):pair(i,d+i)
    for i in range(r,d-2,2):pair(i,i+1)
    pair(d-1,d-1) # semi-edge
    for i,j in enumerate(m):
        assert j>=0
        if i<j:E.remove((i,j))
    # balanced orientation via Euler tours in the remaining even-degree graph
    a=[set() for _ in range(n)]
    for u,v in E:a[u].add(v);a[v].add(u)
    outs=[set() for _ in range(n)]
    for root in range(n):
        stack=[root];circuit=[]
        while stack:
            u=stack[-1]
            if a[u]:
                v=min(a[u]);a[u].remove(v);a[v].remove(u);stack.append(v)
            else:circuit.append(stack.pop())
        for u,v in zip(circuit,circuit[1:]):outs[u].add(v)
    assert all(len(x)==(d-1)//2 for x in outs)
    fac=[m]
    for k in range((d-1)//2):
        a=matching(outs);fac.append(a)
        for i,j in enumerate(a):outs[i].remove(j)
    return dict(n=n,factors=fac,covers={str(r):list(range(d,n))})

if __name__=='__main__':
    core=core_factors(P/'graph_960.json')
    factors=[core]+[base(7,r) for r in [2,4,6]]
    json.dump({'degree':7,'factors':factors},open(P/'certificate.json','w'),separators=(',',':'))
    print('factor orders',[f['n'] for f in factors], 'product', math.prod(f['n'] for f in factors))
