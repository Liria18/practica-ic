"""Catálogo de modelos y utilidades de validación cruzada.

Todos los modelos son Pipelines completos (preprocesado + estimador), así el
preprocesado se ajusta solo con los datos de entrenamiento de cada fold y no
hay fuga de información (data leakage).
"""
import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
from sklearn.base import BaseEstimator, RegressorMixin, clone
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import GammaRegressor, LinearRegression, PoissonRegressor, Ridge
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.config import N_FOLDS, RANDOM_STATE
from src.preprocessing import build_glm_preprocessor, build_preprocessor, build_spline_preprocessor


class LogTargetRegressor(BaseEstimator, RegressorMixin):
    """Entrena el modelo sobre log(price) y devuelve predicciones en euros.

    Al deshacer el logaritmo con exp() se predice la mediana y no la media, y
    eso infravalora el precio. Se corrige con el factor de "smearing" de Duan:
    media de exp(residuos) en entrenamiento.
    """

    def __init__(self, regressor=None, smearing=True):
        self.regressor = regressor
        self.smearing = smearing

    def fit(self, X, y):
        y_log = np.log(np.asarray(y, dtype=float))
        self.regressor_ = clone(self.regressor).fit(X, y_log)
        if self.smearing:
            residuos = y_log - self.regressor_.predict(X)
            self.factor_ = float(np.mean(np.exp(residuos)))
        else:
            self.factor_ = 1.0
        return self

    def predict(self, X):
        return np.exp(self.regressor_.predict(X)) * self.factor_


class MezclaRegressor(BaseEstimator, RegressorMixin):
    """Media ponderada de dos modelos: peso*modelo_a + (1-peso)*modelo_b."""

    def __init__(self, modelo_a=None, modelo_b=None, peso=0.5):
        self.modelo_a = modelo_a
        self.modelo_b = modelo_b
        self.peso = peso

    def fit(self, X, y):
        self.a_ = clone(self.modelo_a).fit(X, y)
        self.b_ = clone(self.modelo_b).fit(X, y)
        return self

    def predict(self, X):
        return self.peso * self.a_.predict(X) + (1 - self.peso) * self.b_.predict(X)


class SplineLogRegressor(BaseEstimator, RegressorMixin):
    """Ridge + B-splines sobre log(price), con smearing por marca.

    - En log, el precio es casi una suma de efectos (categoría, marca, peso...),
      así que un modelo aditivo con splines lo captura muy bien.
    - Para volver a euros se multiplica por la media de exp(residuo) (smearing
      de Duan), pero calculada POR MARCA: el ruido es mayor en las marcas
      Premium, así que su factor de corrección es mayor.
    - Los residuos para el factor salen de una CV interna (fuera de muestra),
      para no infravalorarlos.
    """

    def __init__(self, n_knots=5, alpha=0.3, smearing="brand"):
        self.n_knots = n_knots
        self.alpha = alpha
        self.smearing = smearing

    def _pipeline(self):
        return Pipeline([("prep", build_spline_preprocessor(self.n_knots)), ("model", Ridge(alpha=self.alpha))])

    def fit(self, X, y):
        y_log = np.log(np.asarray(y, dtype=float))
        self.model_ = self._pipeline().fit(X, y_log)
        residuos = np.zeros(len(y_log))
        for tr, va in KFold(5, shuffle=True, random_state=1).split(X):
            m = self._pipeline().fit(X.iloc[tr], y_log[tr])
            residuos[va] = y_log[va] - m.predict(X.iloc[va])
        factores = np.exp(residuos)
        self.factor_global_ = float(factores.mean())
        self.factor_marca_ = pd.Series(factores).groupby(np.asarray(X["brand"])).mean().to_dict()
        return self

    def predict(self, X):
        pred = np.exp(self.model_.predict(X))
        if self.smearing == "brand":
            return pred * X["brand"].map(self.factor_marca_).fillna(self.factor_global_).to_numpy()
        return pred * self.factor_global_


def spline_log(n_knots=5, alpha=0.3, smearing="brand"):
    """Modelo aditivo (Ridge + splines) sobre log(price) con smearing por marca."""
    return SplineLogRegressor(n_knots=n_knots, alpha=alpha, smearing=smearing)


def ridge_log(alpha=1.0):
    """Ridge con one-hot y escalado, sobre log(price) con corrección de smearing."""
    return LogTargetRegressor(Pipeline([("prep", build_preprocessor()), ("model", Ridge(alpha=alpha))]))


def lgbm_log(extra_numericas=(), **params):
    """LightGBM sobre log(price). Los árboles no necesitan escalado ni one-hot."""
    base = dict(
        n_estimators=800, learning_rate=0.02, num_leaves=7, min_child_samples=40,
        subsample=0.8, subsample_freq=1, colsample_bytree=0.7,
        random_state=RANDOM_STATE, verbose=-1, n_jobs=1,
    )
    base.update(params)
    return LogTargetRegressor(
        Pipeline([("prep", build_preprocessor(escalar=False, onehot=False, extra_numericas=extra_numericas)),
                  ("model", LGBMRegressor(**base))])
    )


class LogTargetSmearingVariable(BaseEstimator, RegressorMixin):
    """Como LogTargetRegressor, pero el factor de smearing depende del producto.

    El ruido (en escala log) no es igual para todos: es mayor en las marcas
    Premium, menor con promoción y menor cuanto más descuento, y los picos de
    precio (2-6 veces lo esperado) son más frecuentes en esos mismos grupos.
    Como el RMSE premia predecir la MEDIA, se predice
    exp(pred_log) * E[exp(residuo) | x], estimando ese factor con un GLM de
    Poisson (enlace log) sobre `cols_varianza`.
    """

    CATEGORICAS = ("category", "brand", "brand_tier", "material", "season", "channel", "country")

    def __init__(self, regressor=None, cols_varianza=("brand", "is_promo", "discount"), alpha=1e-3):
        self.regressor = regressor
        self.cols_varianza = cols_varianza
        self.alpha = alpha

    def fit(self, X, y):
        y_log = np.log(np.asarray(y, dtype=float))
        self.regressor_ = clone(self.regressor).fit(X, y_log)
        ratio = np.exp(y_log - self.regressor_.predict(X))
        cats = [c for c in self.cols_varianza if c in self.CATEGORICAS]
        nums = [c for c in self.cols_varianza if c not in self.CATEGORICAS]
        prep = ColumnTransformer([("num", StandardScaler(), nums), ("cat", OneHotEncoder(handle_unknown="ignore"), cats)])
        self.factor_ = Pipeline([("prep", prep), ("glm", PoissonRegressor(alpha=self.alpha, max_iter=3000))]).fit(X, ratio)
        return self

    def predict(self, X):
        return np.exp(self.regressor_.predict(X)) * self.factor_.predict(X)


class PromedioRegressor(BaseEstimator, RegressorMixin):
    """Media simple de varios modelos (p. ej. el mismo LightGBM con distintas semillas)."""

    def __init__(self, modelos=()):
        self.modelos = modelos

    def fit(self, X, y):
        self.modelos_ = [clone(m).fit(X, y) for m in self.modelos]
        return self

    def predict(self, X):
        return np.mean([m.predict(X) for m in self.modelos_], axis=0)


class MezclaPonderada(BaseEstimator, RegressorMixin):
    """Media ponderada de varios modelos: sum(peso_i * modelo_i)."""

    def __init__(self, modelos=(), pesos=()):
        self.modelos = modelos
        self.pesos = pesos

    def fit(self, X, y):
        self.modelos_ = [clone(m).fit(X, y) for m in self.modelos]
        return self

    def predict(self, X):
        return np.sum([p * m.predict(X) for p, m in zip(self.pesos, self.modelos_)], axis=0)


def gamma_splines(alpha=1.1e-3, n_knots=7, numericas=None):
    """GLM Gamma con enlace log sobre numéricas (lineal + splines) y one-hot.

    Predice directamente la media del precio en euros (enlace log = efectos
    multiplicativos), así que no necesita deshacer el logaritmo ni smearing.
    """
    return Pipeline([
        ("prep", build_glm_preprocessor(n_knots=n_knots, numericas=numericas)),
        ("model", GammaRegressor(alpha=alpha, max_iter=5000)),
    ])


def lgbm_log_smearing_variable(**params):
    """LightGBM sobre log(price) con factor de smearing que depende del producto."""
    return LogTargetSmearingVariable(lgbm_log(extra_numericas=("verano_promo",), **params).regressor)


def get_models() -> dict:
    """Modelos candidatos que se comparan en notebooks/03_modelos.ipynb."""
    arbol = build_preprocessor(escalar=False, onehot=False)
    return {
        "LinearRegression": Pipeline([("prep", build_preprocessor()), ("model", LinearRegression())]),
        "Ridge": Pipeline([("prep", build_preprocessor()), ("model", Ridge(alpha=1.0))]),
        "Ridge (log price)": ridge_log(),
        "RandomForest": Pipeline([("prep", arbol), ("model", RandomForestRegressor(
            n_estimators=300, min_samples_leaf=3, random_state=RANDOM_STATE, n_jobs=1))]),
        "HistGradientBoosting": Pipeline([("prep", arbol), ("model", HistGradientBoostingRegressor(
            random_state=RANDOM_STATE))]),
        "LightGBM (log price)": lgbm_log(),
        "Splines (log price)": spline_log(),
    }


def get_cv() -> KFold:
    """KFold de 5 particiones con barajado y semilla fija (igual para todos)."""
    return KFold(n_splits=N_FOLDS, shuffle=True, random_state=RANDOM_STATE)


def rmse(y_true, y_pred) -> float:
    return float(np.sqrt(np.mean((np.asarray(y_true) - np.asarray(y_pred)) ** 2)))


def evaluar_cv(modelo, X, y, cv=None):
    """Devuelve (rmse_por_fold, predicciones_oof) con validación cruzada."""
    cv = cv or get_cv()
    oof = cross_val_predict(modelo, X, y, cv=cv)
    por_fold = [rmse(y.iloc[val], oof[val]) for _, val in cv.split(X)]
    return np.array(por_fold), oof


def comparar_modelos(modelos: dict, X, y) -> pd.DataFrame:
    """Tabla con RMSE medio y desviación en CV para cada modelo."""
    filas = []
    for nombre, modelo in modelos.items():
        por_fold, _ = evaluar_cv(modelo, X, y)
        filas.append({"modelo": nombre, "rmse_cv": por_fold.mean(), "std": por_fold.std()})
        print(f"{nombre:<25} RMSE CV = {por_fold.mean():.3f} ± {por_fold.std():.3f}")
    return pd.DataFrame(filas).sort_values("rmse_cv").reset_index(drop=True)
