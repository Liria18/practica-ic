import sys
from pathlib import Path
import numpy as np
import pandas as pd

root = Path(sys.argv[1])
folder = root / "submissions"
def read(name):
    return pd.read_csv(folder / (name + "_Alberto_Conesa.csv"))
base, old, newer = [read(name) for name in sys.argv[2:5]]
test = pd.read_csv(root / "data/raw/test.csv")
assert all(base.id.equals(frame.id) for frame in (test, old, newer))
change = newer.prediction / old.prediction - 1
for spec in sys.argv[5:]:
    name, group, q, weight = spec.split(":")
    groups = pd.qcut(old.prediction, int(group[6:]), duplicates="drop") if group.startswith("price_") else test[group]
    limit = change.abs().groupby(groups, dropna=False).transform("quantile", q=float(q))
    excess = change - change.clip(-limit, limit)
    output = base.prediction + float(weight)*old.prediction*excess
    assert np.isfinite(output).all() and (output>0).all()
    base.assign(prediction=output).to_csv(folder/(name+"_Alberto_Conesa.csv"), index=False)
