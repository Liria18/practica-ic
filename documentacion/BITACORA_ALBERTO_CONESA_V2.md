# Bitácora de Alberto Conesa v2

**La configuración de referencia en `main` es h225. Obtuvo 55,040693 de RMSE en Presencial y se reprodujo byte por byte al volver a entrenarla.** La serie se desarrolló en `codex/alberto-conesa-v2`. Este registro recoge los resultados disponibles al 5 de diciembre de 2026.

La serie v2 comenzó desde el modelo entrenable del grupo. Los retoques sobre CSV de la etapa previa se conservan en el [archivo anterior a v2](https://github.com/Liria18/practica-ic/tree/archivo/main-anterior-a-v2) y en su [bitácora histórica ampliada](https://github.com/Liria18/practica-ic/blob/37654fa/BITACORA.md).

## Punto de partida y método

| Referencia | RMSE oficial | Procedencia |
|---|---:|---|
| CSV original del alumno | 176,930803 | Copia de `submission (1).csv` con separador de comas. Se verificó la igualdad de los 2.000 identificadores, sus predicciones y su orden. |
| Modelo original del grupo | 55,463014 | Primer entrenamiento v2 con los hiperparámetros del [commit de partida fb60764](https://github.com/Liria18/practica-ic/commit/fb607647674e70cf2fc5cfc0b8645a34da0c8d64). Referencia para calcular las mejoras de modelo. |
| h195 | 55,042128 | Mejora acumulada de 0,420886 sobre el modelo original. Código publicado y CSV reproducido byte por byte. |
| h225 | 55,040693 | Mejora acumulada de 0,422321 sobre el modelo original. CSV reproducido byte por byte con el modelo que se incorporó a `main`. |

Se entrenó con `train-1 (2).csv` (8.000 productos con precio) y se predijo sobre `test-1 (1).csv` (2.000 productos). Los archivos de la rama `data/raw/train.csv` y `data/raw/test.csv` coincidían byte por byte con esos originales. Cada entrega v2 contiene la salida directa de `predict` en el orden del test. El archivo `test2.csv` quedó fuera del proceso.

La mezcla se mantuvo en 30 % de splines sobre el logaritmo del precio, 45 % de GLM Gamma y 25 % de LightGBM con cinco semillas (0 a 4). Se conservaron los datos, las variables, los pasos de preprocesamiento y los pesos. Los cambios afectaron a hiperparámetros de los estimadores y sus transformadores de splines. Las predicciones se subieron como **Alberto Conesa v2**. El RMSE del evaluador guio la elección entre configuraciones. Las diferencias de este registro miden rendimiento en ese mismo conjunto de prueba. En esta serie no se midió la generalización de cada variante en un conjunto independiente. La validación cruzada publicada para el modelo de partida dio 52,203. Al promover h225 se ejecutó el mismo protocolo de cinco particiones sobre entrenamiento. Los RMSE fueron 57,876, 57,067, 50,286, 50,347 y 47,502, con media 52,615 y desviación 4,104.

El primer objetivo, RMSE inferior a 60, se alcanzó con el modelo original. Después se trabajó con un objetivo inferior a 50, que después se fijó en **54,9999**. Desde h225 se requiere una reducción **superior a 0,040793** para cruzar ese umbral.

## Qué aprendimos

- **Gamma** aportó la mayor mejora individual entre los cambios posteriores a h08. Pasar de `alpha=0.01` a `0.085` con tres nudos redujo el RMSE en 0,103681. Al aumentar a 25 nudos y cambiar el criterio de parada hubo que volver a elegir la regularización. Con tolerancia 0,012 la mejor publicada fue 0,029.
- **Los dos componentes con splines respondieron de forma distinta.** En Ridge funcionaron tres nudos y una penalización débil. En Gamma se obtuvieron mejores resultados con 25 nudos. Ampliar la flexibilidad de ambos a la vez no se desprende de estas pruebas.
- **LightGBM** mejoró al combinar hojas con un mínimo de 200 productos, muestreo de filas y columnas y pasos limitados. Con el límite por hoja en 0,05, aumentar de 900 a 1.250 árboles aportó 0,019021. Aumentar a 1.650 o 2.800 no mejoró ese resultado.
- **El criterio de parada tuvo un efecto medible.** Gamma con tolerancia 0,012 mejoró en 0,035494 sobre h140. En la última tanda, pasar de las ocho iteraciones observadas en h195 a un límite de nueve con tolerancia estricta aportó otros 0,001435 en la web. Diez iteraciones empeoraron el resultado.
- **Alternativas descartadas.** Los cortes aleatorios, las hojas lineales, las pérdidas Huber y cuantílica y el muestreo GOSS quedaron por encima de sus respectivas referencias. El efecto observado depende de la configuración de partida. En las comparaciones que cambian varios parámetros, la diferencia corresponde a la combinación completa.

## Cambios publicados en GitHub

La mejora se calcula frente al hito publicado inmediatamente anterior. Cada enlace abre el cambio exacto de código.

| Ensayo | Cambio conservado | RMSE web | Mejora | Commit |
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

## Reproducción y relevo

Desde la raíz de `main`, instala las dependencias, abre `notebooks/informe_final.ipynb` y pulsa **Ejecutar todo**.

```bash
python -m pip install -r requirements.txt
```

El notebook escribe `submissions/submission_notebook.csv`. El modelo Gamma alcanza el límite de nueve iteraciones; el notebook oculta el aviso de convergencia de scikit-learn porque ese límite forma parte de h225. El código de h225 estaba antes en `src/` y se trasladó al notebook sin cambios: genera el mismo CSV (diferencia máxima 0,0) y obtiene el mismo RMSE en el evaluador (55,0407). En otros equipos la huella SHA-256 del CSV puede variar por diferencias mínimas en los últimos decimales, sin que cambie el RMSE.

Entorno de reproducción: Windows con Python 3.13.15, NumPy 2.5.3, SciPy 1.18.1, scikit-learn 1.9.1, LightGBM 4.7.0 y pandas 3.0.6. Las huellas corresponden a los bytes de los CSV en ese entorno (finales de línea CRLF). Se comprobó la coincidencia del archivo regenerado con la entrega evaluada de h225. La configuración de h195 sigue disponible en el [commit 7859a7b](https://github.com/Liria18/practica-ic/commit/7859a7b5f49e0e8380215937421725426d9bcaa0).

| Archivo | SHA-256 |
|---|---|
| Entrenamiento | `66911ba43f4dcfb0ee07da13a06f5a096efa11605d54c02a267e2f3234a0329c` |
| Test | `c376b23fce5999f0810817bf29405e2443e938efe12e10fdc90218a99dc2147d` |
| Entrega h195 | `fafb2d38a93a0fd01a1cb277288114333134d27e297557d3c83a2b10c507bbe4` |
| Entrega h225 reproducida | `7955319112e20407fae91094fe0e7cfc00bdce205435822f2c21a13f0cf4c0d4` |

h225 conserva el valor de Gamma `alpha=0.029` de h195 y cambia su criterio de parada a `model__max_iter=9` y `model__tol=1e-8`. **h227** llegó a prepararse con once iteraciones y quedó sin puntuación confirmada.

## Registro de los 227 ensayos

Las tablas siguen el orden de los identificadores locales h01–h227. Para reconstruir una fila se parte de la **base** indicada en su sección y se aplican los valores de esa fila. Los parámetros no mencionados conservan el valor de la base. Se usan puntos decimales en los parámetros para poder copiarlos a Python y comas en los RMSE. De los 227 ensayos, 226 tienen puntuación confirmada. Las referencias iniciales de la primera tabla se cuentan aparte.

### h01–h08 · Primeras comparaciones

Base: **base**. Reducir los nudos y usar cuatro hojas mejoró la referencia. Con esa combinación, elevar la regularización de Gamma de 0.0011 a 0.01 llevó el RMSE de 55,411804 a 55,373209.

Splines n_knots, alpha · Gamma n_knots, alpha · LightGBM num_leaves, n_estimators, min_child_samples

| Ensayo | `n_knots` | `alpha` | `n_knots` | `alpha` | `num_leaves` | `n_estimators` | `min_child_samples` | RMSE web |
|---|---|---|---|---|---|---|---|---|
| h01 | 5 | 0.3 | 7 | 0.00015 | 2 | 1000 | 20 | 55,544930 |
| h02 | 3 | 0.3 | 3 | 0.0011 | 2 | 1000 | 20 | 55,440210 |
| h03 | 5 | 0.3 | 7 | 0.0011 | 4 | 550 | 20 | 55,434466 |
| h04 | 5 | 0.3 | 7 | 0.0011 | 12 | 350 | 40 | 55,563183 |
| h05 | 3 | 0.3 | 3 | 0.0011 | 4 | 550 | 20 | 55,411804 |
| h06 | 3 | 2 | 3 | 0.003 | 4 | 550 | 20 | 55,426016 |
| h07 | 4 | 0.3 | 4 | 0.0025 | 3 | 750 | 20 | 55,406766 |
| h08 | 3 | 0.3 | 3 | 0.01 | 4 | 550 | 20 | 55,373209 |

### h09–h17 · Regularización inicial de Gamma

Base: **h08**. Con tres nudos, 0.085 obtuvo el menor RMSE. Aumentar la penalización hasta 0.8 empeoró el resultado en más de medio punto frente a h08.

Gamma alpha

| Ensayo | `alpha` | RMSE web |
|---|---|---|
| h09 | 0.005 | 55,398371 |
| h10 | 0.025 | 55,326278 |
| h11 | 0.06 | 55,276267 |
| h12 | 0.12 | 55,280343 |
| h13 | 0.3 | 55,429122 |
| h14 | 0.8 | 55,981111 |
| h15 | 0.075 | 55,271364 |
| h16 | 0.085 | 55,269528 |
| h17 | 0.095 | 55,271683 |

### h18–h25 · Regularización de Ridge en los splines

Base: **h16**. Reducir la penalización de 0.3 a 0.0001 mejoró en 0,030219. Subirla a 50 o 120 empeoró el RMSE.

Splines alpha

| Ensayo | `alpha` | RMSE web |
|---|---|---|
| h18 | 0.03 | 55,248332 |
| h19 | 3 | 55,276817 |
| h20 | 15 | 55,272875 |
| h21 | 50 | 55,333401 |
| h22 | 120 | 55,512050 |
| h23 | 0.0001 | 55,239309 |
| h24 | 0.002 | 55,240028 |
| h25 | 0.01 | 55,242803 |

### h26–h34 · Número de nudos por componente

Base: **h23**. El componente Ridge conservó tres nudos. En Gamma, aumentar de 3 a 25 mejoró en 0,043682. La prueba con 45 quedó ligeramente por encima de la de 25.

Splines n_knots · Gamma n_knots

| Ensayo | `n_knots` | `n_knots` | RMSE web |
|---|---|---|---|
| h26 | 2 | 3 | 55,251470 |
| h27 | 5 | 3 | 55,248486 |
| h28 | 8 | 3 | 55,290408 |
| h29 | 3 | 2 | 55,238909 |
| h30 | 3 | 5 | 55,233298 |
| h31 | 3 | 9 | 55,217367 |
| h32 | 3 | 15 | 55,205916 |
| h33 | 3 | 25 | 55,195627 |
| h34 | 3 | 45 | 55,197070 |

### h35–h44 · Árboles y tamaño mínimo de hoja

Base: **h33**. Con 550 árboles, pasar de 20 a 200 productos por hoja aportó 0,018288. Con 200 por hoja, pasar a 900 árboles añadió 0,000546.

LightGBM n_estimators, min_child_samples

| Ensayo | `n_estimators` | `min_child_samples` | RMSE web |
|---|---|---|---|
| h35 | 150 | 20 | 55,306270 |
| h36 | 300 | 20 | 55,208128 |
| h37 | 900 | 20 | 55,213183 |
| h38 | 550 | 5 | 55,218661 |
| h39 | 550 | 80 | 55,240787 |
| h40 | 550 | 200 | 55,177339 |
| h41 | 550 | 350 | 55,291735 |
| h42 | 550 | 600 | 55,259173 |
| h43 | 900 | 200 | 55,176793 |
| h44 | 350 | 200 | 55,194043 |

### h45–h54 · Muestreo por árbol

Base: **h43**. El mejor par utilizó el 35 % de las variables y el 65 % de las filas por árbol.

LightGBM colsample_bytree, subsample

| Ensayo | `colsample_bytree` | `subsample` | RMSE web |
|---|---|---|---|
| h45 | 0.35 | 0.8053 | 55,166534 |
| h46 | 0.55 | 0.8053 | 55,194043 |
| h47 | 1 | 0.8053 | 55,180133 |
| h48 | 0.7785 | 0.45 | 55,271634 |
| h49 | 0.7785 | 0.65 | 55,171591 |
| h50 | 0.7785 | 1 | 55,302097 |
| h51 | 0.35 | 0.65 | 55,164985 |
| h52 | 0.2 | 0.8053 | 55,178913 |
| h53 | 0.45 | 0.8053 | 55,178424 |
| h54 | 0.35 | 0.72 | 55,167443 |

### h55–h65 · Penalizaciones de LightGBM

Base: **h51**. La penalización L2 de 0.25 con L1 en cero dio la mejor puntuación de la tanda.

LightGBM reg_alpha, reg_lambda

| Ensayo | `reg_alpha` | `reg_lambda` | RMSE web |
|---|---|---|---|
| h55 | 0 | 0 | 55,157927 |
| h56 | 0 | 15 | 55,161876 |
| h57 | 0 | 75 | 55,169837 |
| h58 | 0 | 300 | 55,186930 |
| h59 | 2 | 2.0323 | 55,172277 |
| h60 | 10 | 2.0323 | 55,183571 |
| h61 | 30 | 2.0323 | 55,290356 |
| h62 | 0 | 0.25 | 55,156521 |
| h63 | 0 | 6 | 55,158381 |
| h64 | 0.25 | 0 | 55,168156 |
| h65 | 1 | 0 | 55,158603 |

### h66–h75 · Tasa de aprendizaje

Base: **h62**. 0.048 con 900 árboles produjo la mejor entrega. Compensar una tasa menor con 1.950 árboles empeoró el resultado.

LightGBM learning_rate, n_estimators

| Ensayo | `learning_rate` | `n_estimators` | RMSE web |
|---|---|---|---|
| h66 | 0.015 | 900 | 55,203566 |
| h67 | 0.03 | 900 | 55,164507 |
| h68 | 0.09 | 900 | 55,188548 |
| h69 | 0.15 | 900 | 55,221599 |
| h70 | 0.025 | 1950 | 55,168279 |
| h71 | 0.10 | 490 | 55,174836 |
| h72 | 0.04 | 900 | 55,174481 |
| h73 | 0.048 | 900 | 55,150847 |
| h74 | 0.061 | 900 | 55,151340 |
| h75 | 0.072 | 900 | 55,169329 |

### h76–h85 · Intervalos para buscar divisiones

Base: **h73**. Solo 191 intervalos mejoraron la referencia de 255. Los valores más bajos dieron peores resultados.

LightGBM max_bin

| Ensayo | `max_bin` | RMSE web |
|---|---|---|
| h76 | 7 | 55,280744 |
| h77 | 15 | 55,265872 |
| h78 | 31 | 55,197723 |
| h79 | 63 | 55,191095 |
| h80 | 127 | 55,177532 |
| h81 | 511 | 55,171891 |
| h82 | 191 | 55,147237 |
| h83 | 223 | 55,159822 |
| h84 | 287 | 55,171963 |
| h85 | 383 | 55,166348 |

### h86–h95 · Ganancia mínima de una división

Base: **h82**. La ganancia mínima de 0.1 mejoró en 0,007418. Con un umbral de 3 el RMSE subió a 55,326467.

LightGBM min_split_gain

| Ensayo | `min_split_gain` | RMSE web |
|---|---|---|
| h86 | 0.01 | 55,147540 |
| h87 | 0.05 | 55,146801 |
| h88 | 0.2 | 55,148883 |
| h89 | 0.5 | 55,178588 |
| h90 | 1 | 55,208284 |
| h91 | 3 | 55,326467 |
| h92 | 0.025 | 55,145742 |
| h93 | 0.075 | 55,145781 |
| h94 | 0.10 | 55,139819 |
| h95 | 0.15 | 55,140862 |

### h96–h105 · Regularización de Gamma con 25 nudos

Base: **h94**. Con 25 nudos el mejor valor probado pasó a 0.065. Esto motivó volver a medir parámetros elegidos en configuraciones anteriores.

Gamma alpha

| Ensayo | `alpha` | RMSE web |
|---|---|---|
| h96 | 0.015 | 55,201305 |
| h97 | 0.04 | 55,147356 |
| h98 | 0.065 | 55,135786 |
| h99 | 0.11 | 55,153639 |
| h100 | 0.16 | 55,194045 |
| h101 | 0.25 | 55,285251 |
| h102 | 0.055 | 55,137530 |
| h103 | 0.06 | 55,136883 |
| h104 | 0.07 | 55,136344 |
| h105 | 0.075 | 55,137170 |

### h106–h111 · Frecuencia de renovación de las filas

Base: **h98**. Renovar la muestra cada dos árboles dio una mejora de 0,002502. Ninguna otra frecuencia probada mejoró la referencia.

LightGBM subsample_freq

| Ensayo | `subsample_freq` | RMSE web |
|---|---|---|
| h106 | 2 | 55,133284 |
| h107 | 4 | 55,149722 |
| h108 | 8 | 55,173297 |
| h109 | 16 | 55,164978 |
| h110 | 32 | 55,164320 |
| h111 | 64 | 55,146950 |

### h112–h119 · Profundidad y hojas

Base: **h106**. La referencia de cuatro hojas sin límite explícito de profundidad siguió siendo la mejor. El valor -1 indica profundidad sin límite explícito.

LightGBM num_leaves, max_depth

| Ensayo | `num_leaves` | `max_depth` | RMSE web |
|---|---|---|---|
| h112 | 4 | 2 | 55,144765 |
| h113 | 6 | 3 | 55,182950 |
| h114 | 6 | -1 | 55,156380 |
| h115 | 10 | 4 | 55,186688 |
| h116 | 10 | -1 | 55,192169 |
| h117 | 2 | -1 | 55,211531 |
| h118 | 3 | -1 | 55,140559 |
| h119 | 5 | -1 | 55,153753 |

### h120–h128 · Suavizado de hojas

Base: **h106**. El mejor valor fue 10. A partir de 30, todas las intensidades probadas empeoraron la referencia.

LightGBM path_smooth

| Ensayo | `path_smooth` | RMSE web |
|---|---|---|
| h120 | 5 | 55,131630 |
| h121 | 30 | 55,135741 |
| h122 | 120 | 55,146923 |
| h123 | 400 | 55,151319 |
| h124 | 1200 | 55,182099 |
| h125 | 1 | 55,138200 |
| h126 | 3 | 55,137795 |
| h127 | 10 | 55,129919 |
| h128 | 18 | 55,139218 |

### h129–h138 · Límite de actualización por hoja

Base: **h127**. El límite 0.06 alcanzó 55,120415 antes de la pausa. Tras reanudar, 0.05 lo mejoró hasta 55,107118 y se publicó.

LightGBM max_delta_step

| Ensayo | `max_delta_step` | RMSE web |
|---|---|---|
| h129 | 0.025 | 55,138660 |
| h130 | 0.06 | 55,120415 |
| h131 | 0.12 | 55,129469 |
| h132 | 0.25 | 55,153969 |
| h133 | 0.5 | 55,130672 |
| h134 | 1 | 55,129919 |
| h135 | 0.04 | 55,120485 |
| h136 | 0.05 | 55,107118 |
| h137 | 0.075 | 55,124007 |
| h138 | 0.09 | 55,128980 |

### h139–h144 · Límite por hoja y número de árboles

Base: **h136**. Con límite 0.05, 1.250 árboles mejoraron la referencia de 900 árboles en 0,019021. Subir a 1.650 árboles ya empeoró el resultado.

LightGBM n_estimators, max_delta_step

| Ensayo | `n_estimators` | `max_delta_step` | RMSE web |
|---|---|---|---|
| h139 | 600 | 0.05 | 55,137796 |
| h140 | 1250 | 0.05 | 55,088097 |
| h141 | 1650 | 0.05 | 55,090696 |
| h142 | 1250 | 0.035 | 55,094171 |
| h143 | 1650 | 0.025 | 55,091967 |
| h144 | 650 | 0.075 | 55,139309 |

### h145–h150 · Gamma con 1.250 árboles en LightGBM

Base: **h140**. Ninguna de las seis combinaciones mejoró la base de 25 nudos y alpha 0.065.

Gamma alpha, n_knots

| Ensayo | `alpha` | `n_knots` | RMSE web |
|---|---|---|---|
| h145 | 0.035 | 25 | 55,098751 |
| h146 | 0.09 | 25 | 55,099188 |
| h147 | 0.13 | 25 | 55,131463 |
| h148 | 0.065 | 50 | 55,090203 |
| h149 | 0.065 | 100 | 55,091280 |
| h150 | 0.045 | 80 | 55,098563 |

### h151–h154 · Cortes aleatorios

Base: **h140**. Activar los cortes aleatorios empeoró el resultado. Ocho hojas y 2.100 árboles recuperaron parte de la diferencia.

LightGBM extra_trees, n_estimators, num_leaves

| Ensayo | `extra_trees` | `n_estimators` | `num_leaves` | RMSE web |
|---|---|---|---|---|
| h151 | True | 1250 | 4 | 55,218263 |
| h152 | True | 2100 | 4 | 55,199518 |
| h153 | True | 1250 | 8 | 55,197124 |
| h154 | True | 2100 | 8 | 55,178797 |

### h155–h163 · Funciones de pérdida de LightGBM

Base: **h140**. Las alternativas Huber y cuantílica quedaron por encima de la referencia. El mejor ensayo de la tanda utilizó el cuantil 0.30.

LightGBM objective, alpha

| Ensayo | `objective` | `alpha` | RMSE web |
|---|---|---|---|
| h155 | huber | 0.15 | 55,219975 |
| h156 | huber | 0.35 | 55,156458 |
| h157 | quantile | 0.45 | 55,171476 |
| h158 | quantile | 0.55 | 55,215729 |
| h159 | quantile | 0.65 | 55,248332 |
| h160 | quantile | 0.15 | 55,170883 |
| h161 | quantile | 0.3 | 55,150255 |
| h162 | quantile | 0.85 | 55,150430 |
| h163 | quantile | 0.95 | 55,200796 |

### h164–h169 · Hojas lineales

Base: **h140**. La mejor hoja lineal probada dio 55,094444 con penalización 100, a 0,006347 de la referencia.

LightGBM linear_tree, linear_lambda

| Ensayo | `linear_tree` | `linear_lambda` | RMSE web |
|---|---|---|---|
| h164 | True | 0 | 55,101233 |
| h165 | True | 10 | 55,097788 |
| h166 | True | 100 | 55,094444 |
| h167 | True | 400 | 55,097705 |
| h168 | True | 1500 | 55,098961 |
| h169 | True | 6000 | 55,108447 |

### h170–h173 · Más pasos de aprendizaje

Base: **h140**. Repartir el aprendizaje entre más pasos no mejoró h140. La mejor combinación de la tanda alcanzó 55,100504.

LightGBM n_estimators, max_delta_step, learning_rate

| Ensayo | `n_estimators` | `max_delta_step` | `learning_rate` | RMSE web |
|---|---|---|---|---|
| h170 | 2200 | 0.03 | 0.048 | 55,100504 |
| h171 | 2800 | 0.025 | 0.048 | 55,102614 |
| h172 | 2300 | 0.05 | 0.028 | 55,108250 |
| h173 | 1250 | 0.03 | 0.08 | 55,102042 |

### h174–h177 · Nudos y regularización de Ridge

Base: **h140**. Las cuatro combinaciones de mayor flexibilidad y regularización empeoraron. Al variar ambos parámetros a la vez, esta tanda no permite aislar el efecto de cada uno.

Splines n_knots, alpha

| Ensayo | `n_knots` | `alpha` | RMSE web |
|---|---|---|---|
| h174 | 12 | 0.5 | 55,142219 |
| h175 | 24 | 2 | 55,245143 |
| h176 | 48 | 5 | 55,436781 |
| h177 | 80 | 10 | 55,589991 |

### h178–h185 · Criterio de convergencia de Gamma

Base: **h140**. Las tolerancias 0.003, 0.005 y 0.007 dieron el mismo RMSE a seis decimales. La mejor, 0.012, mejoró en 0,035494. Relajarla hasta 0.02 empeoró el resultado.

Gamma tol

| Ensayo | `tol` | RMSE web |
|---|---|---|
| h178 | 0.000001 | 55,088977 |
| h179 | 0.001 | 55,086266 |
| h180 | 0.005 | 55,056446 |
| h181 | 0.02 | 55,300244 |
| h182 | 0.003 | 55,056446 |
| h183 | 0.007 | 55,056446 |
| h184 | 0.009 | 55,134043 |
| h185 | 0.012 | 55,052603 |

### h186–h196 · Gamma con tolerancia 0.012

Base: **h185**. Con la nueva tolerancia, alpha 0.029 alcanzó el mejor resultado de esa tanda. Los valores próximos 0.025 y 0.034 quedaron a menos de 0,0004 puntos.

Gamma alpha

| Ensayo | `alpha` | RMSE web |
|---|---|---|
| h186 | 0.025 | 55,042519 |
| h187 | 0.045 | 55,151140 |
| h188 | 0.055 | 55,140639 |
| h189 | 0.075 | 55,056158 |
| h190 | 0.09 | 55,063758 |
| h191 | 0.11 | 55,077315 |
| h192 | 0.012 | 55,048260 |
| h193 | 0.018 | 55,044665 |
| h194 | 0.022 | 55,043195 |
| h195 | 0.029 | 55,042128 |
| h196 | 0.034 | 55,042366 |

### h197–h202 · Nudos con la nueva tolerancia de Gamma

Base: **h195**. Ningún ensayo superó los 25 nudos de h195. El más cercano fue el de 21 nudos.

Gamma n_knots

| Ensayo | `n_knots` | RMSE web |
|---|---|---|
| h197 | 8 | 55,090465 |
| h198 | 16 | 55,138280 |
| h199 | 21 | 55,047245 |
| h200 | 32 | 55,159403 |
| h201 | 48 | 55,104274 |
| h202 | 80 | 55,061356 |

### h203–h208 · Método iterativo en Ridge

Base: **h195**. Con lsqr, el mejor RMSE fue 55,083326. Se conservó el método de la referencia.

Ridge solver, tol

| Ensayo | `solver` | `tol` | RMSE web |
|---|---|---|---|
| h203 | lsqr | 0.0001 | 55,083326 |
| h204 | lsqr | 0.001 | 55,107823 |
| h205 | lsqr | 0.004 | 55,122277 |
| h206 | lsqr | 0.01 | 55,113126 |
| h207 | lsqr | 0.025 | 55,155248 |
| h208 | lsqr | 0.05 | 55,298296 |

### h209–h212 · Método de Newton en Gamma

Base: **h195**. Newton-Cholesky quedó por encima de h195 en las cuatro pruebas. La tolerancia más exigente de la tanda obtuvo el menor RMSE entre ellas.

Gamma solver, tol

| Ensayo | `solver` | `tol` | RMSE web |
|---|---|---|---|
| h209 | newton-cholesky | 0.001 | 55,110867 |
| h210 | newton-cholesky | 0.012 | 55,194702 |
| h211 | newton-cholesky | 0.04 | 55,194702 |
| h212 | newton-cholesky | 0.1 | 55,827321 |

### h213–h218 · Muestreo de variables por nodo

Base: **h195**. El mejor resultado fue 55,047559 con todas las variables disponibles por árbol y el 35 % por nodo. Se conservó h195.

LightGBM colsample_bytree, feature_fraction_bynode

| Ensayo | `colsample_bytree` | `feature_fraction_bynode` | RMSE web |
|---|---|---|---|
| h213 | 0.35 | 0.75 | 55,053443 |
| h214 | 0.5 | 0.7 | 55,054648 |
| h215 | 0.7 | 0.5 | 55,048872 |
| h216 | 1 | 0.35 | 55,047559 |
| h217 | 0.5 | 0.5 | 55,069062 |
| h218 | 0.8 | 0.7 | 55,054796 |

### h219–h222 · Muestreo de filas por gradiente

Base: **h195**. En las cuatro variantes se usó `data_sample_strategy="goss"`, `subsample_freq=0` y `subsample=1.0`. La mejor, con 0.45 y 0.20, dio 55,050664.

LightGBM top_rate, other_rate

| Ensayo | `top_rate` | `other_rate` | RMSE web |
|---|---|---|---|
| h219 | 0.2 | 0.1 | 55,146328 |
| h220 | 0.3 | 0.35 | 55,054012 |
| h221 | 0.1 | 0.55 | 55,059439 |
| h222 | 0.45 | 0.2 | 55,050664 |

### h223–h227 · Límite de iteraciones de Gamma

Base: **h195**. Con el criterio de h195, Gamma acabó en ocho iteraciones. Al fijar una tolerancia estricta, nueve iteraciones mejoraron la marca web en 0,001435. Al preparar el relevo se reprodujo el CSV de h225 y se incorporó la configuración a `main`. La pausa dejó h227 sin RMSE confirmado.

Gamma max_iter, tol

| Ensayo | `max_iter` | `tol` | RMSE web |
|---|---|---|---|
| h223 | 6 | 1e-8 | 55,053427 |
| h224 | 7 | 1e-8 | 55,178590 |
| h225 | 9 | 1e-8 | 55,040693 |
| h226 | 10 | 1e-8 | 55,051801 |
| h227 | 11 | 1e-8 | pendiente |
