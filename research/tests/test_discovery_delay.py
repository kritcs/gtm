from itertools import combinations,product
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from discovery_delay import policy


def test_later_decision():
    for a,b in [('EEL00','LL000'),('EEE','L00'),('',''),('0LL','0EE')]:
        for n in [0,2,5,20]:
            k=min(n//2,len(a))
            outcomes=[]
            for x,y in product(combinations(a,k),combinations(b,k)):
                d=(a.count('L')-x.count('L'))-(b.count('L')-y.count('L'))
                switch=x.count('E')>y.count('E')
                outcomes.append([2*k,switch and k<len(a),d,switch*d,max(0,d)])
            truth=np.mean(outcomes,axis=0)
            v=policy(len(a),*[tuple(w.count(c) for c in 'EL') for w in (a,b)],n)
            assert np.allclose(truth[:4],v[:4])
            assert max(v[2],v[3],0)-1e-8<=v[4]<=truth[4]+1e-8
