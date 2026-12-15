"""T10–12. Primary first gap <.01536677 at 2 and in (0,.01536677)
at 26. Counts at 26 retain repeat advantage and improve on counts at 2
for first links. See registration 21. No test evaluation.
"""
from pathlib import Path
import json
import sys
import numpy as np


def main(base,fixed):
    ref=None
    metrics={}
    for arm,old,new in [('scratch',26,2),('counts',2,26)]:
        logs=[]
        for root,epoch in [(base,old),(fixed,new)]:
            data=np.load(root/arm/'mask.npz')
            log=json.loads((root/arm/'metrics.json').read_text())
            assert log['test']=={'skipped':True}
            if root==fixed:
                assert log['val']['fixed_epoch']==epoch==log['epochs_run']
            else:
                assert log['best_epoch']==epoch
            logs.append(log['epochs'])
            x=data['values']
            sel=data['selection']
            first=x[:,4]>0
            if ref is None:
                ref=data['digest'].item(),sel,first
            assert data['digest'].item()==ref[0]
            assert np.array_equal(sel,ref[1]) and np.array_equal(first,ref[2])
            assert np.allclose(x[:,0],1/(1+x[:,2]+x[:,3]))
            assert np.allclose(x[:,1],1/(1+x[:,2]))
            for label,use in [('primary',~sel),('all',np.ones_like(sel))]:
                scores=[x[use,0].mean(),x[use&~first,0].mean(),*x[use&first,:2].mean(0)]
                print(label,arm,epoch,'overall repeat first masked',*scores)
                if label=='primary':
                    metrics[arm,epoch]=scores
                    assert np.isclose(scores[2],log['val_excl_sel']['mrr_new'])
        for field in ['loss','val_mrr']:
            print(arm,field,'max early absolute difference',
                  max(abs(a[field]-b[field]) for a,b in zip(*logs)))
    d2,d26=[metrics['scratch',e][2]-metrics['counts',e][2] for e in (2,26)]
    print('gaps',d2,d26)
    print('T10',d2<.01536677,'T11',0<d26<.01536677,'T12',
          metrics['counts',26][1]>metrics['scratch',26][1] and
          metrics['counts',26][2]>metrics['counts',2][2])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
