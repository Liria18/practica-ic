"""Sustituye el componente de precios extremos de una mezcla 70/30."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier
from sklearn.linear_model import Ridge
from sklearn.preprocessing import OneHotEncoder
from threadpoolctl import threadpool_limits

def design(train, test):
    cols = ['category', 'brand', 'material', 'season', 'country', 'channel']
    encoder = OneHotEncoder(handle_unknown='ignore', sparse_output=False)
    encoder.fit(train[cols].fillna('Missing'))
    def encode(d):
        x = np.column_stack([np.log(d.weight_kg), np.log1p(d.reviews)-4, d.rating-4,
                             d.shipping_cost-3, np.log1p(d.margin)-.24,
                             np.log1p(-d.discount)+.18, d.is_promo])
        return np.column_stack([encoder.transform(d[cols].fillna('Missing')), x,
                                x[:, :6]**2, np.log1p(d.weight_kg), d.weight_kg,
                                1/(1-d.margin), np.sqrt(d.reviews)])
    return encode(train), encode(test)

def run(train_file, test_file, artifacts, output):
    train, test = pd.read_csv(train_file), pd.read_csv(test_file)
    def read(name):
        csv = pd.read_csv(artifacts / name)
        assert csv.id.equals(test.id) and test.id.is_unique
        return csv.prediction.to_numpy()
    fixed = read('splines_lightgbm_Alberto_Conesa.csv')
    raw = read('final_test67.csv')
    calibration = read('recentrado_marca_Alberto_Conesa.csv') / raw
    x, v = design(train, test)
    y = np.log(train.price.to_numpy())
    model = Ridge(alpha=.35).fit(x, y)
    for _ in range(3):
        weights = np.minimum(1, .28 / np.maximum(np.abs(y-model.predict(x)), 1e-6))
        model.fit(x, y, sample_weight=weights)
    ratio = pd.Series(np.exp(y-model.predict(x)), index=train.index)
    typical = np.exp(model.predict(v))
    # Se conserva la frecuencia total de extremos del modelo de referencia.
    quantile = (ratio <= 1.65).mean()
    by_tier = ratio.groupby(train.brand_tier)
    upper = by_tier.transform('quantile', q=quantile)
    lower = by_tier.transform('quantile', q=.10)
    middle = by_tier.transform('quantile', q=.75)
    groups = {
        'control': (ratio > 1.65).astype(int),
        'umbral_por_gama': (ratio > upper).astype(int),
        'cuatro_niveles': (ratio > lower).astype(int)+(ratio > middle).astype(int)+(ratio > upper).astype(int),
    }
    for name, bins in groups.items():
        classifier = CatBoostClassifier(iterations=220, depth=3, learning_rate=.035,
            verbose=False, thread_count=3, allow_writing_files=False, random_seed=42)
        classifier.fit(x, bins)
        probabilities = classifier.predict_proba(v)
        means = ratio.groupby([train.brand, bins]).mean().unstack().reindex(columns=classifier.classes_)
        means = means.fillna(ratio.groupby(bins).mean()).reindex(test.brand).to_numpy()
        tail_prediction = typical * np.sum(probabilities * means, axis=1)
        prediction = .7*fixed + .3*tail_prediction
        if name == 'control':
            np.testing.assert_allclose(prediction, raw, rtol=1e-7)
            continue
        prediction *= calibration
        assert np.isfinite(prediction).all() and (prediction>0).all()
        pd.DataFrame({'id':test.id, 'prediction':prediction}).to_csv(output/(name+'_Alberto_Conesa.csv'), index=False)
    print('Percentil superior por gama:', round(100*quantile, 2))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for param in ['train_file', 'test_file', 'artifacts', 'output']:
        parser.add_argument(param, type=Path)
    with threadpool_limits(limits=2):
        run(**vars(parser.parse_args()))
