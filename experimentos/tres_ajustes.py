"""Tres modificaciones independientes de la entrega ganadora, sin calcular RMSE local."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from threadpoolctl import threadpool_limits

if __package__:
    from .niveles_precio import design
    from .referencia_diagnostico import predict, splines, interactions
else:
    from niveles_precio import design
    from referencia_diagnostico import predict, splines, interactions
from src.models import MezclaRegressor, lgbm_log, spline_log


def build_final_model():
    """Modelo del grupo con el que se construyó la base de Alberto (52,297 en CV).

    Se fija aquí para que la base no cambie aunque src.modelo cambie de modelo.
    """
    return MezclaRegressor(
        modelo_a=spline_log(n_knots=5, alpha=0.3, smearing="brand"),
        modelo_b=lgbm_log(n_estimators=800, learning_rate=0.04, num_leaves=3, min_child_samples=20,
                          colsample_bytree=0.7, reg_lambda=5),
        peso=0.85,
    )
from src.preprocessing import add_features


def calibration(train, valid):
    reference = pd.Series(index=train.index, dtype=float)
    for a, b in KFold(5, shuffle=True, random_state=42).split(train):
        fit, hold = train.iloc[a], train.iloc[b]
        reference.loc[hold.index] = (.85 * predict(fit, hold, splines, .5)
                                     + .15 * predict(fit, hold, interactions, 15))
    error = train.price / reference - 1
    weights = reference / reference.median()
    clean = error.copy()
    for _, tier in train.groupby('brand_tier'):
        ix = tier.index
        r = error.loc[ix]
        center = r.median()
        scale = max(1e-8, 2.5 * (r - center).abs().median() / .67449)
        bounded = center + scale * np.tanh((r - center) / scale)
        remainder = r - bounded
        restore = np.average(remainder, weights=weights.loc[ix])
        for _, brand in tier.groupby('brand'):
            j = brand.index
            local = np.average(remainder.loc[j], weights=weights.loc[j])
            clean.loc[j] = bounded.loc[j] + restore + len(j)/(len(j)+120)*(local-restore)
    keys = ['brand_tier', 'category']
    group = train.assign(w=weights, wr=weights*clean).groupby(keys)[['w', 'wr']].sum()
    return 1 + (group.wr/(group.w+120)).reindex(pd.MultiIndex.from_frame(valid[keys])).fillna(0).to_numpy()


def components(train, valid, severity=None):
    # Segunda mitad: precio contrafactual con descuento cero y promoción desactivada.
    v = pd.concat([valid, valid.assign(discount=0., is_promo=0)], ignore_index=True)
    def features(d):
        return add_features(d.drop(columns=['price', 'id'], errors='ignore'))
    model = build_final_model().fit(features(train), train.price.to_numpy())
    z = features(v)
    spline, tree = model.a_.predict(z), model.b_.predict(z)
    x, z = design(train, v)
    y = np.log(train.price.to_numpy())
    core = Ridge(alpha=.35).fit(x, y)
    for _ in range(3):
        core.fit(x, y, sample_weight=np.minimum(1, .28/np.maximum(abs(y-core.predict(x)), 1e-6)))
    ratio = pd.Series(np.exp(y-core.predict(x)), index=train.index)
    threshold = ratio.groupby(train.brand_tier).transform('quantile', q=(ratio <= 1.65).mean())
    flag = ratio > threshold
    classifier = CatBoostClassifier(iterations=220, depth=3, learning_rate=.035,
                                    thread_count=3, verbose=False, allow_writing_files=False, random_seed=42)
    probabilities = classifier.fit(x, flag).predict_proba(z)
    means = ratio.groupby([train.brand, flag]).mean().unstack().reindex(columns=classifier.classes_)
    tail = np.exp(core.predict(z)) * (probabilities * means.reindex(v.brand).to_numpy()).sum(axis=1)
    factor = calibration(train, valid)
    n = len(valid)
    base = (.595*spline + .105*tree + .3*tail) * np.tile(factor, 2)
    if severity is not None:
        delta = severity(train, valid, ratio, flag, core.predict(x), core.predict(z)[:n])
        tail_delta = factor * np.exp(core.predict(z)[:n]) * probabilities[:n, 1] * delta
        return tail_delta
    return np.column_stack([base[:n], base[n:], factor*(tree[:n]-spline[:n]), factor*(tail[:n]-spline[:n])])


def run(root):
    source, output = root/'data/raw', root/'submissions'
    train, test = [pd.read_csv(source/name) for name in ['train.csv', 'test.csv']]
    control = pd.read_csv(output/'umbral_por_gama_Alberto_Conesa.csv')
    assert test.id.is_unique and test.id.equals(control.id)
    folds = np.empty((len(train), 4))
    for a, b in KFold(5, shuffle=True, random_state=42).split(train):
        folds[b] = components(train.iloc[a], train.iloc[b])
    predictions = components(train, test)
    np.testing.assert_allclose(predictions[:, 0], control.prediction, rtol=1e-7)
    def encode(col):
        enc = OneHotEncoder(sparse_output=False, handle_unknown='ignore').fit(train[[col]])
        return enc.transform(train[[col]]), enc.transform(test[[col]])
    cats, channels = encode('category'), encode('channel')
    limits = np.quantile(folds[:, 0], [.8, .95])
    records = []
    for i, (d, cols) in enumerate([(train, folds), (test, predictions)]):
        base, ordinary, tree_gap, tail_gap = cols.T
        weight = np.log(d.weight_kg.to_numpy())
        features = np.column_stack([np.ones(len(d)), weight, d.shipping_cost, base/100])
        specialist = (cats[i][:, :, None] * features[:, None, :]).reshape(len(d), -1)
        gate = np.clip((base-limits[0])/(limits[1]-limits[0]), 0, 1)
        discount = d.discount.to_numpy()
        modifiers = np.column_stack([discount, discount**2, d.is_promo, discount*d.is_promo])
        promo = (channels[i][:, :, None] * modifiers[:, None, :]).reshape(len(d), -1)
        disagreement = np.column_stack([tree_gap, tail_gap, cats[i]*tree_gap[:, None], cats[i]*tail_gap[:, None]])
        records.append((specialist, gate, ordinary, promo, disagreement))
    x, g, ordinary, promo, disagreement = records[0]
    z, gate, typical, offers, gaps = records[1]
    residual = train.price.to_numpy()-folds[:, 0]
    scaler = StandardScaler().fit(x)
    specialist = Ridge(alpha=300).fit(scaler.transform(x), residual, sample_weight=g)
    # Ajuste fraccional del precio sin oferta, con efecto nulo para descuento y promoción cero.
    promo_model = Ridge(alpha=2, fit_intercept=False).fit(promo, train.price/ordinary-1)
    # Coeficientes sobre diferencias: cada cambio redistribuye el peso entre componentes.
    scale = max(1, np.std(disagreement))
    weights = Ridge(alpha=800, fit_intercept=False).fit(disagreement/scale, residual)
    base = control.prediction.to_numpy()
    variants = {
        'especialista_categoria_peso': base + .5*gate*specialist.predict(scaler.transform(z)),
        'efecto_promocion': .75*base + .25*typical*(1+promo_model.predict(offers)),
        'desacuerdo_componentes': base + .5*weights.predict(gaps/scale),
    }
    for name, result in variants.items():
        assert np.isfinite(result).all() and (result > 0).all()
        pd.DataFrame({'id': test.id, 'prediction': result}).to_csv(output/(name+'_Alberto_Conesa.csv'), index=False)


if __name__ == '__main__':
    with threadpool_limits(limits=2):
        run(Path(sys.argv[1]))
