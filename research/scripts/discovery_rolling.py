"""D5–7 in discovery_sprint.md. Build earlier out-of-time extensions to
train a distribution-matched scorer. D5 >339, D6 >346 and > D5, D7 >0
conditional expansion gain on the same ranker. No panel targets on GPU.
"""
import sys
import numpy as np


def prepare():
    from discovery_pack import pack, DEST
    folder = DEST.parent/'d17'
    folder.mkdir(exist_ok=True)
    pack('2019-11-01',5,train_dates=['2019-11-01'],dest=folder)
    with np.load(DEST/'p1.npz') as z:
        np.savez_compressed(folder/'p1.npz',**{k:z[k] for k in z.files if k!='label'})


def retrieve():
    import torch
    from discovery_gpu import matrix,fit,rank,SEEDS
    assert torch.cuda.is_available()
    train = []
    for src,dst in [(5,0),(0,1)]:
        with np.load(f'p{src}.npz') as z:
            train.append((*matrix(z,'cuda'),*[torch.as_tensor(z[n],device='cuda',dtype=torch.long)
                                               for n in ['label','early']]))
        models = [fit(train,s,'cuda') for s in SEEDS]
        with np.load(f'p{dst}.npz') as z:
            data = {k:z[k] for k in z.files if k!='label'}
        np.savez_compressed(f'out{dst}.npz',**rank(models,data,'cuda'))
        print('stored',dst,flush=True)


if __name__=='__main__':
    {'prepare':prepare,'retrieve':retrieve}[sys.argv[1]]()
