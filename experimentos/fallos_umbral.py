"""Corrige la predicción según la probabilidad de fallar por más de 50 euros."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from calibracion_rondas import data
from magnitudes import features


def design(rows, components, fields):
    frame = features(rows, components[:, 0])
    frame["precio_base"] = np.log(components[:, 0])
    frame["arbol"] = components[:, 2] / components[:, 0]
    return frame[["precio_base", *fields]]


def correction(x, target, x_test):
    scale = StandardScaler()
    x = scale.fit_transform(x)
    x_test = scale.transform(x_test)
    probabilities = []
    for event in (target > 50, target < -50):
        model = LogisticRegression(C=0.1, max_iter=500).fit(x, event)
        probabilities.append(model.predict_proba(x_test)[:, 1] - event.mean())
    return 50 * (probabilities[0] - probabilities[1])


if __name__ == "__main__":
    root = Path(sys.argv[1])
    folder = root / "submissions"
    train, test, folds, pred = data(root)
    base = pd.read_csv(folder / (sys.argv[2] + "_Alberto_Conesa.csv"))
    assert base.id.equals(test.id)
    for spec in sys.argv[3:]:
        name, fields, strength = spec.split(":")
        fields = fields.split(",")
        delta = correction(design(train, folds, fields), train.price - folds[:, 0],
                           design(test, pred, fields))
        output = base.prediction + float(strength) * delta
        assert np.isfinite(output).all() and (output > 0).all()
        base.assign(prediction=output).to_csv(folder / (name + "_Alberto_Conesa.csv"), index=False)
