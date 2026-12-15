"""T9 pending authorized GPU. Wiki validation, seed 17. Counts reduce
first-event MRR and masking removes >half of the decline (D>0, D/2-M>0).
T10–12 fixed epochs per registration 21, gaps <.01536677 at 2 and 26,
positive at 26, repeat advantage and counts first MRR improvement at 26.
No test scoring. See results/sprint48.md. Requires external TG-JEPA source.
"""
import argparse
import hashlib
from pathlib import Path
from unittest.mock import patch
import numpy as np


def first_times(src, dst, times):
    lookup = {}
    for u,v,t in zip(src,dst,times):
        lookup.setdefault((int(u),int(v)),int(t))
    return lookup


def masked_rows(src, candidates, times, scores, valid, first):
    """Chunk in evaluation order. Strict prefix history. Ignore padded candidates."""
    out = []
    for u, ids, t, z, valid_neg in zip(src,candidates,times,scores,valid):
        assert np.isfinite(z[0]) and np.isfinite(z[1:][valid_neg]).all()
        ids = np.r_[ids[0],ids[1:][valid_neg]]
        repeated = np.fromiter((first.get((int(u),int(v)),int(t))<t for v in ids),bool)
        neg = z[1:][valid_neg]
        weight = (neg>z[0]) + .5*(neg==z[0])
        a,b = weight[~repeated[1:]].sum(),weight[repeated[1:]].sum()
        out.append((1/(1+a+b), 1/(1+a), a, b, int(not repeated[0])))
    return out


def run(root, out, arm, *, fixture=False, fixed_epoch=None):
    import torch
    from tgjepa.data.datasets import load_dataset
    from tgjepa.train import supervised
    from tgjepa.utils import load_config
    if not fixture and not torch.cuda.is_available():
        raise RuntimeError('Full experiment requires approved GPU')
    cfg = load_config(root/'configs/wiki.yaml')
    cfg.update(seed=17,setup_name='diagnostic_'+arm)
    cfg['scorer']['pair_feats'] = arm=='counts'
    out.mkdir(parents=True,exist_ok=False)
    if fixture:
        from tgjepa.data.datasets import synthetic_data
        data = synthetic_data(num_nodes=40,num_events=300,num_neg=8,bipartite=True)
        cfg['device'] = 'cpu'
        cfg['train'].update(epochs=1,batch_size=32,val_max_events=8,amp=False)
        cfg['model'].update(d=16,num_layers=1,L=4,d_time=8)
        cfg['eval'].update(batch_events=9,amp=False)
    else:
        data = load_dataset('tgbl-wiki-v2',root=out.parent/'data',load_negatives=True)
    assert data.src.max()<data.dst.min()
    last = int(data.split_indices('val')[-1])+1
    first = first_times(data.src[:last].numpy(),data.dst[:last].numpy(),data.t[:last].numpy())
    last_weights = None
    n_calls = 0
    if fixed_epoch is not None:
        assert fixed_epoch > 0
        cfg['train'].update(epochs=fixed_epoch,patience=fixed_epoch+1)
    orig = supervised.run_eval
    evaluate = supervised.evaluate

    def intercept(model,hist,data,groups,split,cfg,device,**kwargs):
        nonlocal last_weights, n_calls
        if split=='test':
            return {'metrics':{'skipped':True}}
        if kwargs.get('save_dir') is None:
            if fixed_epoch is not None:
                n_calls += 1
                if n_calls==fixed_epoch:
                    import copy
                    last_weights=copy.deepcopy(model.state_dict())
            return orig(model,hist,data,groups,split,cfg,device,**kwargs)
        if fixed_epoch is not None:
            assert last_weights is not None and n_calls==fixed_epoch
            model.load_state_dict(last_weights)
            print('Evaluating fixed epoch',fixed_epoch,flush=True)
        assert split=='val' and kwargs.get('max_events') is None
        rows, digest = [],hashlib.sha256()

        def capture(fn,*args,**kw):
            neg,valid = data.negatives('val')
            def observe(src,cand,t):
                z = fn(src,cand,t)
                start = len(rows)
                stop = start+len(t)
                col = cand.shape[1]-1
                ids = cand.cpu().numpy()
                valid_b = valid[start:stop,:col].numpy()
                assert np.array_equal(ids[:,1:],neg[start:stop,:col].numpy())
                assert not valid[start:stop,col:].any()
                for v in (src.cpu().numpy(),t.cpu().numpy(),ids,valid_b):
                    digest.update(v.tobytes())
                rows.extend(masked_rows(src.cpu().numpy(),ids,t.cpu().numpy(),
                                        z.float().cpu().numpy(),valid_b,first))
                return z
            return evaluate(observe,*args,**kw)
        with patch.object(supervised,'evaluate',capture):
            result = orig(model,hist,data,groups,split,cfg,device,**kwargs)
        a = np.array(rows)
        assert np.allclose(a[:,0],result['rr'],rtol=1e-6)
        assert np.array_equal(a[:,4].astype(bool),result['groups']['new'])
        np.savez(out/'mask.npz', values=a, digest=digest.hexdigest(),
                 selection=kwargs['save_extra']['selection'])
        if fixed_epoch is not None:
            result['metrics']['fixed_epoch']=fixed_epoch
        return result

    with patch.object(supervised,'run_eval',intercept):
        supervised.train_supervised(cfg,data,run_dir=out,progress=False)


def compare(out):
    a,b = [np.load(out/x/'mask.npz') for x in ('scratch','counts')]
    assert a['digest'].item()==b['digest'].item()
    assert np.array_equal(a['selection'],b['selection'])
    x,y = a['values'],b['values']
    assert np.array_equal(x[:,4],y[:,4])
    for label, use in [('all',x[:,4]>0),('primary',(x[:,4]>0)&~a['selection'])]:
        assert use.any()
        d,m = (x[use,:2]-y[use,:2]).mean(0)
        print(label, use.sum(), 'D M margin', d, m, d/2-m, 'holds',d>0 and d/2-m>0)


if __name__=='__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('arm',choices=['scratch','counts','compare'])
    ap.add_argument('out',type=Path)
    ap.add_argument('--source',type=Path)
    ap.add_argument('--fixed-epoch',type=int)
    args = ap.parse_args()
    if args.arm=='compare':
        compare(args.out)
    else:
        if args.source is None:
            ap.error('provide --source and set PYTHONPATH to TG-JEPA root')
        run(args.source,args.out/args.arm,args.arm,fixed_epoch=args.fixed_epoch)
