"""Regresión de precios con ponderación por composición del test o por varianza."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge, TweedieRegressor
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
from niveles_precio import design


def run(root, parent, methods):
    train, test = (pd.read_csv(root/'data/raw'/name) for name in ['train.csv','test.csv'])
    folder = root/'submissions'
    base = pd.read_csv(folder/(parent+'_Alberto_Conesa.csv'))
    assert base.id.equals(test.id)
    x, z = design(train,test)
    scaler = StandardScaler().fit(x)
    x, z = scaler.transform(x), scaler.transform(z)
    domain = LogisticRegression(C=.15).fit(np.vstack([x,z]),np.r_[np.zeros(len(x)),np.ones(len(z))])
    odds = np.exp(domain.decision_function(x))*len(x)/len(z)
    weights = np.clip(odds,.4,2.5)
    y = train.price.to_numpy()
    for method, strength, name in methods:
        if method == 'gamma':
            model = TweedieRegressor(power=2,alpha=.003,link='log',max_iter=900)
            estimate = model.fit(x,y,sample_weight=weights).predict(z)
        else:
            model = Ridge(alpha=30).fit(x,np.log(y),sample_weight=weights)
            ratio = y/np.exp(model.predict(x))
            if method == 'transporte':
                group = train.assign(w=weights,wr=weights*ratio).groupby('brand')[['w','wr']].sum()
                estimate = np.exp(model.predict(z))*test.brand.map(group.wr/group.w).to_numpy()
            elif method == 'varianza':
                # Ajuste de cuasi-verosimilitud en euros con varianza proporcional al precio elevado a 1,5.
                model = TweedieRegressor(power=1.5,alpha=.01,link='log',max_iter=900)
                estimate = model.fit(x,y).predict(z)
            else:
                raise ValueError(method)
        prediction = base.prediction + float(strength)*(estimate-base.prediction)
        assert np.isfinite(prediction).all() and (prediction>0).all()
        pd.DataFrame({'id':test.id,'prediction':prediction}).to_csv(folder/(name+'_Alberto_Conesa.csv'),index=False)


if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('parent')
    p.add_argument('variant',nargs='+',help='metodo,peso,nombre')
    args=p.parse_args()
    with threadpool_limits(limits=2):
        run(args.root,args.parent,[v.split(',') for v in args.variant])
