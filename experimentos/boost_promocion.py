from pathlib import Path
import sys
import numpy as np
import pandas as pd
from sklearn.preprocessing import QuantileTransformer
from sklearn.neighbors import KNeighborsRegressor
from calibracion_rondas import data
from magnitudes import features

root = Path.cwd()
folder = root / "submissions"
base = pd.read_csv(folder / (sys.argv[1] + "_Alberto_Conesa.csv"))
train, test, folds, pred = data(root)
assert base.id.equals(test.id)
fields = ["precio_peso", "margen_neto", "reviews", "margen_euros"] + sys.argv[2].split(",")
transform = QuantileTransformer(n_quantiles=100, random_state=42)
x = transform.fit_transform(features(train, folds[:, 0])[fields])
z = transform.transform(features(test, pred[:, 0])[fields])
residual = train.price / folds[:, 0] - 1
target = residual.clip(*residual.quantile([.05, .95]))
from sklearn.ensemble import GradientBoostingRegressor
for spec in sys.argv[3:]:
    name, leaf, strength, segment = spec.split(":")
    threshold = train[segment].median()
    train_discount = train[segment].gt(threshold)
    test_discount = test[segment].gt(threshold)
    if segment == "pais":
        train_groups, test_groups = train.country, test.country
    elif segment == "descuento":
        train_groups, test_groups = train_discount, test_discount
    else:
        train_groups = train.country.astype(str) + train_discount.astype(str)
        test_groups = test.country.astype(str) + test_discount.astype(str)
    delta = np.zeros(len(test))
    for value in test_groups.unique():
        rows = train_groups.eq(value)
        selected = test_groups.eq(value)
        if rows.any():
            model = GradientBoostingRegressor(n_estimators=80, learning_rate=.04, max_depth=int(leaf), min_samples_leaf=8, random_state=17)
            model.fit(x[rows], target[rows])
            delta[selected] = model.predict(z[selected]) - target[rows].mean()
    output = base.prediction + float(strength) * pred[:, 0] * delta
    assert np.isfinite(output).all() and (output > 0).all()
    base.assign(prediction=output).to_csv(folder / (name + "_Alberto_Conesa.csv"), index=False)





