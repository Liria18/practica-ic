"""Sitúa cada atributo en la distribución empírica de su grupo de entrenamiento."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from calibracion_rondas import data
from exceso_condicional import excess
from magnitudes import features


def ranks(train, rows, group, column):
    result = np.empty(len(rows))
    groups = train.groupby(group, dropna=False)[column]
    for key, positions in rows.groupby(group, dropna=False).indices.items():
        sample = np.sort(groups.get_group(key).to_numpy())
        values = rows.iloc[positions][column].to_numpy()
        left = np.searchsorted(sample, values, side='left')
        right = np.searchsorted(sample, values, side='right')
        result[positions] = (left + right) / (2 * len(sample))
    return result


if __name__ == '__main__':
    root = Path(sys.argv[1])
    folder = root/'submissions'
    train, test, folds, pred = data(root)
    base = pd.read_csv(folder/(sys.argv[2]+'_Alberto_Conesa.csv'))
    assert base.id.equals(test.id)
    train, test = features(train, folds[:, 0]), features(test, pred[:, 0])
    for rows, components in ((train, folds), (test, pred)):
        rows['diferencia_arbol'] = components[:, 2] / components[:, 0]
        rows['diferencia_cola'] = components[:, 3] / components[:, 0]
    ratio = train.price.to_numpy()/folds[:, 0]
    weights = np.clip(folds[:, 0]/np.median(folds[:, 0]), .4, 3)
    for spec in sys.argv[3:]:
        name, group, left, right, q, sign, weight = spec.split(':')
        if "+" in group:
            fields = group.split("+")
            for rows in (train, test):
                rows[group] = rows[fields].astype("string").fillna("<missing>").agg("|".join, axis=1)
        columns = []
        for column in (left, right):
            ranked = 'percentil_' + column
            train[ranked] = ranks(train, train, group, column)
            test[ranked] = ranks(train, test, group, column)
            columns.append(ranked)
        delta = excess(train, test, ratio, weights, columns, float(q), int(sign))
        output = base.prediction + float(weight)*pred[:, 0]*delta
        assert np.isfinite(output).all() and (output>0).all()
        pd.DataFrame({'id': test.id, 'prediction': output}).to_csv(folder/(name+'_Alberto_Conesa.csv'), index=False)
