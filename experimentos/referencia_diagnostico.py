"""Reconstruye las predicciones históricas de entrenamiento usadas en el diagnóstico."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold
from sklearn.preprocessing import OneHotEncoder, SplineTransformer
from threadpoolctl import threadpool_limits

if __package__:
    from .niveles_precio import design
else:
    from niveles_precio import design


def splines(train, valid):
    def prepare(rows):
        x = rows.drop(columns=['id', 'price']).copy()
        x['material'] = x.material.fillna('Missing')
        x['weight_kg'] = np.log(x.weight_kg)
        x['reviews'] = np.log1p(x.reviews)
        return x

    x, z = prepare(train), prepare(valid)
    transform = ColumnTransformer([
        ('categories', OneHotEncoder(handle_unknown='ignore', sparse_output=False),
         list(x.select_dtypes(exclude='number').columns)),
        ('numeric', SplineTransformer(n_knots=5, knots='quantile', extrapolation='linear'),
         ['weight_kg', 'reviews', 'rating', 'margin', 'shipping_cost', 'discount']),
        ('promo', 'passthrough', ['is_promo']),
    ])
    return transform.fit_transform(x), transform.transform(z)


def interactions(train, valid):
    # design añade siete términos principales y diez transformaciones tras las categorías.
    def extend(matrix):
        categories = matrix[:, :-17]
        numeric = matrix[:, -17:-10]
        crossed = categories[:, :, None] * numeric[:, None, :]
        return np.column_stack([matrix, crossed.reshape(len(matrix), -1)])

    return tuple(extend(x) for x in design(train, valid))


def predict(train, valid, matrices, alpha):
    x, z = matrices(train, valid)
    model = Ridge(alpha=alpha).fit(x, np.log(train.price))
    ratios = train.price / np.exp(model.predict(x))
    factor = ratios.groupby(train.brand).mean()
    return np.exp(model.predict(z)) * valid.brand.map(factor).fillna(ratios.mean())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('train', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    data = pd.read_csv(args.train)
    result = data[['id', 'price']].copy()
    with threadpool_limits(limits=2):
        for a, b in KFold(5, shuffle=True, random_state=42).split(data):
            train, valid = data.iloc[a], data.iloc[b]
            result.loc[b, 'oof'] = (.85 * predict(train, valid, splines, .5)
                                    + .15 * predict(train, valid, interactions, 15))
    result.to_csv(args.output, index=False)
