"""54a. Match probability caps and tie semantics to the registered 54 text.

All original T1–7 rules apply. Predict unchanged zero-label cells exactly,
same T4 through T6 decisions, no reversal of the free-vs-static observed
Brier loss in either signal condition. Preserve the initial implementation.
"""
import json
import os
import warnings
from sklearn.exceptions import ConvergenceWarning
from scripts.six_transfer import OUT, read_panel, run


if __name__=="__main__":
    os.umask(0o077)
    warnings.simplefilter("error",ConvergenceWarning)
    run(read_panel(202312),201904,202312,"transfer_54a",corrected=True)
    a,b=[json.loads((OUT/(stem+".json")).read_text()) for stem in ["transfer_dev","transfer_54a"]]
    if [x["z"] for x in a["cells"]] != [x["z"] for x in b["cells"]]:
        raise ValueError("zero branch changed")
    print("zero-label cells identical")
