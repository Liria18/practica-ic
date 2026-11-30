"""Curvas de ajuste según magnitudes comerciales derivadas y sus interacciones."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from calibracion_rondas import data
from curvas_condicionales import correction


def features(d,p):
    d=d.copy()
    d['flete_unitario']=np.log1p(d.shipping_cost/(d.weight_kg+.15))
    d['flete_relativo']=100*d.shipping_cost/p
    d['margen_neto']=(1-d.discount)/(1-d.margin)
    d['margen_euros']=p*d.margin
    d['descuento_euros']=p*d.discount/(1-d.discount)
    d['reputacion']=np.log1p(d.reviews)*(d.rating-4)
    d['coste_estimado']=p*(1-d.margin)/(1-d.discount)
    d['precio_peso']=np.log(p/d.weight_kg)
    d['segmento_venta']=d.channel.astype(str)+'-'+d.is_promo.astype(str)
    return d


if __name__=='__main__':
    root=Path(sys.argv[1]);folder=root/'submissions'
    train,test,folds,pred=data(root)
    base=pd.read_csv(folder/(sys.argv[2]+'_Alberto_Conesa.csv'))
    assert base.id.equals(test.id)
    train=features(train,folds[:,0])
    test=features(test,pred[:,0])
    with threadpool_limits(limits=2):
        for spec in sys.argv[3:]:
            name,group,fields,strength=spec.split(':')
            delta=correction(train,test,folds,pred,group,fields.split(','))
            result=base.prediction+float(strength)*delta
            assert np.isfinite(result).all() and (result>0).all()
            pd.DataFrame({'id':test.id,'prediction':result}).to_csv(folder/(name+'_Alberto_Conesa.csv'),index=False)
