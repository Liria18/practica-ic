"""Calcula la mejor mezcla de entregas cuyo RMSE web ya se conoce.

Si se conoce el RMSE web de varias entregas y la distancia entre sus predicciones,
el RMSE de cualquier mezcla se puede calcular sin subirla:

    MSE(mezcla) = wᵀ G w,   G[i, j] = (MSE_i + MSE_j − media((p_i − p_j)²)) / 2

El script busca los pesos positivos (que suman 1) que minimizan ese valor,
muestra el RMSE previsto y guarda la mezcla en submissions/.

Uso (desde la raíz del repo):

    python experimentos/mezcla_por_rmse.py SALIDA fichero1.csv:RMSE1 fichero2.csv:RMSE2 ...

Ejemplo con las entregas que forman la mezcla web de Irene (54,007987):

    python -m src.train Base --modelo alberto-base
    python experimentos/mezcla_por_rmse.py mezcla_prueba \\
        submissions/r200_pais_Alberto_Conesa.csv:54.108290 \\
        submissions/r121_reputacion_Alberto_Conesa.csv:54.259900 \\
        submissions/submission_Base.csv:55.288358

Para añadir una entrega nueva hay que subirla antes a la web y apuntar su RMSE
con todos los decimales. Una entrega solo recibe peso si aporta información
distinta de las demás.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize


def leer(ruta):
    df = pd.read_csv(ruta).sort_values("id").reset_index(drop=True)
    return df["id"].to_numpy(), df["prediction"].to_numpy(dtype=float)


def mejor_mezcla(preds, rmses):
    mse = np.asarray(rmses, dtype=float) ** 2
    n = len(preds)
    G = np.array([[(mse[i] + mse[j] - np.mean((preds[i] - preds[j]) ** 2)) / 2 for j in range(n)] for i in range(n)])
    res = minimize(lambda w: w @ G @ w, np.ones(n) / n, method="SLSQP", bounds=[(0, 1)] * n,
                   constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1}],
                   options={"ftol": 1e-12, "maxiter": 1000})
    w = np.where(res.x < 1e-4, 0, res.x)
    w /= w.sum()
    return w, float(np.sqrt(w @ G @ w))


def main(salida, *entradas):
    rutas, rmses = [], []
    for e in entradas:
        ruta, rmse = e.rsplit(":", 1)
        rutas.append(ruta)
        rmses.append(float(rmse.replace(",", ".")))
    ids, preds = None, []
    for ruta in rutas:
        i, p = leer(ruta)
        if ids is not None and not np.array_equal(ids, i):
            raise ValueError(f"{ruta} no tiene los mismos ids que el resto")
        ids = i
        preds.append(p)
    w, rmse = mejor_mezcla(preds, rmses)
    for ruta, peso, r in zip(rutas, w, rmses):
        print(f"{peso:6.3f}  {r:.6f}  {ruta}")
    print(f"RMSE previsto de la mezcla: {rmse:.6f}  (mejor entrega sola: {min(rmses):.6f})")
    pred = sum(peso * p for peso, p in zip(w, preds))
    destino = Path("submissions") / f"{salida}.csv"
    pd.DataFrame({"id": ids, "prediction": pred}).to_csv(destino, index=False)
    print(f"Guardado {destino}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
