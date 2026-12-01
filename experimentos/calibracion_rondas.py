"""Calcula correcciones agregadas con errores de entrenamiento fuera de muestra."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import KFold
from threadpoolctl import threadpool_limits
from tres_ajustes import components


def data(root):
    train = pd.read_csv(root/'data/raw/train.csv')
    test = pd.read_csv(root/'data/raw/test.csv')
    cache = root/'submissions/componentes_oof.npz'
    if cache.exists():
        with np.load(cache) as saved:
            assert np.array_equal(saved['ids'], train.id)
            return train, test, saved['folds'], saved['pred']
    folds = np.empty((len(train), 4))
    for a, b in KFold(5, shuffle=True, random_state=42).split(train):
        folds[b] = components(train.iloc[a], train.iloc[b])
    pred = components(train, test)
    np.savez(cache, ids=train.id, folds=folds, pred=pred)
    return train, test, folds, pred


def run(root, parent, method, strength, name):
    train, test, folds, pred = data(root)
    folder = root/'submissions'
    frame = pd.read_csv(folder/(parent+'_Alberto_Conesa.csv'))
    assert frame.id.equals(test.id)
    if method == 'sesgo_precio':
        cut = np.quantile(folds[:, 0], np.arange(.1, 1, .1))
        group, target = np.digitize(folds[:, 0], cut), np.digitize(pred[:, 0], cut)
    elif method == 'dispersion':
        # Grupos formados por la magnitud de la discrepancia relativa entre los componentes.
        delta_train = np.abs(folds[:, 2])/folds[:, 0]
        cut = np.quantile(delta_train, np.arange(.1, 1, .1))
        group, target = np.digitize(delta_train, cut), np.digitize(np.abs(pred[:, 2])/pred[:, 0], cut)
    else:
        cols = method.split('+')
        group = train[cols].fillna('Missing').astype(str).agg('|'.join, axis=1)
        target = test[cols].fillna('Missing').astype(str).agg('|'.join, axis=1)
    # Calibración de media en euros con contracción a cero.
    residual = train.price - folds[:, 0]
    sums = residual.groupby(group).agg(['sum','count'])
    shift = (sums['sum']/(sums['count']+150)).reindex(target).fillna(0).to_numpy()
    output = frame.prediction.to_numpy()+strength*shift
    assert np.isfinite(output).all() and (output>0).all()
    pd.DataFrame({'id':test.id,'prediction':output}).to_csv(folder/(name+'_Alberto_Conesa.csv'), index=False)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('root', type=Path)
    for arg in ['parent','method']:
        p.add_argument(arg)
    p.add_argument('strength',type=float)
    p.add_argument('name')
    with threadpool_limits(limits=2):
        run(**vars(p.parse_args()))
