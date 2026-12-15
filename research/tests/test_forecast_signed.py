from scripts.forecast_signed import signed
from scripts.forecast_integrity import number


def test_signed_spellings():
    assert number('-107') is None
    assert signed('-107') == '-107'
    assert signed('107') == '107'
    assert signed('-0003') == '-3'
    assert signed('-0') == '0'
    for bad in ['','-', '1.5', '1e5', 'NaN', ' 345', '–3', '12a']:
        assert signed(bad) is None
