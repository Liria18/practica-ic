"""Regresión del importe de cola por segmento con contracción de las curvas hacia la global."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import SplineTransformer, OneHotEncoder
from magnitudes import features
from calibracion_rondas import data


def segment_curve(train,test,ratio,group,feature,q,sign):
    oriented=sign*ratio
    cutoff=pd.Series(oriented).groupby(train.brand_tier).quantile(q)
    target=np.maximum(oriented-train.brand_tier.map(cutoff).to_numpy(),0)
    prior=pd.Series(target).groupby(train.brand_tier).mean()
    spline=SplineTransformer(n_knots=4,degree=2,knots='quantile',extrapolation='constant')
    enc=OneHotEncoder(sparse_output=False,handle_unknown='ignore')
    x=spline.fit_transform(train[[feature]])
    z=spline.transform(test[[feature]])
    a=enc.fit_transform(train[[group]].fillna('Missing'))
    b=enc.transform(test[[group]].fillna('Missing'))
    def combine(curve,indicators):
        cross=(curve[:,:,None]*indicators[:,None,:]).reshape(len(curve),-1)
        return np.column_stack([curve,cross])
    model=Ridge(alpha=90).fit(combine(x,a),target-train.brand_tier.map(prior))
    return sign*np.maximum(model.predict(combine(z,b)),-test.brand_tier.map(prior).to_numpy())


if __name__=='__main__':
    root=Path(sys.argv[1]);folder=root/'submissions'
    train,test,folds,pred=data(root)
    base=pd.read_csv(folder/(sys.argv[2]+'_Alberto_Conesa.csv'))
    assert base.id.equals(test.id)
    train,test=features(train,folds[:,0]),features(test,pred[:,0])
    for spec in sys.argv[3:]:
        name,group,feature,q,sign,weight=spec.split(':')
        delta=segment_curve(train,test,train.price.to_numpy()/folds[:,0],group,feature,float(q),int(sign))
        prices=base.prediction+float(weight)*pred[:,0]*delta
        assert np.isfinite(prices).all() and (prices>0).all()
        pd.DataFrame({'id':test.id,'prediction':prices}).to_csv(folder/(name+'_Alberto_Conesa.csv'),index=False)
