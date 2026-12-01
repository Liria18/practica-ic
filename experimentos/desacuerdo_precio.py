"""Tres comparaciones contra desacuerdo_componentes; evaluación oficial en Presencial."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold
from sklearn.preprocessing import OneHotEncoder
from threadpoolctl import threadpool_limits
from tres_ajustes import components


def severity(train, valid, ratio, flag, typical, new_typical):
    # Dos niveles de precio típico por gama, con 35 observaciones equivalentes de regularización.
    centers = pd.Series(typical, index=train.index).groupby(train.brand_tier).median()
    high = typical > train.brand_tier.map(centers)
    old = ratio[flag].groupby(train.brand[flag]).mean()
    errors = ratio - train.brand.map(old)
    groups = errors[flag].groupby([train.brand_tier[flag], high[flag]]).agg(['sum', 'count'])
    index = pd.MultiIndex.from_arrays([valid.brand_tier, new_typical > valid.brand_tier.map(centers)])
    return (groups['sum'] / (groups['count']+35)).reindex(index).fillna(0).to_numpy()


def run(root):
    train = pd.read_csv(root/'data/raw/train.csv')
    test = pd.read_csv(root/'data/raw/test.csv')
    folder = root/'submissions'
    def read(name):
        frame = pd.read_csv(folder/(name+'_Alberto_Conesa.csv'))
        assert frame.id.equals(test.id) and test.id.is_unique
        return frame.prediction.to_numpy()
    base = read('umbral_por_gama')
    winner = read('desacuerdo_componentes')
    specialist = read('especialista_categoria_peso')
    folds = np.empty((len(train), 4))
    splits = list(KFold(5, shuffle=True, random_state=42).split(train))
    for a, b in splits:
        folds[b] = components(train.iloc[a], train.iloc[b])
    pred = components(train, test)
    np.testing.assert_allclose(pred[:, 0], base, rtol=1e-7)
    enc = OneHotEncoder(sparse_output=False).fit(train[['category']])
    def differences(rows, products):
        cats = enc.transform(products[['category']])
        tree, tail = rows[:, 2:].T
        return np.column_stack([tree, tail, cats*tree[:, None], cats*tail[:, None]])
    x, z = differences(folds, train), differences(pred, test)
    residual = train.price.to_numpy() - folds[:, 0]
    def adjust(a, inputs):
        scale = max(1, np.std(x[a]))
        weights = Ridge(alpha=800, fit_intercept=False).fit(x[a]/scale, residual[a])
        return .5*weights.predict(inputs/scale)
    cross = folds[:, 0].copy()
    for a, b in splits:
        cross[b] += adjust(a, x[b])
    np.testing.assert_allclose(base+adjust(np.arange(len(train)), z), winner, rtol=1e-7)
    low, high = np.quantile(cross, [.25, .9])
    def price_terms(prices, gaps):
        level = np.clip((prices-low)/(high-low), 0, 1)-.5
        return gaps * level[:, None]
    terms = price_terms(cross, folds[:, 2:])
    scale = max(1, terms.std())
    model = Ridge(alpha=800, fit_intercept=False).fit(terms/scale, train.price-cross)
    tail_adjustment = components(train, test, severity)
    revised = pred.copy()
    revised[:, 3] += tail_adjustment
    revised_weights = adjust(np.arange(len(train)), differences(revised, test))
    severity_prices = base + revised_weights + .3*tail_adjustment
    variants = {
        'desacuerdo_especialista': winner + (specialist-base),
        'desacuerdo_por_precio': winner + .5*model.predict(price_terms(winner, pred[:, 2:])/scale),
        'severidad_por_precio': severity_prices,
    }
    for name, prices in variants.items():
        assert np.isfinite(prices).all() and (prices > 0).all()
        pd.DataFrame({'id':test.id, 'prediction':prices}).to_csv(folder/(name+'_Alberto_Conesa.csv'), index=False)


if __name__ == '__main__':
    with threadpool_limits(limits=2):
        run(Path(sys.argv[1]))
