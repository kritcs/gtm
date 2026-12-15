import pytest
from scripts.discovery_oracle import decompose


def test_budget_accounting():
    assert decompose(250, 140, 20) == (20,80,0,150)
    assert decompose(250, 40, 20) == (20,20,60,150)
    assert decompose(0,0,0) == (0,0,0,0)
    with pytest.raises(ValueError):
        decompose(5,2,3)


def test_tower_exclusions():
    import numpy as np
    import torch
    from scripts.discovery_gpu import matrix, fit, rank
    n = 700
    z = dict(user=np.zeros((n,7)),prod=np.zeros((2,6)),cat=np.zeros((2,3)),
             bag=np.zeros((n,3)),row=np.arange(n),cnt=np.ones(n),early=np.array([[0,1],[0,1]]),
             pool=np.array([[0,1],[4,5]]))
    u,j = matrix(z,'cpu')
    model = fit([(u,j,torch.tensor([[0,1],[2,3]]),torch.tensor(z['early']))],17,'cpu')
    pred = rank([model]*3,z,'cpu')
    for i in range(2):
        assert i not in pred['direct'][i]
        assert not {i,i+4}.intersection(pred['extra'][i])
        assert len(set(pred['extra'][i]))==500
