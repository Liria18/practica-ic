"""Refuerzos de cambios relativos entre versiones históricas, agrupados por atributo."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def read_predictions(folder, name, test_ids):
    path = folder / (name + "_Alberto_Conesa.csv")
    frame = pd.read_csv(path)
    if not frame.id.is_unique or not frame.id.equals(test_ids):
        raise ValueError(f"{path.name}: identificadores diferentes del test o desordenados")
    if not np.isfinite(frame.prediction).all() or (frame.prediction <= 0).any():
        raise ValueError(f"{path.name}: precios no válidos")
    return frame.prediction


def reinforce(base, old, newer, groups, quantile, weight):
    change = newer / old - 1
    limit = change.abs().groupby(groups, dropna=False).transform("quantile", q=quantile)
    excess = change - change.clip(-limit, limit)
    output = base + weight * old * excess
    if not np.isfinite(output).all() or (output <= 0).any():
        raise ValueError("El ajuste produjo precios no válidos")
    return output


def main(root, parent, ancestor, descendant, specs):
    folder = root / "submissions"
    test = pd.read_csv(root / "data/raw/test.csv")
    base, old, newer = [read_predictions(folder, name, test.id)
                        for name in (parent, ancestor, descendant)]
    for spec in specs:
        name, group, q, weight = spec.split(":")
        if group.startswith("price_"):
            groups = pd.qcut(old, int(group[6:]), duplicates="drop")
        else:
            groups = test[group]
        output = reinforce(base, old, newer, groups, float(q), float(weight))
        pd.DataFrame({"id": test.id, "prediction": output}).to_csv(
            folder / (name + "_Alberto_Conesa.csv"), index=False
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]), *sys.argv[2:5], sys.argv[5:])
