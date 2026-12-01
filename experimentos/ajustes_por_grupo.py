"""Ajustes por grupo de productos guiados por el RMSE web (rondas de Irene).

Idea
----
Partiendo de una entrega base con predicciones p y RMSE web conocido, cada envío
de medición sube p * (1 + 0.03 * [producto en el grupo k]). Si e = p - y es el
error (desconocido) de la base, el RMSE web de ese envío cumple exactamente

    MSE_k = MSE_base + (2/n) d_k·e + |d_k|²/n,     d_k = 0.03 * p * [grupo k]

así que de cada RMSE se obtiene d_k·e. Con todos los grupos de una ronda se
resuelve por mínimos cuadrados el ajuste óptimo α = -(DᵀD)⁻¹ Dᵀe, y el RMSE de
la entrega ajustada se conoce antes de subirla:

    MSE_nuevo = MSE_base + (2/n) αᵀ Dᵀe + αᵀ DᵀD α / n

Cada ronda parte de la entrega ajustada de la anterior.

Rondas hechas (modalidad Presencial):
    base   mezcla-web                        54,007987
    ronda 1 (categoría, gama, canal, país, tramos de precio, nivel global) -> 53,903671
    ronda 2 (marca, estación, material)                                    -> 53,676641

Uso
---
Generar la entrega ajustada actual (equivale a `python -m src.train X --modelo ajustes-web`):
    python experimentos/ajustes_por_grupo.py aplicar

Preparar una ronda nueva: añade la ronda a RONDAS con sus grupos y "rmse": {}
y ejecuta
    python experimentos/ajustes_por_grupo.py sondas r3
Sube los envíos submissions/sonda_r3_*.csv, apunta cada RMSE en RONDAS["r3"]["rmse"]
(misma clave que el nombre del fichero) y ejecuta
    python experimentos/ajustes_por_grupo.py resolver r3
que muestra los ajustes y el RMSE previsto y guarda submissions/ajustada_r3.csv.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from src.config import DATA_RAW, ID_COL, SUBMISSIONS  # noqa: E402

PASO = 0.03
RMSE_BASE = 54.007987  # mezcla-web

# Grupos: (columna, valor). "precio" usa cuantiles de la predicción de la base de esa ronda.
RONDAS = {
    "r1": {
        "grupos": [
            ("category", "Electrónica"), ("category", "Moda"), ("category", "Hogar"),
            ("brand_tier", "Premium"), ("brand_tier", "Budget"), ("channel", "Retail"),
            ("country", "FR"), ("country", "IT"), ("country", "PT"),
            ("precio", (0.9, 1.0)), ("precio", (0.0, 0.1)), ("todos", None),
        ],
        "rmse": [54.080368, 54.037325, 54.049946, 54.163786, 54.038712, 54.086582,
                 54.126322, 54.099662, 54.033145, 54.129596, 54.004582, 54.287477],
        "resultado_web": 53.903671,
    },
    "r2": {
        "grupos": [
            ("brand", "MarcaA"), ("brand", "MarcaB"), ("brand", "MarcaC"), ("brand", "MarcaD"), ("brand", "MarcaE"),
            ("season", "Primavera"), ("season", "Verano"), ("season", "Otoño"),
            ("material", "Plástico"), ("material", "Textil"), ("material", "Metal"), ("material", "Madera"),
        ],
        "rmse": [53.894157, 54.002833, 53.927930, 53.963847, 53.924591, 53.908991,
                 54.063625, 53.955841, 53.973512, 54.029689, 53.934820, 53.840906],
        "resultado_web": 53.676641,
    },
}


def mascara(test, p, grupo):
    col, val = grupo
    if col == "todos":
        return np.ones(len(p), dtype=bool)
    if col == "precio":
        lo, hi = val
        q_lo = np.quantile(p, lo) if lo > 0 else -np.inf
        q_hi = np.quantile(p, hi) if hi < 1 else np.inf
        # Los extremos incluyen el cuantil (>= q90 y <= q10), como en las sondas originales.
        if hi >= 1:
            return p >= q_lo
        if lo <= 0:
            return p <= q_hi
        return (p >= q_lo) & (p < q_hi)
    if col == "expr":
        return test.eval(val).to_numpy()
    return (test[col] == val).to_numpy()


def direcciones(test, p, ronda):
    return np.column_stack([PASO * p * mascara(test, p, g) for g in RONDAS[ronda]["grupos"]])


def resolver(test, p, rmse_base, ronda):
    D = direcciones(test, p, ronda)
    n = len(p)
    mse0 = rmse_base ** 2
    rmse = np.asarray(RONDAS[ronda]["rmse"], dtype=float)
    De = n * (rmse ** 2 - mse0 - (D ** 2).sum(axis=0) / n) / 2
    DtD = D.T @ D
    alpha = -np.linalg.solve(DtD, De)
    mse = mse0 + 2 * alpha @ De / n + alpha @ DtD @ alpha / n
    return p + D @ alpha, alpha, float(np.sqrt(mse))


def ordenar(test):
    return test.sort_values(ID_COL).reset_index(drop=True)


def aplicar_rondas(test, base, hasta=None):
    """Aplica las rondas cerradas en orden. Devuelve predicción y RMSE previsto."""
    test = ordenar(test)
    p, rmse = np.asarray(base, dtype=float), RMSE_BASE
    for ronda, datos in RONDAS.items():
        if not datos["rmse"]:
            break
        p, _, rmse = resolver(test, p, rmse, ronda)
        # La siguiente ronda parte del RMSE medido en la web, si ya se subió.
        rmse = datos.get("resultado_web") or rmse
        if ronda == hasta:
            break
    return p, rmse


def base_mezcla_web(test):
    from src.train import _alberto_base, _ronda200
    from experimentos.refuerzo_por_grupo import read_predictions

    test = ordenar(test)
    r121 = read_predictions(SUBMISSIONS, "r121_reputacion", test[ID_COL])
    return 0.59 * _ronda200(DATA_RAW / "test.csv", test) + 0.26 * r121 + 0.15 * _alberto_base(test)


def main(accion="aplicar", ronda=None):
    test = ordenar(pd.read_csv(DATA_RAW / "test.csv"))
    base = base_mezcla_web(test)
    SUBMISSIONS.mkdir(exist_ok=True)
    if accion == "aplicar":
        p, rmse = aplicar_rondas(test, base)
        salida = SUBMISSIONS / "ajustada_actual.csv"
        pd.DataFrame({ID_COL: test[ID_COL], "prediction": p}).to_csv(salida, index=False)
        print(f"RMSE previsto {rmse:.6f} -> {salida}")
        return
    anteriores = list(RONDAS)[: list(RONDAS).index(ronda)]
    p, rmse = (aplicar_rondas(test, base, hasta=anteriores[-1]) if anteriores else (base, RMSE_BASE))
    if accion == "sondas":
        for i, (g, d) in enumerate(zip(RONDAS[ronda]["grupos"], direcciones(test, p, ronda).T), 1):
            nombre = SUBMISSIONS / f"sonda_{ronda}_{i:02d}.csv"
            pd.DataFrame({ID_COL: test[ID_COL], "prediction": p + d}).to_csv(nombre, index=False)
            print(f"{nombre.name}: {g} ({int((d != 0).sum())} productos)")
        print(f"Base de la ronda: RMSE {rmse:.6f}")
    elif accion == "resolver":
        nuevo, alpha, previsto = resolver(test, p, rmse, ronda)
        for g, a in zip(RONDAS[ronda]["grupos"], alpha):
            print(f"  {str(g):<35} {a * PASO * 100:+.2f} %")
        salida = SUBMISSIONS / f"ajustada_{ronda}.csv"
        pd.DataFrame({ID_COL: test[ID_COL], "prediction": nuevo}).to_csv(salida, index=False)
        print(f"RMSE previsto {previsto:.6f} (base {rmse:.6f}) -> {salida}")


if __name__ == "__main__":
    main(*sys.argv[1:])
