import pytest
from scripts.discovery_oracle import decompose


def test_budget_accounting():
    assert decompose(250, 140, 20) == (20,80,0,150)
    assert decompose(250, 40, 20) == (20,20,60,150)
    assert decompose(0,0,0) == (0,0,0,0)
    with pytest.raises(ValueError):
        decompose(5,2,3)
