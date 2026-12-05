"""Configuración h225 de Alberto Conesa v2 sobre el modelo del grupo.

El ajuste v2 conserva los componentes, variables, pesos y semillas de la base
de Irene. build_final_model() recibe los atributos preparados por add_features().
"""
from src.models import MezclaPonderada, PromedioRegressor, gamma_splines, lgbm_log_smearing_variable, spline_log

# Nombre corto y autor, aparecen al ejecutar evaluar/train
DESCRIPCION = "Alberto Conesa v2 (h225): 30 % splines log + 45 % Gamma + 25 % LightGBM x5"
AUTOR = "Alberto Conesa (hiperparámetros v2), Irene y el grupo (modelo base)"

# --- Splines ---
PARAMS_SPLINES = dict(n_knots=3, alpha=0.0001, smearing="brand")

# --- GLM Gamma ---
NUMERICAS_GLM = [
    "weight_kg", "rating", "reviews", "shipping_cost",
    "log_weight", "log_reviews", "tier_num", "factor_descuento", "log_shipping",
    "log_factor_descuento", "log_factor_margen", "verano_promo",
]
PARAMS_GLM = dict(alpha=0.029, n_knots=25, numericas=NUMERICAS_GLM)

# --- LightGBM ---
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
