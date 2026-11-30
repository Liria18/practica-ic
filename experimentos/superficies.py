"""Ajusta una superficie de residuos relativos por pares de variables continuas."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import SplineTransformer
from calibracion_rondas import data
from magnitudes import features


def surface(train, test, cols):
    matrices = []
    for key in cols:
        spline = SplineTransformer(n_knots=4, degree=2, knots='quantile', extrapolation='constant')
        matrices.append((spline.fit_transform(train[[key]]),spline.transform(test[[key]])))
    def cross(a,b):
        return (a[:,:,None]*b[:,None,:]).reshape(len(a),-1)
    return tuple(cross(a,b) for a,b in zip(*matrices))


if __name__=='__main__':
    root=Path(sys.argv[1]); dest=root/'submissions'
    train,test,folds,pred=data(root)
    base=pd.read_csv(dest/(sys.argv[2]+'_Alberto_Conesa.csv'))
    assert base.id.equals(test.id)
    train,test=features(train,folds[:,0]),features(test,pred[:,0])
    relative=train.price.to_numpy()/folds[:,0]-1
    weights=np.clip(folds[:,0]/np.median(folds[:,0]),.4,3)**1.5
    for spec in sys.argv[3:]:
        name,left,right,strength=spec.split(':')
        x,z=surface(train,test,[left,right])
        model=Ridge(alpha=90).fit(x,relative,sample_weight=weights)
        output=base.prediction+float(strength)*pred[:,0]*model.predict(z)
        assert np.isfinite(output).all() and (output>0).all()
        pd.DataFrame({'id':test.id,'prediction':output}).to_csv(dest/(name+'_Alberto_Conesa.csv'),index=False)
