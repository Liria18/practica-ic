"""Corrige una entrega con residuos relativos de productos próximos en entrenamiento."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.neighbors import KNeighborsRegressor
from sklearn.preprocessing import QuantileTransformer
from calibracion_rondas import data
from magnitudes import features

root = Path(sys.argv[1])
folder = root / "submissions"
base = pd.read_csv(folder / (sys.argv[2] + "_Alberto_Conesa.csv"))
train, test, folds, pred = data(root)
assert base.id.equals(test.id)
train, test = features(train, folds[:, 0]), features(test, pred[:, 0])
residual = train.price / folds[:, 0] - 1
for spec in sys.argv[3:]:
    name, columns, count, weight = spec.split(":")
    fields = columns.split(",")
    transform = QuantileTransformer(n_quantiles=100, random_state=42)
    x = transform.fit_transform(train[fields])
    z = transform.transform(test[fields])
    model = KNeighborsRegressor(n_neighbors=int(count)).fit(x, residual)
    output = base.prediction + float(weight) * pred[:, 0] * (model.predict(z) - residual.mean())
    assert np.isfinite(output).all() and (output > 0).all()
    base.assign(prediction=output).to_csv(folder / (name + "_Alberto_Conesa.csv"), index=False)
