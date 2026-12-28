import json, collections, sys, itertools
for f in sys.argv[1:]:
    g=json.load(open(f));n=g['n'];d=g['degree'];e=g['edges']
    assert all(0<=u<v<n for u,v in e)
    es={tuple(x) for x in e};assert len(es)==len(e)
    ends=collections.Counter(itertools.chain.from_iterable(e))
    assert all(ends[i]==d for i in range(n))
    for rr,vs in g['covers'].items():
        r=int(rr); c=set(vs);assert len(c)==len(vs) and all(0<=i<n for i in c)
        assert (d+r)*len(c)==n*r
        inside=collections.Counter()
        for u,v in es:
            assert not (u in c and v in c)
            if u in c: inside[v]+=1
            if v in c: inside[u]+=1
        assert len(inside)==n-len(c) and set(inside.values())=={r}
        print(f,n,r,len(c),'PASS')
