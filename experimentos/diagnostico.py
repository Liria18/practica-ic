"""Diagnóstico de datos y de predicciones históricas fuera de muestra. No envía predicciones."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import ks_2samp
from sklearn.model_selection import KFold
from sklearn.linear_model import Ridge
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler
from catboost import CatBoostClassifier
from threadpoolctl import threadpool_limits
from niveles_precio import design

def gate(d):
    """Probabilidades fuera de muestra con la definición de cola del modelo ganador."""
    y = np.log(d.price.to_numpy())
    proba = np.empty(len(d))
    real = np.zeros(len(d), dtype=bool)
    magnitude = np.empty(len(d))
    for a,b in KFold(5, shuffle=True, random_state=42).split(d):
        train, valid = d.iloc[a], d.iloc[b]
        x,z = design(train,valid)
        model = Ridge(alpha=.35).fit(x,y[a])
        for _ in range(3):
            residual = y[a]-model.predict(x)
            model.fit(x,y[a],sample_weight=np.minimum(1,.28/np.maximum(abs(residual),1e-6)))
        ratio = pd.Series(np.exp(y[a]-model.predict(x)), index=train.index)
        thresholds = ratio.groupby(train.brand_tier).quantile((ratio<=1.65).mean())
        flag = ratio>train.brand_tier.map(thresholds)
        clf = CatBoostClassifier(iterations=220,depth=3,learning_rate=.035,verbose=False,
                                 thread_count=3,allow_writing_files=False,random_seed=42)
        clf.fit(x,flag)
        proba[b] = clf.predict_proba(z)[:,1]
        magnitude[b] = np.exp(y[b]-model.predict(z))
        real[b] = magnitude[b]>valid.brand_tier.map(thresholds).to_numpy()
    return proba,real,magnitude

def main(train_file,test_file,oof_file,folder):
    folder.mkdir(parents=True,exist_ok=True)
    train,test = pd.read_csv(train_file),pd.read_csv(test_file)
    oof = pd.read_csv(oof_file)
    d = train.merge(oof[['id','price','oof']],on=['id','price'],validate='one_to_one')
    assert len(d)==len(train) and test.id.is_unique
    cols = test.columns.drop('id').tolist()
    num = ['weight_kg','rating','reviews','shipping_cost','margin','discount']
    print('duplicados', train.duplicated(cols).sum(),test.duplicated(cols).sum(),'ids compartidos',len(set(d.id)&set(test.id)))
    print('fichas compartidas',len(train.merge(test,on=cols)))
    print('price',d.price.quantile([0,.1,.25,.5,.75,.9,.95,.99,1]).round(2).to_dict())
    d['error'] = d.price-d.oof
    d['sq'] = d.error**2
    d['abs'] = d.error.abs()
    proba,real,ratio = gate(d)
    d['cola'] = real
    d['riesgo'] = proba
    print('cola',real.sum(),'auc',roc_auc_score(real,proba),'ap',average_precision_score(real,proba),'ratio extremos',np.quantile(ratio[real],[.25,.5,.75,.95]))
    groups = []
    profile = []
    def describe(name, series):
        for label,g in d.groupby(series,observed=True,dropna=False):
            groups.append([name,str(label),len(g),g.price.mean(),g.error.mean(),g['abs'].mean(),np.sqrt(g.sq.mean()),100*g.sq.sum()/d.sq.sum(),100*(g['abs']>=50).mean(),100*g.cola.mean()])
    for c in cols:
        s,t = train[c],test[c]
        if c in num:
            lo,hi=s.min(),s.max()
            distance=ks_2samp(s,t).statistic
            unseen=((t<lo)|(t>hi)).sum()
            describe(c,pd.qcut(d[c],4,duplicates='drop'))
            med=(s.median(),t.median())
        else:
            freq=s.fillna('Ausente').value_counts(normalize=True)
            freq2=t.fillna('Ausente').value_counts(normalize=True)
            distance=freq.subtract(freq2,fill_value=0).abs().sum()/2
            unseen=(~t.fillna('Ausente').isin(s.fillna('Ausente'))).sum()
            describe(c,d[c].fillna('Ausente'))
            med=('','')
        profile.append([c,s.nunique(),s.isna().sum(),t.isna().sum(),*med,distance,unseen])
    dfp=pd.DataFrame(profile,columns=['variable','valores_train','ausentes_train','ausentes_test','mediana_train','mediana_test','distancia_KS_o_TV','test_fuera_de_soporte'])
    dfp.to_csv(folder/'perfil.csv',index=False,float_format='%.5f')
    print(dfp.to_string(index=False))
    describe('precio_estimado',pd.qcut(d.oof,10))
    describe('riesgo_extremo_estimado',pd.qcut(d.riesgo,10))
    describe('precio_real',pd.qcut(d.price,10))
    describe('es_extremo',d.cola)
    describe('error_extremo',d['abs']>=100)
    metrics=pd.DataFrame(groups,columns=['variable','grupo','n','precio_medio','sesgo_real_menos_pred','MAE','RMSE_diagnostico','porcentaje_SSE','porcentaje_fallos_50','porcentaje_extremos'])
    metrics.to_csv(folder/'segmentos.csv',index=False,float_format='%.4f')
    print(metrics[metrics.variable.isin(['brand_tier','category','es_extremo','precio_estimado','riesgo_extremo_estimado'])].round(2).to_string(index=False))
    ordered=d.sort_values('sq',ascending=False)
    for n in [8,40,80,400,800]:
        part=ordered.head(n)
        print('peores',n,'SSE',part.sq.sum()/d.sq.sum(),'infra',sum(part.error>0))
    print('errores totales',d.error.mean(),d['abs'].mean(),(d['abs']>=50).sum())
    for mask in [d.error>0,d.error>=100,d.error<=-100,d.oof>=d.oof.quantile(.9),real]:
        print('grupo',mask.sum(),'SSE',d.sq[mask].sum()/d.sq.sum())
    idx=np.argsort(-proba)[:800]
    print('top gate',real[idx].sum(),real.sum(),len(idx),'extremos reales p>=.1',sum(proba>=.1))
    print('spearman precio y abs residual',d[num+['price','abs']].corr(method='spearman')[['price','abs']].round(3))
    # Vecinos únicos de la misma marca y categoría, con distancia en seis variables estandarizadas.
    transformed=d[num].copy()
    transformed['weight_kg']=np.log(transformed.weight_kg)
    transformed['reviews']=np.log1p(transformed.reviews)
    x=StandardScaler().fit_transform(transformed)
    pairs={}
    for _,g in d.groupby(['brand','category']):
        dist,ii=NearestNeighbors(n_neighbors=2).fit(x[g.index]).kneighbors(x[g.index])
        for j, (distance,k) in enumerate(zip(dist[:,1],ii[:,1])):
            if j!=k:
                pair=tuple(sorted((g.index[j],g.index[k])))
                pairs[pair]=distance
    near=sorted(pairs,key=pairs.get)[:int(len(pairs)*.1)]
    left,right=np.array(near).T
    gap=np.abs(d.price.to_numpy()[left]-d.price.to_numpy()[right])
    print('vecinos',len(near),'gap',np.quantile(gap,[.25,.5,.75,.9]),'pct>=50',np.mean(gap>=50))
    print('gamas por marca',train.groupby('brand').brand_tier.nunique().max())
    fig,axs=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    for field,label in [('sq','Error observado'),('oof','Precio estimado'),('riesgo','Probabilidad estimada de extremo')]:
        curve=np.r_[0,d.sort_values(field,ascending=False).sq.cumsum().to_numpy()/d.sq.sum()*100]
        axs[0].plot(np.linspace(0,100,len(curve)),curve,label=label)
    axs[0].plot([0,100],[0,100],':',color='gray')
    axs[0].set(xlabel='Productos seleccionados (%)',ylabel='Error cuadrático acumulado (%)',title='Concentración del error')
    axs[0].legend(fontsize=7)
    a=metrics[metrics.variable=='precio_estimado']
    axs[1].bar(range(1,11),a.porcentaje_SSE,color='#267776')
    axs[1].set(xlabel='Decil de precio estimado (1 = más barato)',ylabel='Error cuadrático total (%)',title='Peso de cada decil en el error',xticks=range(1,11))
    fig.savefig(folder/'concentracion.png',dpi=150)
    plt.close(fig)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ['train_file','test_file','oof_file','folder']:
        parser.add_argument(arg,type=Path)
    with threadpool_limits(limits=2):
        main(**vars(parser.parse_args()))
