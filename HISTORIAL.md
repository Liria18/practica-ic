# Historial de modelos

Cada vez que un modelo sustituye al anterior se añade una fila (la más reciente abajo).

| Fecha | Autor | Modelo | RMSE CV (5 folds) | Mejora |
|---|---|---|---|---|
| 2026-11-24 | Jose | Mezcla 0.7 Ridge (log price) + 0.3 LightGBM (log price) | 52.381 | versión base |
| 2026-11-25 | Grupo | Mezcla 0.85 Splines (log price, smearing por marca) + 0.15 LightGBM (log price) | 52.297 | -0,084 respecto a 52.381 |
| 2026-12-01 | Irene | Mezcla 0.30 Splines log + 0.45 GLM Gamma splines (selección de variables) + 0.25 LightGBM aditivo x5 semillas, variable verano_promo; Optuna y CV repetida (gana en 6/6 particiones) | 52.203 | -0,094 respecto a 52.297 |

## Alberto Conesa v2 · Presencial

| Referencia | RMSE web | Estado |
|---|---:|---|
| Modelo de partida del grupo | 55,463014 | Referencia v2 |
| h195 · Gamma con 25 nudos, alpha 0,029 y tolerancia 0,012 | 55,042128 | Código en la rama v2 y CSV reproducido |
| h225 · Gamma con límite de nueve iteraciones y tolerancia 1e-8 | 55,040693 | Medido en la web, pendiente de reproducción y publicación como modelo |

[Registro de configuraciones, comparaciones y commits](documentacion/BITACORA_ALBERTO_CONESA_V2.md).

## Experimentos en Presencial

Hitos de la [bitácora de Alberto Conesa](BITACORA.md) sobre los mismos 2.000 productos del test. La mejora indica cuánto bajó el RMSE web desde el hito anterior de esta tabla.

| Fecha | Autor | Modelo | RMSE web (Presencial) | Mejora |
|---|---|---|---|---|
| 2026-11-30 | Alberto Conesa | Base · mezcla 70 % del modelo del grupo y 30 % de precios extremos | 55,330188 | referencia inicial |
| 2026-11-30 | Alberto Conesa | Ronda 25 · reputación y descuento en euros | 54,795488 | 0,534700 |
| 2026-11-30 | Alberto Conesa | Ronda 50 · coste de envío por temporada | 54,537279 | 0,258209 |
| 2026-11-30 | Alberto Conesa | Ronda 105 · coste de envío relativo y descuento por gama | 54,317329 | 0,219950 |
| 2026-11-30 | Alberto Conesa | Ronda 150 · precio por peso y reputación por canal y promoción | 54,175875 | 0,141454 |
| 2026-11-30 | Alberto Conesa | Ronda 172 · refuerzo de los mayores cambios entre dos versiones | 54,127882 | 0,047993 |
| 2026-11-30 | Alberto Conesa | Ronda 192 · umbral por país para los cambios entre las rondas 121 y 139 | 54,108506 | 0,019376 |
| 2026-11-30 | Alberto Conesa | [Ronda 200 · ajuste final por país](submissions/r200_pais_Alberto_Conesa.csv) | 54,108290 | 0,000216 |
| 2026-12-01 | Irene Yago | Mezcla web: 0.59 ronda 200 + 0.26 ronda 121 + 0.15 base de Alberto (`--modelo mezcla-web`) | 54,007987 | 0,100303 |
| 2026-12-01 | Irene Yago | Ajustes por grupo, ronda 1: categoría, gama, canal, país, tramos de precio y nivel global (12 envíos de medición) | 53,903671 | 0,104316 |
| 2026-12-01 | Irene Yago | Ajustes por grupo, ronda 2: marca, estación y material (12 envíos de medición) · `--modelo ajustes-web` | 53,676641 | 0,227030 |

La reducción acumulada fue de **1,653547** puntos. Las pruebas terminaron en la ronda 200 con 329 variantes descartadas. [Reproducir la entrega y continuar desde ella](README.md#continuar-el-trabajo-de-alberto-desde-la-ronda-200).
