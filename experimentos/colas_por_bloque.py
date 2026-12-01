"""Correcciones de extremo alto o bajo por familias de atributos."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from probabilidad_cola import corrections
from calibracion_rondas import data


def run(root,parent,specs):
    train,test,folds,pred=data(root)
    folder=root/'submissions'
    base=pd.read_csv(folder/(parent+'_Alberto_Conesa.csv'))
    assert base.id.equals(test.id)
    for spec in specs:
        name,tail,q,weight,fields=spec.split(':')
        sign={'alta':1,'baja':-1}[tail]
        ratio=sign*train.price.to_numpy()/folds[:,0]
        shift=corrections(train,test,ratio,np.quantile(ratio,float(q)),fields.split(','))
        prices=base.prediction+sign*float(weight)*pred[:,0]*shift
        assert np.isfinite(prices).all() and (prices>0).all()
        pd.DataFrame({'id':test.id,'prediction':prices}).to_csv(folder/(name+'_Alberto_Conesa.csv'),index=False)


if __name__=='__main__':
    run(Path(sys.argv[1]),sys.argv[2],sys.argv[3:])
