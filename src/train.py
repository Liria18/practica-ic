"""Genera la entrega de Alberto Conesa v2 con las predicciones directas del modelo."""
import argparse

import pandas as pd

from src.config import DATA_RAW, ID_COL, SUBMISSION_SEP, SUBMISSIONS
from src.modelo import DESCRIPCION, build_final_model
from src.preprocessing import add_features, split_xy


def main(alumno: str = "Alberto_Conesa_v2", modelo: str = "grupo"):
    if modelo != "grupo":
        raise ValueError(f"Modelo desconocido: {modelo}")

    train = pd.read_csv(DATA_RAW / "train.csv")
    test = pd.read_csv(DATA_RAW / "test.csv")
    X, y = split_xy(train)
    estimator = build_final_model().fit(add_features(X), y)
    pred = estimator.predict(add_features(test.drop(columns=[ID_COL])))

    SUBMISSIONS.mkdir(exist_ok=True)
    salida = SUBMISSIONS / f"submission_{alumno}.csv"
    sub = pd.DataFrame({ID_COL: test[ID_COL], "prediction": pred})
    assert len(sub) == len(test) and sub["prediction"].notna().all()
    sub.to_csv(salida, index=False, sep=SUBMISSION_SEP)
    print(f"Modelo: {DESCRIPCION}")
    print(f"Guardado {salida} ({len(sub)} filas)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("alumno", nargs="?", default="Alberto_Conesa_v2", help="Nombre para el fichero de entrega")
    parser.add_argument("--modelo", choices=("grupo",), default="grupo", help="Nombre histórico del modelo entrenable")
    main(**vars(parser.parse_args()))
