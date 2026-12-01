"""Regresión parcialmente agrupada de los errores OOF en escala relativa."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import OneHotEncoder, SplineTransformer
from threadpoolctl import threadpool_limits
from calibracion_rondas import data


def correction(train,test,folds,pred,group,variables):
    enc = OneHotEncoder(handle_unknown='ignore',sparse_output=False)
    a = enc.fit_transform(train[[group]].fillna('Missing'))
    b = enc.transform(test[[group]].fillna('Missing'))
    def extract(d):
        v=d[variables].copy()
        if 'weight_kg' in v:
            v['weight_kg']=np.log(v.weight_kg)
        if 'reviews' in v:
            v['reviews']=np.log1p(v.reviews)
        return v
    transform = SplineTransformer(n_knots=3, degree=2, knots='quantile', extrapolation='constant')
    x = transform.fit_transform(extract(train))
    z = transform.transform(extract(test))
    def cross(onehot,values):
        terms = (onehot[:,:,None]*values[:,None,:]).reshape(len(onehot),-1)
        return np.column_stack([values,terms])
    base = folds[:,0]
    target = train.price.to_numpy()/base-1
    weights = np.clip(base/np.median(base),.5,3)**1.5
    model = Ridge(alpha=175).fit(cross(a,x),target,sample_weight=weights)
    return pred[:,0]*model.predict(cross(b,z))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('root',type=Path)
    parser.add_argument('parent')
    parser.add_argument('specs',nargs='+',help='nombre:grupo:variables separadas por coma:peso')
    args=parser.parse_args()
    with threadpool_limits(limits=2):
        train,test,folds,pred=data(args.root)
        folder=args.root/'submissions'
        base=pd.read_csv(folder/(args.parent+'_Alberto_Conesa.csv'))
        assert base.id.equals(test.id)
        for spec in args.specs:
            name,group,variables,strength=spec.split(':')
            delta=correction(train,test,folds,pred,group,variables.split(','))
            prices=base.prediction+float(strength)*delta
            assert np.isfinite(prices).all() and (prices>0).all()
            pd.DataFrame({'id':test.id,'prediction':prices}).to_csv(folder/(name+'_Alberto_Conesa.csv'),index=False)
