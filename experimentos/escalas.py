"""Genera variantes de la calibración suave usando errores de entrenamiento fuera de muestra."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

def generate(train_file, test_file, oof_file, base_file, output):
    labels = pd.read_csv(train_file)
    estimates = pd.read_csv(oof_file)[['id', 'oof']]
    train = labels.merge(estimates, on='id', validate='one_to_one')
    test = pd.read_csv(test_file)
    base = pd.read_csv(base_file)
    assert len(train) == len(labels) and test.id.is_unique and base.id.equals(test.id)
    error = train.price / train.oof - 1
    weight = train.oof / train.oof.median()
    keys = ['brand_tier', 'category']
    variants = ['escala_categoria', 'escala_asimetrica', 'escala_combinada', 'compresion_algebraica', 'suave_intenso', 'recentrado_marca']
    for variant in variants:
        clean = error.copy()
        for _, rows in train.groupby('brand_tier'):
            idx = rows.index
            r = error.loc[idx]
            center = r.median()
            delta = r - center
            spread = delta.abs().median()
            scale = pd.Series(spread, index=idx, dtype=float)
            if variant in ('escala_categoria', 'escala_combinada'):
                for _, group in rows.groupby('category'):
                    sample = delta.loc[group.index]
                    scale.loc[group.index] = (len(sample)*sample.abs().median() + 120*spread)/(len(sample)+120)
            if variant in ('escala_asimetrica', 'escala_combinada'):
                for mask in (delta < 0, delta >= 0):
                    tail = delta[mask].abs()
                    scale.loc[tail.index] *= tail.median()/max(spread, 1e-8)
            intensity = 1.5 if variant == 'suave_intenso' else 2.5
            scale = (intensity*scale/.67449).clip(lower=1e-8)
            z = delta / scale
            soft = z / np.sqrt(1+z*z) if variant == 'compresion_algebraica' else np.tanh(z)
            bounded = center + scale*soft
            restore = np.average(r-bounded, weights=weight.loc[idx])
            clean.loc[idx] = bounded + restore
            if variant == 'recentrado_marca':
                for _, brand in rows.groupby('brand'):
                    ix = brand.index
                    own = np.average(r.loc[ix]-bounded.loc[ix], weights=weight.loc[ix])
                    fraction = len(ix)/(len(ix)+120)
                    clean.loc[ix] += fraction*(own-restore)
        group = train.assign(w=weight, wr=weight*clean).groupby(keys)[['w','wr']].sum()
        factor = (group.wr/(group.w+120)).reindex(pd.MultiIndex.from_frame(test[keys])).fillna(0).to_numpy()
        pred = base.prediction*(1+factor)
        assert np.isfinite(pred).all() and (pred>0).all()
        pd.DataFrame({'id':test.id,'prediction':pred}).to_csv(output/(variant+'_Alberto_Conesa.csv'),index=False)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ['train_file','test_file','oof_file','base_file','output']:
        parser.add_argument(arg,type=Path)
    generate(**vars(parser.parse_args()))
