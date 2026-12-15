"""D1–4 in results/discovery_sprint.md. Predict >404 extension hits, >341
direct hits, positive fixed-reranker gain and >10% conversion. GPU retrieval
only. Evaluation labels remain on the local scoring machine.
"""
import time
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

SEEDS = [17,29,43]


def matrix(z,device):
    def tensor(k,dtype=torch.float32):
        return torch.as_tensor(z[k],device=device,dtype=dtype)
    user = tensor('user')
    row = tensor('row',torch.long)
    c = tensor('cnt')
    hist = tensor('bag',torch.long)
    cat = tensor('cat',torch.long)
    ufeatures, pfeatures = [user],[tensor('prod')]
    for k in range(3):
        a = torch.zeros(len(user),256,device=device)
        a.index_put_((row,hist[:,k]),c,accumulate=True)
        ufeatures.append(F.normalize(a.log1p(),dim=1))
        pfeatures.append(F.one_hot(cat[:,k],256).float())
    return torch.cat(ufeatures,1),torch.cat(pfeatures,1)


def encoder(n):
    return nn.Sequential(nn.Linear(n,96),nn.SiLU(),nn.Linear(96,32))


def fit(train, seed, device):
    torch.manual_seed(seed)
    a,b = encoder(775).to(device), encoder(774).to(device)
    opt = torch.optim.AdamW(list(a.parameters())+list(b.parameters()),lr=.002,weight_decay=.001)
    for epoch in range(24):
        for users,products,label,early in train:
            # A row has one known positive and 64 uniform active negatives.
            bad = torch.zeros((len(products),len(users)),dtype=torch.bool,device=device)
            for idx in (early,label):
                bad[idx[0],idx[1]] = True
            for ix in torch.randperm(label.shape[1],device=device).split(512):
                j,y = label[:,ix]
                rand = torch.randint(len(users),(len(ix),64),device=device)
                ids = torch.cat((y[:,None],rand),dim=1)
                uv = a(users[ids])
                pv = b(products[j])
                score = (uv*pv[:,None,:]).sum(-1)
                score[:,1:] = score[:,1:].masked_fill(bad[j[:,None],rand],-torch.inf)
                loss = F.cross_entropy(score,torch.zeros_like(y))
                opt.zero_grad(set_to_none=True)
                loss.backward()
                opt.step()
            del bad
        if epoch in [0,5,11,23]:
            print('fit',seed,epoch+1,float(loss.detach()),flush=True)
    return a.eval(),b.eval()


@torch.no_grad()
def rank(models,z,device):
    assert 'label' not in z
    users,items = matrix(z,device)
    early,pool = [torch.as_tensor(z[k],device=device,dtype=torch.long) for k in ('early','pool')]
    out = {}
    total = torch.zeros((len(items),len(users)),device=device)
    def lists(scores,key):
        scores[early[0],early[1]] = -torch.inf
        direct = scores.topk(100,dim=1).indices
        scores[pool[0],pool[1]] = -torch.inf
        values, extra = scores.topk(500,dim=1)
        assert torch.isfinite(values).all()
        out['direct'+key] = direct.cpu().numpy().astype('int32')
        out['extra'+key] = extra.cpu().numpy().astype('int32')
    for seed,(a,b) in zip(SEEDS,models):
        vec = torch.cat([a(x) for x in users.split(32768)])
        scores = b(items) @ vec.T
        assert torch.isfinite(scores).all()
        total.add_(scores/len(models))
        lists(scores,str(seed))
    lists(total,'')
    return out


def main():
    start = time.time()
    assert torch.cuda.is_available()
    print(torch.cuda.get_device_name(0),torch.__version__)
    train = []
    for k in range(2):
        with np.load(f'p{k}.npz') as z:
            train.append((*matrix(z,'cuda'),*[torch.as_tensor(z[n],device='cuda',dtype=torch.long)
                                                for n in ['label','early']]))
    models = [fit(train,s,'cuda') for s in SEEDS]
    del train
    for k in [2,3,4]:
        with np.load(f'p{k}.npz') as z:
            np.savez_compressed(f'out{k}.npz',**rank(models,z,'cuda'))
        print('ranked',k,'seconds',time.time()-start,'peak GB',torch.cuda.max_memory_allocated()/1e9)


if __name__=='__main__':
    main()
