# Historial de modelos · Alberto Conesa v2

La serie parte del modelo del grupo (RMSE presencial 55,463014) y conserva la arquitectura durante todo el ajuste. La mejora de cada fila indica cuánto bajó el RMSE en la web respecto al hito anterior. **h225 es la configuración de `main`.**

| Ensayo | Hiperparámetros modificados | RMSE en Presencial | Mejora | Código |
|---|---|---:|---:|---|
| h08 | Splines y Gamma con 3 nudos, Gamma `alpha=0.01`, LightGBM con 4 hojas y 550 árboles | 55,373209 | 0,089805 | [240d8d1](https://github.com/Liria18/practica-ic/commit/240d8d18f274b35657d8fc22827cc658b61ae7f0) |
| h16 | Gamma `alpha=0.085` | 55,269528 | 0,103681 | [7428ffc](https://github.com/Liria18/practica-ic/commit/7428ffc9b94f361a515ca1cd8148e350cbdad7d4) |
| h23 | Ridge `alpha=0.0001` | 55,239309 | 0,030219 | [e3392d6](https://github.com/Liria18/practica-ic/commit/e3392d6c34cf3320c117f529b30c5b221dd5f244) |
| h33 | Gamma `n_knots=25` | 55,195627 | 0,043682 | [f91c891](https://github.com/Liria18/practica-ic/commit/f91c891fb43ccaba14b7e78ac4f1d5d6ff84a04e) |
| h43 | LightGBM `n_estimators=900`, `min_child_samples=200` | 55,176793 | 0,018834 | [5c9751c](https://github.com/Liria18/practica-ic/commit/5c9751ce61c3c0a1966a0177ef6aee4b4d325a0b) |
| h51 | LightGBM `colsample_bytree=0.35`, `subsample=0.65` | 55,164985 | 0,011808 | [b6f0ef0](https://github.com/Liria18/practica-ic/commit/b6f0ef02a78d60bdb1826fd1331f50223fa54fb1) |
| h62 | LightGBM `reg_lambda=0.25` | 55,156521 | 0,008464 | [79cc282](https://github.com/Liria18/practica-ic/commit/79cc2825375ec134f256d9d33b05b84711d3c81a) |
| h73 | LightGBM `learning_rate=0.048` | 55,150847 | 0,005674 | [607aaad](https://github.com/Liria18/practica-ic/commit/607aaad43a1e0c285e50641b6cde685e7d0c5d3e) |
| h82 | LightGBM `max_bin=191` | 55,147237 | 0,003610 | [e5d42db](https://github.com/Liria18/practica-ic/commit/e5d42dbe440e139f44cd9d9bb0932b6aec32f06c) |
| h94 | LightGBM `min_split_gain=0.1` | 55,139819 | 0,007418 | [8bc79be](https://github.com/Liria18/practica-ic/commit/8bc79be21feb1f240b03eaa2064838277e57b540) |
| h98 | Gamma `alpha=0.065` | 55,135786 | 0,004033 | [0714005](https://github.com/Liria18/practica-ic/commit/0714005b21cf97624c4e2bcf9ba500b57689bde1) |
| h106 | LightGBM `subsample_freq=2` | 55,133284 | 0,002502 | [e330f33](https://github.com/Liria18/practica-ic/commit/e330f3371b8b8fb0d001b09895984d774448bcf5) |
| h127 | LightGBM `path_smooth=10` | 55,129919 | 0,003365 | [401cb82](https://github.com/Liria18/practica-ic/commit/401cb82b5d1b3bbda6539921f4f7cccfb0983aa8) |
| h136 | LightGBM `max_delta_step=0.05` | 55,107118 | 0,022801 | [7a52a3a](https://github.com/Liria18/practica-ic/commit/7a52a3ae281ec5f352b347078d4f3e6ec177b0e9) |
| h140 | LightGBM `n_estimators=1250` | 55,088097 | 0,019021 | [afdf3f3](https://github.com/Liria18/practica-ic/commit/afdf3f3c2ab889b720e86a0b4286ffe84a42b02c) |
| h185 | Gamma `tol=0.012` | 55,052603 | 0,035494 | [6d029dd](https://github.com/Liria18/practica-ic/commit/6d029dd0997f0b85449ed58fbe4ccc9e716d1939) |
| h195 | Gamma `alpha=0.029` | 55,042128 | 0,010475 | [7859a7b](https://github.com/Liria18/practica-ic/commit/7859a7b5f49e0e8380215937421725426d9bcaa0) |
| h225 | Gamma `max_iter=9`, `tol=1e-8` | 55,040693 | 0,001435 | [b83a14b](https://github.com/Liria18/practica-ic/commit/b83a14be385f9e05fa813ffd42a02b1db358d832) |

La validación cruzada de h225 sobre entrenamiento dio **52,615 ± 4,104** en cinco particiones. La puntuación presencial se obtuvo sobre los 2.000 productos de test. [Parámetros de las 227 pruebas, descartes y reproducción](documentacion/BITACORA_ALBERTO_CONESA_V2.md).

## Archivo anterior a v2

El historial previo conserva las contribuciones del grupo y los resultados de las antiguas rondas de ajustes sobre CSV. [Leer el historial del antiguo main](https://github.com/Liria18/practica-ic/blob/archivo/main-anterior-a-v2/HISTORIAL.md).
