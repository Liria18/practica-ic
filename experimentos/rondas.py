"""Genera una variante por ejecución desde una entrega previa, sin puntuación local."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.kernel_approximation import Nystroem
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
from niveles_precio import design


def run(root, parent, method, strength, name):
    folder = root / 'submissions'
    train = pd.read_csv(root / 'data/raw/train.csv')
    test = pd.read_csv(root / 'data/raw/test.csv')
    def read(stem):
        frame = pd.read_csv(folder / (stem + '_Alberto_Conesa.csv'))
        assert frame.id.equals(test.id) and test.id.is_unique
        return frame.prediction.to_numpy()

    base = read(parent)
    if method == 'ponderacion':
        change = read('desacuerdo_componentes') - read('umbral_por_gama')
    elif method == 'especialista':
        change = read('especialista_categoria_peso') - read('umbral_por_gama')
    else:
        x, z = design(train, test)
        core = Ridge(alpha=.35).fit(x, np.log(train.price))
        expected = np.exp(core.predict(x))
        typical = np.exp(core.predict(z))
        ratio = train.price.to_numpy() / expected
        if method == 'distribucion':
            forest = ExtraTreesRegressor(n_estimators=240, min_samples_leaf=50,
                                         max_features=.75, random_state=471, n_jobs=3)
            multiplier = forest.fit(x, ratio).predict(z)
        elif method == 'kernel':
            scaler = StandardScaler().fit(x)
            kernel = Nystroem(gamma=.012, n_components=600, random_state=471)
            features = kernel.fit_transform(scaler.transform(x))
            multiplier = Ridge(alpha=4).fit(features, ratio).predict(kernel.transform(scaler.transform(z)))
        else:
            raise ValueError(method)
        change = typical * multiplier - base
    prediction = base + strength * change
    assert np.isfinite(prediction).all() and (prediction > 0).all()
    pd.DataFrame({'id':test.id, 'prediction':prediction}).to_csv(folder/(name+'_Alberto_Conesa.csv'),index=False)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('root', type=Path)
    for arg in ['parent', 'method']:
        p.add_argument(arg)
    p.add_argument('strength', type=float)
    p.add_argument('name')
    with threadpool_limits(limits=2):
        run(**vars(p.parse_args()))
