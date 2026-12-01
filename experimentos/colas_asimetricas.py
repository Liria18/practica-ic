import sys
from pathlib import Path
import numpy as np
import pandas as pd
from probabilidad_cola import corrections
from calibracion_rondas import data

root=Path(sys.argv[1]); parent=sys.argv[2]; prefix=sys.argv[3]
train,test,folds,pred=data(root)
folder=root/'submissions'
base=pd.read_csv(folder/(parent+'_Alberto_Conesa.csv'))
assert base.id.equals(test.id)
ratio=train.price.to_numpy()/folds[:,0]
keys=['shipping_cost','margin','rating','reviews','brand_tier','category','channel']
for name,q,high,low in [('doble',.90,1.3,1.3),('baja',.90,0,1.3),('anchas',.8,.8,.8)]:
    up=corrections(train,test,ratio,np.quantile(ratio,q),keys)
    down=corrections(train,test,-ratio,np.quantile(-ratio,q),keys)
    output=base.prediction+pred[:,0]*(high*up-low*down)
    assert np.isfinite(output).all() and (output>0).all()
    pd.DataFrame({'id':test.id,'prediction':output}).to_csv(folder/(prefix+'_'+name+'_Alberto_Conesa.csv'),index=False)
