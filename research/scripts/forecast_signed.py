"""30, diagnosis only. Keep I1 unchanged. Predict accepting signed integer
spellings for forecast IDs only recovers >48 stable matched rows with no
changes to the 131 panel probabilities, while every file has fewer than 1%
unparseable forecast IDs. Score each clause separately. No new Brier tests.
"""
import re
if __package__:
    from . import forecast_integrity as original
else:
    import forecast_integrity as original



def signed(s):
    if not re.fullmatch(r'-?[0-9]+',s):
        return None
    return str(int(s))


if __name__=='__main__':
    original.main(forecast_number=signed)
