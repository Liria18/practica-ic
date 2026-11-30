"""Entrena el componente principal directamente en euros con pérdida Tweedie."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from niveles_precio import design

def run(train_file, test_file, artifacts, output):
    train, test = pd.read_csv(train_file), pd.read_csv(test_file)
    def get(name):
        df = pd.read_csv(artifacts / (name+'.csv'))
        assert test.id.is_unique and test.id.equals(df.id)
        return df.prediction.to_numpy()
    best = get('umbral_por_gama_Alberto_Conesa')
    old_core = get('splines_lightgbm_Alberto_Conesa')
    factor = get('recentrado_marca_Alberto_Conesa')/get('final_test67')
    x, z = design(train,test)
    units = train.price.median()
    # La potencia 1,5 admite varianza creciente con la media sin llegar a cuadrática.
    predictions = []
    for seed in (42, 113, 329):
        estimator = CatBoostRegressor(loss_function='Tweedie:variance_power=1.5',
                depth=3, iterations=1300, learning_rate=.03, l2_leaf_reg=12,
                random_seed=seed, thread_count=3, verbose=False, allow_writing_files=False)
        estimator.fit(x, train.price/units)
        predictions.append(units*estimator.predict(z,prediction_type='Exponent'))
    change = factor*.7*(np.mean(predictions,axis=0)-old_core)
    for name, weight in [('principal_tweedie',1.),('principal_hibrido',.5)]:
        p = best + weight*change
        assert np.isfinite(p).all() and (p>0).all()
        pd.DataFrame({'id':test.id,'prediction':p}).to_csv(output/(name+'_Alberto_Conesa.csv'), index=False)
        print(name,'distancia frente al umbral por gama',round(np.sqrt(np.mean((p-best)**2)),3))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for param in ['train_file','test_file','artifacts','output']:
        parser.add_argument(param,type=Path)
    run(**vars(parser.parse_args()))
