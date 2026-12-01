"""Correcciones de cola por razón de verosimilitudes marginales suavizadas."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

from threadpoolctl import threadpool_limits
from calibracion_rondas import data


def corrections(d,t,ratio,threshold,variables):
    extreme=ratio>threshold
    prior=extreme.mean()
    logodds=np.zeros(len(t))
    for key in variables:
        if pd.api.types.is_numeric_dtype(d[key]) and d[key].nunique()>8:
            edges=np.unique(np.quantile(d[key],np.linspace(.1,.9,9)))
            group=np.digitize(d[key],edges)
            dest=np.digitize(t[key],edges)
        else:
            group=d[key].fillna('Missing').to_numpy()
            dest=t[key].fillna('Missing').to_numpy()
        summary=pd.Series(extreme).groupby(group).agg(['sum','count'])
        rate=(summary['sum']+100*prior)/(summary['count']+100)
        odds=np.log(rate/(1-rate))-np.log(prior/(1-prior))
        logodds+=odds.reindex(dest).fillna(0).to_numpy()
    scores=1/(1+np.exp(-np.log(prior/(1-prior))-.65*logodds))
    return (scores-prior)*(ratio[extreme].mean()-ratio[~extreme].mean())


if __name__=='__main__':
    root=Path(sys.argv[1]); folder=root/'submissions'
    train,test,folds,pred=data(root)
    base=pd.read_csv(folder/(sys.argv[2]+'_Alberto_Conesa.csv'))
    assert base.id.equals(test.id)
    ratio=train.price.to_numpy()/folds[:,0]
    with threadpool_limits(limits=2):
        for name,pct,keys in [
            ('comercial',.96,['discount','channel','is_promo','margin','season']),
            ('producto',.96,['brand','category','material','weight_kg','reviews','rating']),
            ('doble',.90,['shipping_cost','margin','rating','reviews','brand_tier','category','channel'])]:
            limit=np.quantile(ratio,pct)
            shift=corrections(train,test,ratio,limit,keys)
            if name=='doble':
                shift-=corrections(train,test,-ratio,np.quantile(-ratio,.90),keys)
            output=base.prediction+.65*pred[:,0]*shift
            assert np.isfinite(output).all() and (output>0).all()
            pd.DataFrame({'id':test.id,'prediction':output}).to_csv(folder/(sys.argv[3]+'_'+name+'_Alberto_Conesa.csv'),index=False)
