import itertools
import numpy as np
import pytest
from fprior.trust_audit import audit_group, path_bound


def test_uninformative_advice_beats_shuffle():
    rows = [audit_group(.5, [.7, .75], y, [.8, .2], [.5, .5]) for y in (0, 1)]
    avg = {k: (rows[0][k]+rows[1][k])/2 for k in rows[0]}
    assert avg["base_loss"] == pytest.approx(.25)
    assert avg["mean_loss"] == pytest.approx(.2628125)
    assert avg["personal_loss"] == pytest.approx(.26405)
    assert avg["random_loss"] == pytest.approx(.267425)


def test_path_bound_and_shuffle_with_different_targets():
    b, h, y = np.array([[.1,.2,.4],[.2,.7,.65],[0,1,0]])
    w, z = np.array([[.2,.6,.8],[.7,.15,.05]])
    row = audit_group(b,h,y,w,z)
    shuffled = np.mean([np.mean((b+p*(h-b)-y)**2) for p in itertools.permutations(w)])
    assert row["random_loss"] == pytest.approx(shuffled)
    t, gain = path_bound(row["slope"], row["path_cost"])
    assert gain == pytest.approx(row["blind_loss"]-np.mean((b+(z+t*(w-z))*(h-b)-y)**2))
    assert path_bound(-.1,.1) == (0., 0.)
    assert path_bound(0.,0.) == (0.,0.)
    assert path_bound(.3,.1) == pytest.approx((1.,.2))


@pytest.mark.parametrize("args", [(.1,.5,1,[],[]), (.3,.1,1,[1],[.1,.8]),
                                  (.3,.1,np.nan,[.4],[.3]), (.3,.1,-1,[.2],[.7])])
def test_bad_inputs(args):
    with pytest.raises(ValueError):
        audit_group(*args)
