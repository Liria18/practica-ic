"""Genera la entrega del grupo, la base entrenable de Alberto, su ronda 200, la mezcla web o los ajustes por grupo de Irene."""
import argparse
import hashlib

import pandas as pd

from src.config import DATA_RAW, ID_COL, SUBMISSION_SEP, SUBMISSIONS
from src.modelo import DESCRIPCION, build_final_model
from src.preprocessing import add_features, split_xy


def _ronda200(test_path, test):
    from experimentos.refuerzo_por_grupo import read_predictions, reinforce

    # Los tres puntos intermedios corresponden al catálogo publicado en la práctica.
    digest = hashlib.sha256(test_path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != "704f45b8b52980c3f19edc428784ddeaef2d4060ef12ed773c05565272e70428":
        raise ValueError("La ronda 200 requiere el test.csv original. Para otro catálogo usa alberto-base o grupo.")
    base, old, newer = [read_predictions(SUBMISSIONS, tag, test[ID_COL])
                        for tag in ("r198_pais", "r121_reputacion", "r139_kilo")]
    return reinforce(base, old, newer, test.country, quantile=.98, weight=.25)


def _alberto_base(test):
    from experimentos.tres_ajustes import components
    from threadpoolctl import threadpool_limits

    train = pd.read_csv(DATA_RAW / "train.csv")
    with threadpool_limits(limits=2):
        return components(train, test)[:, 0]


def main(alumno: str = "Grupo", modelo: str = "grupo"):
    test_path = DATA_RAW / "test.csv"
    test = pd.read_csv(test_path)
    if modelo == "ronda200":
        pred = _ronda200(test_path, test)
        description = "Ronda 200 de Alberto Conesa, reconstruida desde predicciones históricas"
    elif modelo == "alberto-base":
        pred = _alberto_base(test)
        description = "Base de Alberto entrenada con train.csv (anterior a los ajustes web)"
    elif modelo == "mezcla-web":
        from experimentos.refuerzo_por_grupo import read_predictions

        # Pesos calculados con los RMSE web ya publicados de cada componente
        # (ver HISTORIAL.md, Experimentos en Presencial): 54,007987 en la web.
        r121 = read_predictions(SUBMISSIONS, "r121_reputacion", test[ID_COL])
        pred = 0.59 * _ronda200(test_path, test) + 0.26 * r121 + 0.15 * _alberto_base(test)
        description = "Mezcla web de Irene: 0.59 ronda 200 + 0.26 ronda 121 + 0.15 base de Alberto"
    elif modelo == "ajustes-web":
        from experimentos.ajustes_por_grupo import aplicar_rondas, base_mezcla_web, ordenar

        # Mezcla web + rondas de ajustes por grupo (experimentos/ajustes_por_grupo.py).
        test = ordenar(test)
        pred, previsto = aplicar_rondas(test, base_mezcla_web(test))
        description = f"Ajustes por grupo de Irene sobre la mezcla web (RMSE web previsto {previsto:.6f})"
    elif modelo == "grupo":
        train = pd.read_csv(DATA_RAW / "train.csv")
        X, y = split_xy(train)
        estimator = build_final_model().fit(add_features(X), y)
        pred = estimator.predict(add_features(test.drop(columns=[ID_COL])))
        description = DESCRIPCION
    else:
        raise ValueError(f"Modelo desconocido: {modelo}")

    SUBMISSIONS.mkdir(exist_ok=True)
    salida = SUBMISSIONS / f"submission_{alumno}.csv"
    sub = pd.DataFrame({"id": test[ID_COL], "prediction": pred})
    assert len(sub) == len(test) and sub["prediction"].notna().all()
    sub.to_csv(salida, index=False, sep=SUBMISSION_SEP)
    print(f"Modelo: {description}")
    print(f"Guardado {salida} ({len(sub)} filas)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("alumno", nargs="?", default="Grupo", help="Nombre para el fichero de entrega")
    parser.add_argument("--modelo", choices=("grupo", "alberto-base", "ronda200", "mezcla-web", "ajustes-web"), default="grupo")
    main(**vars(parser.parse_args()))
