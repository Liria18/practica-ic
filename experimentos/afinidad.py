"""Transfiere correcciones obtenidas en entrenamiento a partir de la semejanza entre dominios."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import Ridge
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import OneHotEncoder, SplineTransformer
from threadpoolctl import threadpool_limits
from calibracion_rondas import data
from niveles_precio import design


def run(root,parent,prefix):
    train,test,folds,pred=data(root)
    folder=root/'submissions'
    base=pd.read_csv(folder/(parent+'_Alberto_Conesa.csv'))
    assert base.id.equals(test.id)
    x,z=design(train,test)
    all_x=np.vstack([x,z])
    labels=np.r_[np.zeros(len(x)),np.ones(len(z))]
    probabilities=np.empty(len(labels))
    for a,b in StratifiedKFold(5,shuffle=True,random_state=79).split(all_x,labels):
        classifier=HistGradientBoostingClassifier(max_iter=150,max_leaf_nodes=7,min_samples_leaf=80,l2_regularization=8)
        probabilities[b]=classifier.fit(all_x[a],labels[a]).predict_proba(all_x[b])[:,1]
    odds=np.clip(probabilities/(1-probabilities)*len(x)/len(z),.25,4)
    score, test_score=np.split(np.log(odds),[len(x)])
    residual=train.price.to_numpy()/folds[:,0]-1
    spline=SplineTransformer(n_knots=3,degree=2,extrapolation='constant',knots='quantile')
    smooth=spline.fit_transform(score[:,None])
    evaluate=spline.transform(test_score[:,None])
    specs=[('global',None),('canal','channel'),('categoria','category')]
    for suffix,key in specs:
        a,b=smooth,evaluate
        if key is not None:
            encoder=OneHotEncoder(sparse_output=False)
            cats=encoder.fit_transform(train[[key]])
            others=encoder.transform(test[[key]])
            a=np.column_stack([a,(a[:,:,None]*cats[:,None,:]).reshape(len(a),-1)])
            b=np.column_stack([b,(b[:,:,None]*others[:,None,:]).reshape(len(b),-1)])
        weight=np.clip(folds[:,0]/np.median(folds[:,0]),.35,3)**1.5
        model=Ridge(alpha=140).fit(a,residual,sample_weight=weight)
        output=base.prediction+pred[:,0]*model.predict(b)
        assert np.isfinite(output).all() and (output>0).all()
        pd.DataFrame({'id':test.id,'prediction':output}).to_csv(folder/(prefix+'_'+suffix+'_Alberto_Conesa.csv'),index=False)


if __name__=='__main__':
    with threadpool_limits(limits=2):
        run(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
