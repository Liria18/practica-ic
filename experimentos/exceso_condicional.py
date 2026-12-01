"""Estima la contribución esperada de los excesos de precio mediante splines regularizados."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from threadpoolctl import threadpool_limits
from magnitudes import features
from superficies import surface
from calibracion_rondas import data


def excess(train,test,ratio,weights,columns,quantile,sign):
    oriented=sign*ratio
    cutoff=pd.Series(oriented).groupby(train.brand_tier).quantile(quantile)
    target=np.maximum(oriented-train.brand_tier.map(cutoff).to_numpy(),0)
    prior=pd.Series(target).groupby(train.brand_tier).mean()
    centered=target-train.brand_tier.map(prior)
    predictors,future=surface(train,test,columns)
    model=Ridge(alpha=65,fit_intercept=False).fit(predictors,centered,sample_weight=weights)
    # La magnitud esperada del exceso no puede ser negativa.
    return sign*np.maximum(model.predict(future),-test.brand_tier.map(prior).to_numpy())


if __name__=='__main__':
    root=Path(sys.argv[1]); dest=root/'submissions'
    train,test,folds,pred=data(root)
    base=pd.read_csv(dest/(sys.argv[2]+'_Alberto_Conesa.csv'))
    assert base.id.equals(test.id)
    train,test=features(train,folds[:,0]),features(test,pred[:,0])
    ratios=train.price.to_numpy()/folds[:,0]
    weights=np.clip(folds[:,0]/np.median(folds[:,0]),.4,3)
    with threadpool_limits(limits=2):
        for spec in sys.argv[3:]:
            name,c1,c2,q,sign,power=spec.split(':')
            delta=excess(train,test,ratios,weights,[c1,c2],float(q),int(sign))
            output=base.prediction+float(power)*pred[:,0]*delta
            assert np.isfinite(output).all() and (output>0).all()
            pd.DataFrame({'id':test.id,'prediction':output}).to_csv(dest/(name+'_Alberto_Conesa.csv'),index=False)
