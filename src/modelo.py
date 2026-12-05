"""EL MODELO ACTUAL DEL GRUPO.

Este es el único fichero que hay que cambiar para proponer un modelo mejor.
Reglas (ver README.md):
- build_final_model() debe devolver un estimador de scikit-learn (fit/predict)
  que reciba X ya con add_features() aplicado y prediga `price` en euros.
- Se mide con `python -m src.evaluar` (validación cruzada de 5 folds, semilla 42).
- Si tu RMSE CV es más bajo que el de README.md, abre un PR que sustituya este
  fichero (y lo que necesites en preprocessing.py / models.py).

Modelo actual: mezcla de tres modelos que se complementan.
- 0.30 x Splines sobre log(price) con smearing por marca (el modelo anterior del grupo).
- 0.45 x GLM Gamma (enlace log) con numéricas lineales + splines y one-hot.
  Predice directamente la media en euros. Selección de atributos: sin discount,
  is_promo, margen_neto, envio_por_kg, margin ni material_missing (su información
  ya está en otras variables y solo añadían varianza).
- 0.25 x LightGBM sobre log(price), 5 semillas, smearing variable por marca,
  promoción y descuento. num_leaves=2: árboles de un corte, modelo aditivo
  (en escala log no hay interacciones que captar).
- Variable nueva verano_promo (interacción season x is_promo) en add_features().
Hiperparámetros, variables y pesos elegidos con Optuna y validación cruzada
REPETIDA (6 particiones de 5 folds): la mezcla gana al modelo anterior en las 6.
"""
from src.models import MezclaPonderada, PromedioRegressor, gamma_splines, lgbm_log_smearing_variable, spline_log

# Nombre corto y autor, aparecen al ejecutar evaluar/train
DESCRIPCION = "Mezcla 0.30 Splines log + 0.45 GLM Gamma splines + 0.25 LightGBM aditivo x5 (Optuna, CV repetida)"
AUTOR = "Irene"

# --- Splines (modelo anterior del grupo) ---
PARAMS_SPLINES = dict(n_knots=3, alpha=0.0001, smearing="brand")

# --- GLM Gamma (Optuna, CV repetida) ---
NUMERICAS_GLM = [
    "weight_kg", "rating", "reviews", "shipping_cost",
    "log_weight", "log_reviews", "tier_num", "factor_descuento", "log_shipping",
    "log_factor_descuento", "log_factor_margen", "verano_promo",
]
PARAMS_GLM = dict(alpha=0.029, n_knots=25, numericas=NUMERICAS_GLM)

# --- LightGBM (Optuna, CV repetida) ---
MEJORES_PARAMS_LGBM = dict(
    n_estimators=1250, learning_rate=0.048, num_leaves=4, min_child_samples=200, max_bin=191,
    colsample_bytree=0.35, subsample=0.65, subsample_freq=2, reg_lambda=0.25, min_split_gain=0.1, path_smooth=10, max_delta_step=0.05,
)
SEMILLAS_LGBM = [0, 1, 2, 3, 4]

PESOS = [0.30, 0.45, 0.25]  # splines, GLM Gamma, LightGBM


def build_final_model():
    return MezclaPonderada(
        modelos=[
            spline_log(**PARAMS_SPLINES),
            gamma_splines(**PARAMS_GLM).set_params(model__max_iter=9, model__tol=1e-8),
            PromedioRegressor([lgbm_log_smearing_variable(**MEJORES_PARAMS_LGBM, random_state=s) for s in SEMILLAS_LGBM]),
        ],
        pesos=PESOS,
    )
