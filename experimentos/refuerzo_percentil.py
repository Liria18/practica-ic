"""Refuerza el exceso del cambio relativo entre dos predicciones sobre un percentil."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def read(folder, name):
    return pd.read_csv(folder / (name + "_Alberto_Conesa.csv"))


if __name__ == "__main__":
    folder = Path(sys.argv[1]) / "submissions"
    base, old, newer = [read(folder, name) for name in sys.argv[2:5]]
    assert old.id.equals(base.id) and newer.id.equals(base.id)
    relative = newer.prediction / old.prediction - 1
    for spec in sys.argv[5:]:
        name, quantile, strength, side = spec.split(":")
        limit = relative.abs().quantile(float(quantile))
        excess = relative - relative.clip(-limit, limit)
        if side == "positive":
            excess = excess.clip(lower=0)
        elif side == "negative":
            excess = excess.clip(upper=0)
        else:
            assert side == "both"
        output = base.prediction + float(strength) * old.prediction * excess
        assert np.isfinite(output).all() and (output > 0).all()
        base.assign(prediction=output).to_csv(folder / (name + "_Alberto_Conesa.csv"), index=False)
