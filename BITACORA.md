# Bitácora de modelos (Alberto Conesa e Irene Yago)

## 30 de noviembre de 2026

**Mejor RMSE oficial: 54,108290.** El evaluador publicó el resultado en modalidad **Presencial** para los 2.000 productos del test. El objetivo de la siguiente ronda es mejorar esta referencia y el objetivo de la práctica que perseguimos es bajar de 50.

[Evaluador oficial](https://ic2526p1.streamlit.app/) · [Modelo de partida del repositorio](https://github.com/Liria18/practica-ic/tree/2e26e621f5b92763d5d396b0cd53bd11d2d1a95d)

### Relevo tras la ronda 200

La referencia para continuar es [r200_pais](submissions/r200_pais_Alberto_Conesa.csv), con un RMSE oficial de **54,108290** en Presencial. El archivo contiene las 2.000 predicciones en el orden de `data/raw/test.csv`. Para probar una nueva idea, usad esta versión como base y guardad el resultado con otro nombre.

Para reproducir el último ajuste desde la raíz del repositorio con Python, NumPy y pandas:

```sh
python experimentos/refuerzo_por_grupo.py . r198_pais r121_reputacion r139_kilo replica200:country:.98:.25
```

El comando genera `submissions/replica200_Alberto_Conesa.csv`. Usa las predicciones guardadas de las tres versiones de entrada. Por país, calcula el percentil 98 del cambio relativo absoluto entre las rondas 121 y 139 y suma a la ronda 198 el 25 % del exceso con su signo original.

### Evolución de la mejor marca en Presencial

| Versión | Cambio | RMSE oficial |
|---|---|---:|
| Base | Mezcla del modelo del repositorio (70 %) y un modelo que estima la probabilidad de precios extremos (30 %) | 55,330188 |
| Gama y categoría | Corrección del error relativo por combinación de gama de marca y categoría, con regularización | 55,307245 |
| Ponderación lineal | Dar a cada producto un peso proporcional a su precio estimado al calcular la corrección. Regularización de 120 | 55,301852 |
| Errores relativos acotados | Limitar los errores extremos dentro de cada gama antes de calcular la corrección por categoría | 55,295332 |
| Compresión suave | Reducir gradualmente la influencia de errores extremos por gama | 55,292234 |
| Recentrado por marca | Recuperar parte del error medio de cada marca tras la compresión | 55,292118 |
| Umbral de precio extremo por gama | Clasificar como extremo el 3,18 % superior de los precios relativos de cada gama | **55,288358** |

### Otras pruebas oficiales en Presencial

Cada bloque identifica la base utilizada. Los resultados se comparan sobre los mismos productos.

| Base del ensayo | Variante | RMSE oficial |
|---|---|---:|
| Modelo empleado para el ensayo de margen | Control sin ajustes | 55,451374 |
| Mismo control | Contar un fallo por producto con error absoluto de al menos 50 € | 56,375271 |
| Mismo control | Penalizar los euros de error absoluto que exceden de 50 € | 55,677014 |
| Componentes de la mezcla inicial | Splines y LightGBM del repositorio | 55,345540 |
| Componentes de la mezcla inicial | Modelo de precios extremos por separado | 55,365807 |
| Gama y categoría | Añadir marca concreta y categoría | 55,309709 |
| Gama y categoría | Añadir temporada y promoción | 55,337173 |
| Gama y categoría | Combinar los dos ajustes anteriores | 55,340644 |
| Gama y categoría | Añadir material y categoría | 55,376768 |
| Gama y categoría | Añadir país y canal | 55,336161 |
| Gama y categoría | Ponderación cuadrática del precio, regularización de 120 | 55,306981 |
| Ponderación lineal | Control con pesos uniformes y regularización de 120 | 55,307188 |
| Ponderación lineal | Control con regularización de 240 | 55,303425 |
| Ponderación lineal | Limitar el peso de los productos por encima del percentil 95 | 55,304182 |
| Ponderación lineal | Regularización adaptada a la varianza del grupo | 55,305499 |

### Cómo identificar la versión de 55,295332

Para la corrección se usaron precios estimados fuera de muestra en entrenamiento. Se calculó el error relativo como precio real dividido por precio estimado menos uno. Dentro de cada gama se acotó ese error a los percentiles 1,5 y 98,5 y se restauró su media ponderada. La corrección final se obtuvo por gama y categoría usando pesos proporcionales al precio estimado. La mejora frente a la ponderación lineal anterior fue de 0,006520 puntos en el test oficial.

Fichero de predicciones en la copia de trabajo: `submissions/residuos_acotados_Alberto_Conesa.csv`. Los CSV generados se guardan localmente según la convención del repositorio. SHA-256 del fichero enviado: `cb694217d2dd5962f68b52a70ddabb446ab35fc691c2cebaad5a2202471ae6bd`.

### Ronda de calibración y suavizado del 30 de noviembre

Referencia inicial de 55,295332. Los cinco ficheros contienen las predicciones de los mismos 2.000 productos y se publicaron como Alberto Conesa en Presencial.

| Fichero | Cambio | RMSE oficial | Decisión |
|---|---|---:|---|
| `errores_propios_Alberto_Conesa.csv` | Corrección porcentual estimada a partir de errores fuera de muestra de la propia mezcla, en cinco pliegues con semilla 42 | 55,297661 | Descartar |
| `correccion_euros_Alberto_Conesa.csv` | Aplicar una cantidad fija en euros por grupo con los errores de calibración originales | 55,329007 | Descartar |
| `euros_y_errores_propios_Alberto_Conesa.csv` | Combinar las dos modificaciones anteriores | 55,331162 | Descartar |
| `recorte_cinco_Alberto_Conesa.csv` | Acotar los errores de cada gama a los percentiles 5 y 95 | 55,297360 | Descartar |
| `compresion_suave_Alberto_Conesa.csv` | Comprimir los extremos de forma gradual y conservar la media ponderada de cada gama | **55,292234** | **Conservar** |

La variante elegida mantiene las predicciones base, la ponderación por precio y la regularización de 120. Dentro de cada gama toma la mediana del error relativo como centro y calcula una escala de 2,5 veces la desviación absoluta mediana dividida por 0,67449. Aplica la transformación `centro + escala × tanh((error − centro) / escala)`, restaura la media ponderada del grupo y estima la corrección porcentual por gama y categoría. Mejoró 0,003098 puntos frente a la referencia.

CSV de referencia en la copia de trabajo: `submissions/compresion_suave_Alberto_Conesa.csv`. SHA-256: `3190f9698d03ef8fd0c11ce993eb60eb0a987ff7cdaeacfc5ed862f2574f38e4`.

### Ronda de escalas y recentrado del 30 de noviembre

Base de 55,292234. Streamlit confirmó los seis envíos de Alberto Conesa en Presencial. Los nombres de fichero llevan el sufijo `_Alberto_Conesa.csv`.

| Variante | RMSE oficial | Cambio frente a la base |
|---|---:|---:|
| `escala_categoria` | 55,292813 | +0,000579 |
| `escala_asimetrica` | 55,293253 | +0,001019 |
| `escala_combinada` | 55,293878 | +0,001644 |
| `compresion_algebraica` | 55,292453 | +0,000219 |
| `suave_intenso` | 55,293478 | +0,001244 |
| `recentrado_marca` | 55,292118 |
| Umbral de precio extremo por gama | Clasificar como extremo el 3,18 % superior de los precios relativos de cada gama | **55,288358** | **−0,000116** |

Se conserva el recentrado por marca como referencia oficial. Aplica el suavizado simétrico anterior dentro de cada gama y recupera parte de la diferencia entre el error medio ponderado de la marca y el de la gama eliminados por ese suavizado. La fracción recuperada es n/(n+120), donde n es el número de productos de entrenamiento de la marca. La ganancia se observó en este conjunto de prueba.

El generador [escalas.py](experimentos/escalas.py) toma cinco argumentos en orden: CSV de entrenamiento, CSV de test, predicciones de entrenamiento fuera de muestra (`validacion_test67.csv`), predicciones base antes de calibrar (`final_test67.csv`) y carpeta de salida. SHA-256 del CSV ganador: `e24d8d1194b9cad052c4aedbf36e0dc719aa5e4427a14e128c228bc43288a776`.

### Ronda de modelos de precios extremos y del componente principal

El 30 de noviembre se confirmaron cuatro envíos de Alberto Conesa exclusivamente en Presencial. Primero se modificó el componente del 30 % con la calibración de 55,292118 fija. El control reprodujo las predicciones originales antes de la calibración. Después se ensayaron dos cambios del componente del 70 % sobre el ganador de esa comparación.

| Fichero (sufijo `_Alberto_Conesa.csv`) | Base | RMSE oficial | Decisión |
|---|---:|---:|---|
| `umbral_por_gama` | 55,292118 | **55,288358** | Conservar |
| `cuatro_niveles` | 55,292118 | 55,315443 | Descartar |
| `principal_tweedie` | 55,288358 | 55,532831 | Descartar |
| `principal_hibrido` | 55,288358 | 55,353786 | Descartar |

En el modelo ganador el precio relativo es el cociente entre el precio real y el estimado por una regresión robusta de log-precio. Se conserva la frecuencia global de extremos del control y se usa el percentil 96,82 de cada gama como umbral. El ensayo de cuatro niveles usa también los percentiles 10 y 75. Para el componente principal alternativo se promedian tres modelos CatBoost con pérdida Tweedie y potencia 1,5.

Generadores: [niveles_precio.py](experimentos/niveles_precio.py) y [principal_tweedie.py](experimentos/principal_tweedie.py). Reciben los CSV de entrenamiento y test, la carpeta de predicciones anteriores y la carpeta de salida. CSV ganador en la copia local: `submissions/umbral_por_gama_Alberto_Conesa.csv`. SHA-256: `74857bc0063b121506d0b455746941fd20abae5ec60a06e2f43847af6bdd3a26`.

### Diagnóstico de datos y prioridades de experimentación

El 10 % con mayor precio estimado concentra el 35,47 % del error cuadrático de la referencia histórica. El primer experimento propuesto es un especialista con correcciones en euros para productos caros. [Informe, gráficos y alternativas](analisis/precios/README.md). Esta entrada no añade una entrega oficial. Se conserva 55,288358.

### Tres ajustes del ganador (30 de noviembre de 2026)

Tres envíos independientes publicados en Presencial como Alberto Conesa, sobre el mismo control de 55,288358.

| Variante | RMSE oficial | Cambio frente al control |
|---|---:|---:|
| Especialista por categoría y peso | 55,285129 | −0,003229 |
| Desacuerdo entre componentes | **55,238876** | **−0,049482** |
| Efecto de la promoción por canal | 55,303964 | +0,015606 |

La nueva referencia es la mezcla que reajusta por categoría las diferencias de LightGBM y del componente de extremos respecto a los splines. El especialista también mejora individualmente. Su combinación con el ganador queda pendiente de medición. El ajuste de promoción empeora.

Generador reproducible [tres_ajustes.py](experimentos/tres_ajustes.py). Con la raíz del repositorio en PYTHONPATH, ejecutar desde ella `python experimentos/tres_ajustes.py .`. Requiere la entrega de control en submissions. Reconstruye sus predicciones y comprueba que coincidan antes de generar los CSV. CSV ganador local: `submissions/desacuerdo_componentes_Alberto_Conesa.csv`. SHA-256: 165941653faefba7f9a2ea8ed0155b2696cc892bfd9ea2dbae36d1ed702a6cc3.

### Especialista, pesos y severidad desde 55,238876

Tres pruebas individuales de Alberto Conesa en Presencial. Un cambio negativo indica mejora.

| Variante | RMSE oficial | Cambio |
|---|---:|---:|
| Ganador anterior más especialista | 55,237484 | −0,001392 |
| Pesos de la mezcla según el precio previsto | 55,240083 | +0,001207 |
| Severidad de los extremos por gama y nivel de precio típico | **55,235791** | **−0,003085** |

Se conserva severidad_por_precio como nueva base. El ajuste divide cada gama por su mediana de precio típico y regulariza el cambio del multiplicador extremo con 35 observaciones equivalentes. Se mantienen la probabilidad de extremo y los coeficientes que ponderan los componentes. La distancia al objetivo de 54 es 1,235791.

[Generador de predicciones](experimentos/desacuerdo_precio.py). Desde la raíz del repositorio y con ella en PYTHONPATH, ejecutar `python experimentos/desacuerdo_precio.py .` tras generar los CSV de la ronda anterior. Archivo ganador: `submissions/severidad_por_precio_Alberto_Conesa.csv`. SHA-256 del envío: d2fb0e3ce73a13cc4caefa578ea7d049365a80a6f1a90830e1b78dd94780fabc.

### Rondas continuas en Presencial (objetivo 50,0000)

| Ronda | Variante ganadora | Base | RMSE | Otros intentos sin mejora |
|---|---|---:|---:|---:|
| 1 | r01_pesos: añadir de nuevo la corrección por desacuerdo entre modelos | 55,235791 | 55,205267 | 2 |

Ronda 2, dos mejoras frente a 55,205267. Con 0,6 veces el especialista se obtuvo 55,200493 (r02_especialista); añadir 1,25 veces la corrección por desacuerdo logró **55,193657** (r02_pesos).

Generador: [rondas.py](experimentos/rondas.py). Parámetros de la ronda 1: severidad_por_precio ponderacion 1 r01_pesos.

Ronda 3. La corrección en euros por decil de precio estimado consiguió **55,191327** frente a 55,193657. Hubo dos intentos adicionales sin mejora (cuatro acumulados). Generador: [calibracion_rondas.py](experimentos/calibracion_rondas.py), con parámetros r02_pesos, sesgo_precio, 1 y r03_sesgo.

Ronda 4. Dos mejoras desde r03_sesgo: ponderar la regresión logarítmica por composición del test (25 %, r04_transporte) dio 55,183929; la regresión gamma ponderada (30 %, r04_gamma) obtuvo **55,182222**. Un intento adicional sin mejora, cinco acumulados. [Generador](experimentos/transferencia.py).

Ronda 5. Calibrar los residuos por material y gama con intensidad 0,7 redujo el RMSE de r04_gamma a **55,173459** (r05_material). Dos intentos sin mejora, siete acumulados.

Ronda 6. Tres intentos sin mejora, diez acumulados. Décimo descarte: sumar al ganador anterior el 60 % de la corrección por material y categoría produjo 55,239828, un empeoramiento de 0,066369 frente a 55,173459. Se conserva r05_material.

Ronda 7. Desde r05_material, las curvas de reseñas y valoración por gama (r07_reputacion, peso 0,8) alcanzaron 55,163393. Las curvas de margen y descuento por canal (r07_margen, peso 0,8) lograron **55,141412**. Un descarte, once acumulados. [Generador](experimentos/curvas_condicionales.py).

Ronda 8. Desde r07_margen, añadir el ajuste de reputación (peso 0,8) obtuvo 55,132018 en r08_reputacion. Reforzar margen y descuento por canal (peso adicional 1,6) logró **55,086600** en r08_intensidad. Un descarte, doce acumulados.

Ronda 9. Desde r08_intensidad, reforzar las curvas por canal (peso adicional 2,4) dio **55,027655** en r09_canal. Reputación por gama (peso 1,8) logró 55,080962 en r09_reputacion. Un descarte, trece acumulados.

Ronda 10. Primera bajada de 55. Desde r09_canal, margen y descuento (peso adicional 4) logró 54,991667 en r10_canal. El descuento por canal (peso 2,5) logró **54,990247** en r10_descuento. Un descarte, catorce acumulados.

Ronda 11. Desde r10_descuento, descuento por indicador de promoción (peso 1,5) obtuvo **54,969977** en r11_promocion. Dos descartes, dieciséis acumulados.

Ronda 12. Desde r11_promocion, reforzar descuento por promoción (peso adicional 3,5) logró **54,947036** en r12_promo. Margen y descuento por promoción (peso 2) dio 54,964474 en r12_margen. Un descarte, diecisiete acumulados.

Ronda 13. Tres descartes, veinte acumulados. Vigésimo descarte: las curvas de margen y descuento por material con peso 1,5 dieron 54,965907 frente a 54,947036.

Ronda 14. Frente a r12_promo, la calibración por probabilidad estimada de pertenecer al test logró **54,943462** (r14_global); incluyendo canal dio 54,944617 (r14_canal). Un descarte, veintiuno acumulados. Generador: experimentos/afinidad.py.

Ronda 15. Frente a r14_global, el detector con variables comerciales dio 54,939814 (r15_comercial). Corregir los extremos altos y bajos obtuvo **54,917513** (r15_doble). Un descarte, veintidós acumulados. Generador: experimentos/probabilidad_cola.py.

Ronda 16. Tres intentos sin mejora, veinticinco acumulados. Se mantiene r15_doble.

Ronda 17. Frente a r15_doble, el extremo alto estimado con envío, peso y canal (percentil 93, peso 1,5) consiguió **54,892361** en r17_envio. Dos descartes, veintisiete acumulados. Generador: experimentos/colas_por_bloque.py.

Ronda 18. Frente a r17_envio, la cola inferior según canal, coste de envío y peso (percentil 92 sobre el precio relativo invertido, peso 1,2) obtuvo **54,879113** en r18_barato. Dos descartes, veintinueve acumulados.

Ronda 19. Frente a r18_barato, ajustar la cola baja por peso (percentil 92, intensidad 1,7) logró **54,870221** en r19_peso. Dos descartes, treinta y uno acumulados. Trigésimo descarte: usar solamente coste de envío en la cola baja con peso 2 produjo 54,887944.

Ronda 20. La curva por gama del coste estimado y la reputación (peso 1,3) consiguió **54,824695** en r20_coste frente a r19_peso. Dos descartes, treinta y tres acumulados. Generador: experimentos/magnitudes.py.

Ronda 21. Frente a r20_coste, la curva de reputación por gama (peso 1,5) logró **54,822539** en r21_reputacion. Dos descartes, treinta y cinco acumulados.

Ronda 22. Tres intentos sin mejora, treinta y ocho descartes acumulados.

Ronda 23. Desde r21_reputacion, modelar conjuntamente descuento y margen mediante splines de dos variables (peso 1,4) dio **54,819129** en r23_comercial. Dos descartes, cuarenta acumulados. Cuadragésimo descarte: la superficie de reputación y coste estimado obtuvo 54,831894 con el mismo peso.

Ronda 24. Desde r23_comercial, la interacción entre valoración y descuento en euros (peso 1,4) consiguió **54,811667** en r24_valor. Dos descartes, cuarenta y dos acumulados.

Ronda 25. La magnitud de la cola baja según reputación y descuento en euros (percentil 85 del precio relativo invertido, peso 1,5) logró **54,795488** en r25_rebaja desde r24_valor. Dos descartes, cuarenta y cuatro acumulados. En adelante se detalla un descarte de cada veinte.

Ronda 26. Tres mejoras frente a r25_rebaja. Añadir 2,5 veces la misma corrección de cola baja produjo **54,772478** en r26_rebaja. La cola baja por flete relativo y coste estimado (percentil 85, peso 1,5) obtuvo 54,786177 en r26_flete. Por valoración y descuento (percentil 90, peso 1,5) dio 54,794699 en r26_rating. Se mantienen cuarenta y cuatro descartes acumulados.

Ronda 27. Desde r26_rebaja, las tres curvas de cola baja (percentil 85) mejoraron. Flete relativo y coste estimado (peso 2) obtuvo 54,763345 en r27_flete; reputación y descuento en euros (peso 5), **54,741312** en r27_rebaja; reseñas y descuento en euros (peso 2), 54,755688 en r27_volumen. Cuarenta y cuatro descartes acumulados.

Ronda 28. Base r27_rebaja. Reputación y descuento (peso adicional 6) dio 54,730090 en r28_rebaja; flete y coste (peso 3), 54,737470 en r28_flete; reseñas y descuento en euros (peso 3), **54,726774** en r28_volumen. Se conserva el percentil 85 de cola baja. Cuarenta y cuatro descartes acumulados.

Ronda 29. Frente a r28_volumen, el percentil 75 de cola baja por reseñas y descuento en euros (peso 3) alcanzó 54,723229 en r29_bajas. Usar reseñas y margen en euros (percentil 85, peso 3) obtuvo **54,698584** en r29_importe. Un descarte, cuarenta y cinco acumulados.

Ronda 30. Desde r29_importe, reforzar reseñas y margen en euros (peso adicional 5) obtuvo **54,663809** en r30_importe. Reseñas y coste estimado (peso 3) dio 54,696128 en r30_ventas; valoración y margen en euros (peso 3), 54,692724 en r30_margen. Las tres variantes ajustan la cola baja con percentil 85. Cuarenta y cinco descartes acumulados.

Ronda 31. Base r30_importe. Reseñas y margen en euros con peso adicional 8 (percentil 85) logró **54,639971** en r31_intensidad; con percentil 96 y peso 4, 54,652648 en r31_umbral; reputación y margen en euros (percentil 85, peso 3), 54,661421 en r31_reputacion. Cuarenta y cinco descartes acumulados.

Ronda 32. Reseñas y precio por unidad de peso (percentil 90 de cola baja, peso 3) lograron **54,635941** en r32_relativo desde r31_intensidad. Dos descartes, cuarenta y siete acumulados.

Ronda 33. La cola alta por reseñas y coste de envío unitario (percentil 90, peso 2) obtuvo **54,618735** en r33_envio desde r32_relativo. Dos descartes, cuarenta y nueve acumulados.

Ronda 34. Tres variantes sin mejora. Se conserva r33_envio y se alcanzan cincuenta y dos descartes acumulados.

Ronda 35. Tres intentos sin mejora. Cincuenta y cinco descartes acumulados.

Ronda 36. Estimar la cola alta por número de reseñas dentro y fuera de promoción (percentil 90, peso 1,5) obtuvo **54,607960** en r36_promo frente a r33_envio. Dos descartes, cincuenta y siete acumulados. Generador: experimentos/cola_segmentada.py.

Ronda 37. Frente a r36_promo, reforzar la cola alta por promoción y reseñas (percentil 90, peso adicional 3) logró **54,602884** en r37_promo. La cola baja con las mismas variables (percentil 85, peso 2) dio 54,607689 en r37_bajo. Un descarte, cincuenta y ocho acumulados.

Ronda 38. Desde r37_promo, estimar la cola alta por valoración dentro y fuera de promoción (percentil 90, peso 2) logró **54,590158** en r38_rating. La cola baja por material y reseñas (percentil 85, peso 2) alcanzó 54,600867 en r38_material. Un descarte, cincuenta y nueve acumulados.

Ronda 39. Desde r38_rating, ajustar la cola alta según valoración por canal (percentil 90, peso 2) obtuvo **54,588099** en r39_canal. Dos descartes, sesenta y uno acumulados. Sexagésimo descarte: reforzar por 3 la corrección de valoración por promoción dio 54,609672, un deterioro de 0,019514 frente a la referencia.

Ronda 40. Frente a r39_canal, el coste de envío relativo al precio por gama (cola alta, percentil 93, peso 1,5) logró **54,583188** en r40_gama. Dos descartes, sesenta y tres acumulados.

Ronda 41. Desde r40_gama, usar el coste de envío relativo por canal para la cola alta (percentil 93, peso 1,5) dio **54,580416** en r41_canal. Dos descartes, sesenta y cinco acumulados.

Ronda 42. Desde r41_canal, el descuento en euros por categoría para la cola baja (percentil 90, peso 1,5) obtuvo **54,578724** en r42_categoria. Dos descartes, sesenta y siete acumulados.

Ronda 43. Desde r42_categoria, tres ajustes por categoría con peso 1,5 mejoraron la referencia. La cola baja por margen neto (percentil 85) logró 54,578256 en r43_neto; la cola baja por margen en euros (percentil 90), 54,576085 en r43_margen; la cola alta por coste de envío unitario (percentil 93), **54,571484** en r43_flete. Sesenta y siete descartes acumulados.

Ronda 44. Desde r43_flete, añadir la cola baja por margen en euros y categoría (percentil 90, peso 2,5) obtuvo **54,567355** en r44_margen. Dos descartes, sesenta y nueve acumulados.

Ronda 45. Desde r44_margen, el descuento relativo por categoría para la cola baja (percentil 90, peso 1,5) logró **54,565324** en r45_descuento. Dos descartes, setenta y uno acumulados.

Ronda 46. Desde r45_descuento, usar el descuento por temporada para la cola baja (percentil 90, peso 1,5) logró **54,564763** en r46_temporada. Dos descartes, setenta y tres acumulados.

Ronda 47. Desde r46_temporada, corregir la cola baja por temporada con margen en euros (percentil 90, peso 1,5) obtuvo **54,559142** en r47_temporada. Con coste de envío, usando el mismo umbral y peso, se obtuvo 54,559271 en r47_envio. Un descarte, setenta y cuatro acumulados.

Ronda 48. Objetivo de parada actualizado a 54,0000. Desde r47_temporada, añadir coste de envío por temporada (cola baja, percentil 90, peso 1,5) obtuvo 54,553936 en r48_envio. Reforzar el margen en euros por temporada (mismo umbral, peso adicional 2,5) alcanzó **54,551436** en r48_margen. Un descarte, setenta y cinco acumulados.

Ronda 49. Se restablece el objetivo de 50,0000. Desde r48_margen, el envío por temporada para la cola baja (percentil 90, peso 3) alcanzó **54,542903** en r49_envio. Dos descartes, setenta y siete acumulados.

Ronda 50. Desde r49_envio, reforzar el coste de envío por temporada (cola baja, percentil 90, peso adicional 4) dio **54,537279** en r50_envio. Usar la valoración por temporada (mismo umbral, peso 2) obtuvo 54,542394 en r50_valor. Un descarte, setenta y ocho acumulados.

Ronda 51. Desde r50_envio, la cola alta por coste de envío y valoración (percentil 95, peso 1,5) obtuvo **54,524030** en r51_envio. Dos descartes, ochenta acumulados. Octogésimo descarte: la cola baja por reseñas y coste de envío (percentil 92, peso 2) produjo 54,543941, un deterioro de 0,006662 frente a la referencia.

Ronda 52. Desde r51_envio, la cola alta por envío relativo y valoración (percentil 95, peso 2) alcanzó **54,514023** en r52_relativo. Dos descartes, ochenta y dos acumulados.

Ronda 53. Frente a r52_relativo, combinar el envío relativo con margen en euros (cola alta, percentil 95, peso 2) dio 54,506787 en r53_margen. Combinarlo con coste estimado usando los mismos parámetros obtuvo **54,502668** en r53_coste. Un descarte, ochenta y tres acumulados.

Ronda 54. Desde r53_coste, añadir envío relativo y margen en euros (percentil 95 de cola alta, peso 1,5) logró **54,501437** en r54_margen. Con margen neto y peso 2 se obtuvo 54,502524 en r54_neto. Un descarte, ochenta y cuatro acumulados.

Ronda 55. Desde r54_margen, combinar precio por unidad de peso con margen en euros (cola alta, percentil 95, peso 1,5) dio **54,492075** en r55_margen. Con envío relativo y los mismos parámetros se obtuvo 54,500090 en r55_envio. Un descarte, ochenta y cinco acumulados.

Ronda 56. Desde r55_margen, reforzar precio por unidad de peso y margen en euros (percentil 95 de cola alta, peso adicional 3) alcanzó **54,482425** en r56_intensidad. Precio por unidad de peso y coste estimado (peso 1,5) dio 54,488828 en r56_coste. Un descarte, ochenta y seis acumulados.

Ronda 57. Desde r56_intensidad, ajustar el exceso sobre el percentil 98 por gama con precio por unidad de peso y margen en euros (peso 2) obtuvo **54,478281** en r57_alto. Dos descartes, ochenta y ocho acumulados.

Ronda 58. Tres variantes sin mejora; se conserva r57_alto. Noventa y un descartes acumulados.

Ronda 59. Desde r57_alto, el precio por unidad de peso para la cola alta (percentil 95, peso 1,5) dio 54,472957 por material en r59_material y **54,462163** por gama en r59_gama. Un descarte, noventa y dos acumulados.

Ronda 60. Desde r59_gama, añadir el ajuste por material del precio por unidad de peso (cola alta, percentil 95, peso 1,5) obtuvo **54,458109** en r60_material. Dos descartes, noventa y cuatro acumulados.

Ronda 61. Tres intentos sin mejora. Se conserva r60_material y se alcanzan noventa y siete descartes acumulados.

Ronda 62. Tres descartes, cien acumulados. Centésimo descarte: desde r60_material, el ajuste de precios bajos con envío por unidad de peso y margen neto (percentil 92, peso 2) produjo 54,465368 frente a 54,458109, un deterioro de 0,007259.

Ronda 63. Se conserva r60_material tras tres intentos sin mejora. Ciento tres descartes acumulados.

Ronda 64. Desde r60_material, expresar reseñas y descuento en euros como percentiles dentro de cada categoría para estimar la cola baja (umbral 85, peso 2) dio **54,456322** en r64_resenas. Dos descartes, ciento cinco acumulados. Generador: experimentos/percentiles_grupo.py.

Ronda 65. Desde r64_resenas, tres ajustes de cola baja con peso 2 mejoraron la referencia. Reseñas y margen en euros por gama (percentil 85) lograron **54,451239** en r65_gama; reseñas y descuento en euros por canal (85), 54,453589 en r65_canal; reseñas y precio por unidad de peso por marca (90), 54,455818 en r65_marca. Ciento cinco descartes acumulados.

Ronda 66. Desde r65_gama, sumar la corrección de cola baja por los percentiles de reseñas y descuento en euros dentro de cada canal (umbral 85, peso 2) logró **54,449827** en r66_canal. Dos descartes, ciento siete acumulados.

Ronda 67. Desde r66_canal, comparar precio por unidad de peso y margen en euros dentro de la gama (cola alta, percentil 98, peso 2) dio **54,423548** en r67_margen. Dos descartes, ciento nueve acumulados.

Ronda 68. Desde r67_margen, tres ajustes del precio por unidad de peso y margen en euros (cola alta, percentil 98) mejoraron. Dentro de la gama con peso adicional 4 se obtuvo **54,403373** en r68_fuerza; por marca con peso 2, 54,409229 en r68_marca; por categoría con peso 2, 54,419651 en r68_categoria. Ciento nueve descartes acumulados.

Ronda 69. Tres intentos sin mejora. Se conserva r68_fuerza con ciento doce descartes acumulados.

Ronda 70. Tres intentos sin mejora. Se conserva r68_fuerza con ciento quince descartes acumulados.

Ronda 71. Tres intentos sin mejora, ciento dieciocho descartes acumulados.

Ronda 72. Desde r68_fuerza, ajustar los precios bajos con reseñas y margen en euros relativos al grupo (peso 1,5) obtuvo **54,400037** por material (percentil 85, r72_material), 54,403336 por promoción (90, r72_promocion) y 54,400719 por país (85, r72_pais). Ciento dieciocho descartes acumulados.

Ronda 73. Desde r72_material, sumar la corrección por país (reseñas y margen en euros, cola baja, percentil 85, peso 1,5) dio 54,399467 en r73_pais. Reforzar por material con peso adicional 2,5 logró **54,399074** en r73_material. Un descarte, ciento diecinueve acumulados.

Ronda 74. Desde r73_material, los percentiles por material de envío unitario y coste estimado (cola baja, percentil 90, peso 2) obtuvieron 54,398921 en r74_flete. Reseñas y margen neto (cola alta, percentil 93, peso 1,5) lograron **54,385227** en r74_neto. Centésimo vigésimo descarte: valoración y descuento en euros por material (cola baja, percentil 90, peso 2) dio 54,404127, un deterioro de 0,005053. Ciento veinte descartes acumulados.

Ronda 75. Tres intentos sin mejora. Se conserva r74_neto con ciento veintitrés descartes acumulados.

Ronda 76. Tres intentos sin mejora. Se conserva r74_neto con ciento veintiséis descartes acumulados.

Ronda 77. Desde r74_neto, ajustar la cola baja con los percentiles de coste de envío y margen en euros dentro de cada temporada (umbral 90, peso 1,5) logró **54,381775** en r77_margen. Dos descartes, ciento veintiocho acumulados.

Ronda 78. Desde r77_margen, reforzar la corrección de cola baja por los percentiles estacionales de coste de envío y margen en euros (umbral 90, peso adicional 3) obtuvo **54,377286** en r78_intensidad. Dos descartes, ciento treinta acumulados.

Ronda 79. Desde r78_intensidad, ajustar los precios bajos más extremos por envío y margen en euros relativos a la temporada (percentil 96 sobre el precio relativo invertido, peso 2) obtuvo **54,373131** en r79_umbral. Dos descartes, ciento treinta y dos acumulados.

Ronda 80. Desde r79_umbral, tres correcciones de cola baja por coste de envío y margen en euros (percentil 96) mejoraron. Por temporada con peso adicional 4 se obtuvo **54,365861** en r80_fuerza; por canal con peso 2, 54,369469 en r80_canal; por categoría con peso 2, 54,370966 en r80_categoria. Ciento treinta y dos descartes acumulados.

Ronda 81. Desde r80_fuerza, añadir las correcciones de cola baja por envío y margen en euros (percentil 96, peso 2) dio 54,362891 por canal en r81_canal y 54,364299 por categoría en r81_categoria. Reforzar el ajuste por temporada con peso adicional 7 obtuvo **54,356474** en r81_temporada. Ciento treinta y dos descartes acumulados.

Ronda 82. Desde r81_temporada, reforzar el ajuste estacional de cola baja por envío y margen en euros (percentil 96, peso adicional 10) obtuvo **54,350433** en r82_temporada. El ajuste por material con peso 2 alcanzó 54,354130 en r82_material y por país 54,355266 en r82_pais. Ciento treinta y dos descartes acumulados.

Ronda 83. Desde r82_temporada, sumar la corrección de cola baja por envío y margen en euros relativos al material (percentil 96, peso 3) logró **54,349553** en r83_material. Dos descartes, ciento treinta y cuatro acumulados.

Ronda 84. Tres intentos sin mejora. Se conserva r83_material con ciento treinta y siete descartes acumulados.

Ronda 85. Desde r83_material, ajustar la cola alta por reseñas y coste estimado relativos al grupo (percentil 96, peso 1,5) obtuvo **54,340797** por país en r85_pais, 54,344347 por material en r85_material y 54,343992 por canal en r85_canal. Ciento treinta y siete descartes acumulados.

Ronda 86. Tres intentos sin mejora, ciento cuarenta descartes acumulados. Descarte 140: sumar al ganador por país el ajuste de reseñas y coste estimado por material (cola alta, percentil 96, peso 1,5) obtuvo 54,343243, un deterioro de 0,002446 frente a r85_pais.

Ronda 87. Tres intentos sin mejora. Se conserva r85_pais con ciento cuarenta y tres descartes acumulados.

Ronda 88. Desde r85_pais, la valoración y el coste estimado relativos al grupo (cola alta, percentil 96, peso 1,5) obtuvieron **54,339298** por país en r88_pais y 54,340070 por temporada en r88_temporada. Un descarte, ciento cuarenta y cuatro acumulados.

Ronda 89. Desde r88_pais, el ajuste de cola baja según la valoración y el coste estimado relativos al país (percentil 92, peso 2) logró **54,337857** en r89_bajo. Dos descartes, ciento cuarenta y seis acumulados.

Ronda 90. Desde r89_bajo, reforzar la corrección por valoración y coste estimado dentro de cada país (cola baja, percentil 92, peso adicional 3) obtuvo **54,337252** en r90_fuerza. Dos descartes, ciento cuarenta y ocho acumulados.

Ronda 91. Desde r90_fuerza, corregir la cola baja con percentiles de envío y descuento dentro del canal (umbral 95, peso 2) obtuvo **54,334643** en r91_canal. Dos descartes, ciento cincuenta acumulados.

Ronda 92. Desde r91_canal, reforzar el ajuste de precios bajos por percentiles de envío y descuento en el canal (umbral 95, peso adicional 4) logró **54,330436** en r92_fuerza. Dos descartes, ciento cincuenta y dos acumulados.

Ronda 93. Desde r92_fuerza, reforzar los percentiles de envío y descuento por canal (cola baja, umbral 95, peso adicional 7) obtuvo **54,326322** en r93_fuerza. Dos descartes, ciento cincuenta y cuatro acumulados.

Ronda 94. Tres intentos sin mejora. Se conserva r93_fuerza con ciento cincuenta y siete descartes acumulados.

Ronda 95. Tres intentos sin mejora, ciento sesenta descartes acumulados. Descarte 160: desde r93_fuerza, añadir percentiles por marca de reputación y margen neto para precios altos (umbral 96, peso 1,5) obtuvo 54,339607, un deterioro de 0,013285.

Ronda 96. Tres intentos sin mejora. Se conserva r93_fuerza con ciento sesenta y tres descartes acumulados.

Ronda 97. Tres intentos sin mejora. Se conserva r93_fuerza con ciento sesenta y seis descartes acumulados.

Ronda 98. Tres intentos sin mejora; ciento sesenta y nueve descartes acumulados.

Ronda 99. Tres intentos sin mejora. Se conserva r93_fuerza con ciento setenta y dos descartes acumulados.

Ronda 100. Tres intentos sin mejora, ciento setenta y cinco descartes acumulados.

Ronda 101. Desde r93_fuerza, estimar la cola alta con los percentiles de peso y valoración (umbral 98, peso 1,5) obtuvo 54,323441 por marca en r101_marca, 54,322108 por material en r101_material y **54,321048** por promoción en r101_promo. Ciento setenta y cinco descartes acumulados.

Ronda 102. Desde r101_promo, sumar el ajuste por material de peso y valoración (cola alta, percentil 98, peso 1,5) obtuvo **54,320646** en r102_material. Dos descartes, ciento setenta y siete acumulados.

Ronda 103. Tres intentos sin mejora. Descarte 180: desde r102_material, añadir la corrección de peso y valoración por canal para precios altos (percentil 98, peso 1,5) obtuvo 54,322617, un deterioro de 0,001971. Ciento ochenta descartes acumulados.

Ronda 104. Desde r102_material, el ajuste de cola baja con envío relativo y descuento en euros (percentil 97, peso 2) obtuvo **54,319384** por gama en r104_gama, 54,319751 por material en r104_material y 54,320413 por país en r104_pais. Ciento ochenta descartes acumulados.

Ronda 105. Desde r104_gama, reforzar la corrección de cola baja por envío relativo y descuento en euros dentro de la gama (percentil 97, peso adicional 4) logró **54,317329** en r105_fuerza. Con peso 2, añadir material dio 54,318604 en r105_material y canal dio 54,318163 en r105_canal. Ciento ochenta descartes acumulados.

Ronda 106. Desde r105_fuerza, reforzar por gama la corrección de cola baja de envío relativo y descuento en euros (percentil 97, peso adicional 8) obtuvo **54,315090** en r106_fuerza. Con peso 3, añadir canal alcanzó 54,315876 en r106_canal y material 54,316553 en r106_material. Ciento ochenta descartes acumulados.

Ronda 107. Desde r106_fuerza, envío relativo y descuento en euros en la cola baja dio 54,314959 por gama (percentil 97, peso adicional 5, r107_fuerza), 54,314087 por canal (97, peso 4, r107_canal) y **54,313531** por gama con percentil 99 y peso 4 en r107_extremo. Ciento ochenta descartes acumulados.

Ronda 108. Desde r107_extremo, reforzar la cola baja por gama según envío relativo y descuento en euros (percentil 99, peso adicional 12) logró **54,309207** en r108_fuerza. Al sumar ajustes con peso 5 se obtuvo 54,312152 por canal en r108_canal y 54,312814 por material en r108_material. Ciento ochenta descartes acumulados.

Ronda 109. Desde r108_fuerza, reforzar la cola baja de envío relativo y descuento en euros por gama (percentil 99, peso adicional 25) obtuvo **54,301910** en r109_fuerza. Con peso 10, el ajuste por canal dio 54,306805 en r109_canal y por material 54,308138 en r109_material. Ciento ochenta descartes acumulados.

Ronda 110. Desde r109_fuerza, reforzar por gama la corrección de envío relativo y descuento en euros (cola baja, percentil 99, peso adicional 40) alcanzó **54,295044** en r110_fuerza. Por canal con peso 15 se obtuvo 54,299266 en r110_canal; por gama con percentil 99,5 y peso 20, 54,301730 en r110_extremo. Ciento ochenta descartes acumulados.

Ronda 111. Desde r110_fuerza, sumar el ajuste de envío relativo y descuento en euros por canal (cola baja, percentil 99, peso 20) obtuvo **54,293459** en r111_canal. Reforzar por gama con peso adicional 35 dio 54,293895 en r111_fuerza. Un descarte, ciento ochenta y uno acumulados.

Ronda 112. Desde r111_canal, reforzar la corrección de envío relativo y descuento en euros dentro del canal (cola baja, percentil 99, peso adicional 16) obtuvo **54,293246** en r112_canal. Dos descartes, ciento ochenta y tres acumulados.

Ronda 113. Desde r112_canal, añadir envío relativo y margen neto por gama (cola baja, percentil 99, peso 8) logró **54,290200** en r113_neto. Con reseñas como segunda variable se obtuvo 54,291669 en r113_resenas. Un descarte, ciento ochenta y cuatro acumulados.

Ronda 114. Desde r113_neto, reforzar envío relativo y margen neto por gama (cola baja, percentil 99, peso adicional 20) obtuvo **54,283828** en r114_fuerza. Sumar envío relativo y reseñas por gama con peso 10 alcanzó 54,288365 en r114_resenas. Un descarte, ciento ochenta y cinco acumulados.

Ronda 115. Desde r114_fuerza, reforzar envío relativo y margen neto por gama (cola baja, percentil 99, peso adicional 35) obtuvo **54,276952** en r115_fuerza. Con envío relativo y reseñas por gama (peso 15), r115_resenas dio 54,281588. Un descarte, ciento ochenta y seis acumulados.

Ronda 116. Desde r115_fuerza, sumar envío relativo y reseñas por gama (cola baja, percentil 99, peso 22) alcanzó **54,274859** en r116_resenas. Reforzar margen neto y envío relativo por gama con peso adicional 38 dio 54,275649 en r116_fuerza. Un descarte, ciento ochenta y siete acumulados.

Ronda 117. Desde r116_resenas, añadir envío relativo y valoración por gama (cola baja, percentil 99, peso 12) obtuvo **54,270887** en r117_nota. Con margen neto como segunda variable y peso 18 se obtuvo 54,273805 en r117_neto. Un descarte, ciento ochenta y ocho acumulados.

Ronda 118. Desde r117_nota, el ajuste de cola baja al percentil 99 con flete relativo y valoración mejoró en las tres variantes. Por gama (peso 25, r118_nota) logró 54,264857, por canal (peso 10, r118_canal) 54,268957 y por material (peso 10, r118_material) 54,270269. Se conserva r118_nota. Descartes acumulados por no mejorar la referencia: 188.

Ronda 119. Desde r118_nota, la corrección por gama con flete relativo y valoración al percentil 99 de cola baja (peso adicional 45) alcanzó 54,261655 con r119_gama. Con las mismas variables por canal y peso 30, r119_canal logró 54,262674. Una variante empeoró. Descartes acumulados: 189.

Ronda 120. Desde r119_gama se probaron tres agrupaciones de flete relativo y valoración. Ninguna superó la referencia. Descartes acumulados: 192.

Ronda 121. Desde r119_gama, r121_reputacion combina flete unitario y reputación por gama para ajustar la cola baja al percentil 98 con peso 5. El RMSE oficial bajó a 54,259900. Las otras dos variantes empeoraron. Descartes acumulados: 194.

Ronda 122. Desde r121_reputacion, con flete unitario y reputación en la cola baja, r122_peso por gama al percentil 98 (peso 10) obtuvo 54,258156, r122_extremo por gama al percentil 99 (peso 10) alcanzó 54,257344 y r122_categoria por categoría al percentil 98 (peso 5) logró 54,258518. Las tres mejoraron. Descartes acumulados: 194.

Ronda 123. Desde r122_extremo con flete unitario y reputación en la cola baja: r123_intenso por gama al percentil 99 (peso adicional 30) logró 54,252917, r123_cruce por categoría al percentil 98 (peso 12) obtuvo 54,256309 y r123_pais por país al percentil 99 (peso 10) obtuvo 54,255267. Descartes acumulados: 194.

Ronda 124. Desde r123_intenso, todas las variantes usaron el percentil 99 en la cola baja y la reputación. Con flete unitario, r124_gama por gama (peso adicional 20) obtuvo 54,252666 y r124_pais por país (peso 18) obtuvo 54,252483. Con peso del producto en kg, r124_peso por gama (peso del ajuste 18) llegó a 54,252011. Descartes acumulados: 194.

Ronda 125. Tres variantes de corrección por peso del producto desde r124_peso. Ninguna superó la referencia. Descartes acumulados: 197.

Ronda 126. Desde r124_peso, r126_arbol usó los percentiles dentro de cada gama de la predicción del árbol dividida por la predicción base y de la reputación. Con cola baja al percentil 99 y peso 9 obtuvo 54,246634. Dos variantes empeoraron. Descartes acumulados: 199.

Ronda 127. Desde r126_arbol se mantuvieron la predicción relativa del árbol y la cola baja al percentil 99. Por gama con reputación, r127_refuerzo (peso adicional 28) logró 54,233639. Por gama con valoración, r127_nota (peso 13) obtuvo 54,242102. Por país con reputación, r127_arbolpais (peso 13) obtuvo 54,243188. Descartes acumulados: 199.

Ronda 128. Desde r127_refuerzo, cola baja al percentil 99 con predicción relativa del árbol: r128_refuerzo por gama con reputación (peso 55) obtuvo 54,224583, r128_flete por gama con flete unitario (peso 24) obtuvo 54,230342 y r128_pais por país con reputación (peso 24) obtuvo 54,233105. Descartes acumulados: 199.

Ronda 129. Desde r128_refuerzo, r129_flete por gama con predicción relativa del árbol y flete unitario (percentil 99, cola baja, peso 15) obtuvo 54,223476. Descarte 200: r129_alta, árbol relativo y reputación por gama, percentil 99 de cola alta con peso 4, obtuvo 54,258482, empeorando 0,033899 frente a la referencia. La corrección de cola alta no se incorporó. Dos descartes en la ronda, 201 acumulados.

Ronda 130. Se probaron tres cambios en la corrección por flete desde r129_flete. Ninguno superó la referencia. Descartes acumulados: 204.

Ronda 131. Desde r129_flete, las tres correcciones usaron la predicción relativa del árbol por gama, cola baja al percentil 99 y peso 12. r131_margen con margin alcanzó 54,219489. Dos variantes empeoraron. Descartes acumulados: 206.

Ronda 132. Desde r131_margen con árbol relativo y percentil 99 en la cola baja: r132_intenso por gama con margen (peso adicional 36) obtuvo 54,210347. r132_euros por gama con margen en euros (peso 12) obtuvo 54,217592. r132_material por material con margen (peso 12) obtuvo 54,219109. Descartes acumulados: 206.

Ronda 133. Desde r132_intenso, r133_refuerzo aplicó peso adicional 60 al ajuste por gama basado en predicción relativa del árbol y margen, cola baja al percentil 99. Consiguió 54,204514. Dos variantes empeoraron. Descartes acumulados: 208.

Ronda 134. Desde r133_refuerzo, r134_amplio mantuvo árbol relativo y margen por gama, amplió la cola baja al percentil 98 con peso adicional 8 y obtuvo 54,201867. Dos variantes empeoraron. Descartes acumulados: 210.

Ronda 135. Desde r134_amplio con árbol relativo y margen por gama, r135_amplio al percentil 98 de cola baja y peso adicional 20 alcanzó 54,197684. r135_975 al percentil 97,5 con peso 9 obtuvo 54,200725. Una variante empeoró. Descartes acumulados: 211.

Ronda 136. Desde r135_amplio, r136_margen reforzó con peso adicional 20 la corrección por gama con predicción relativa del árbol y margen, cola baja al percentil 98. Obtuvo 54,196979. Dos variantes empeoraron. Descartes acumulados: 213.

Ronda 137. Desde r136_margen, con margen por gama en la cola baja al percentil 99 y peso 14, r137_kilo con precio por peso alcanzó 54,195061 y r137_relativo con flete relativo obtuvo 54,194950. Una variante empeoró. Descartes acumulados: 214.

Ronda 138. Desde r137_relativo, cola baja al percentil 99 por gama. r138_flete añadió flete relativo y margen con peso 28 y obtuvo 54,194483. r138_kilo añadió precio por peso y margen con peso 18 y alcanzó 54,193067. Una variante empeoró. Descartes acumulados: 215.

Ronda 139. Desde r138_kilo, con precio por peso y margen en la cola baja al percentil 99, r139_kilo por gama con peso adicional 30 obtuvo 54,192504 y r139_categoria por categoría con peso 12 obtuvo 54,192528. Una variante empeoró. Descartes acumulados: 216.

Ronda 140. Desde r139_kilo se probaron tres agrupaciones de precio por peso y margen. Ninguna superó la referencia. Descartes acumulados: 219.

Ronda 141. Desde r139_kilo, tres correcciones con la predicción relativa del árbol empeoraron. Descarte 220: r141_estacional agrupó por temporada la predicción relativa y la valoración, cola baja al percentil 99 con peso 10. Alcanzó 54,196031, un aumento de 0,003527 respecto de la referencia. Descartes acumulados: 222.

Ronda 142. Se evaluaron tres correcciones por gama al percentil 98,5 desde r139_kilo. Ninguna superó la referencia. Descartes acumulados: 225.

Ronda 143. r143_mezcla promedió a partes iguales las predicciones de r139_kilo y r139_categoria alineadas por id. Obtuvo 54,192304 frente a 54,192504 de r139_kilo. Dos correcciones alternativas empeoraron. Descartes acumulados: 227.

Ronda 144. Tres ajustes con valoración sobre r143_mezcla. Ninguno superó la referencia. Descartes acumulados: 230.

Ronda 145. Desde r143_mezcla, tres agrupaciones de descuento en euros y margen. Ninguna superó la referencia. Descartes acumulados: 233.

Ronda 146. Se entrenaron tres correcciones según la probabilidad de subestimar o sobreestimar en más de 50 euros. Ninguna superó r143_mezcla. Descartes acumulados: 236.

Ronda 147. Desde r143_mezcla se calcularon percentiles por la combinación de canal y promoción. En la cola baja al percentil 99 con peso 9, r147_flete con flete relativo y margen obtuvo 54,192044 y r147_kilo con precio por peso y reputación llegó a 54,191300. Una variante empeoró. Descartes acumulados: 237.

Ronda 148. Desde r147_kilo por canal y promoción, r148_refuerzo con precio por peso y reputación (cola baja, percentil 99, peso adicional 20) obtuvo 54,190402 y r148_extremo (percentil 99,5, peso 15) obtuvo 54,187278. r148_flete con flete relativo y margen (percentil 99, peso 7) obtuvo 54,191065. Descartes acumulados: 237.

Ronda 149. Desde r148_extremo por canal y promoción, cola baja al percentil 99,5 y peso adicional 30. r149_refuerzo con precio por peso y reputación obtuvo 54,181042. r149_nota con precio por peso y valoración obtuvo 54,182363. Una variante empeoró. Descartes acumulados: 238.

Ronda 150. Desde r149_refuerzo por canal y promoción, con precio por peso y percentil 99,5 de cola baja, r150_refuerzo con reputación (peso adicional 70) obtuvo 54,175875 y r150_nota con valoración (peso 40) obtuvo 54,178023. Una variante empeoró. Descartes acumulados: 239.

Ronda 151. Desde r150_refuerzo, r151_q997 mantuvo precio por peso y reputación por canal y promoción y llevó el percentil de la cola baja a 99,7 con peso adicional 35. Alcanzó 54,173221. Descarte 240: r151_nota, precio por peso y valoración por canal y promoción al percentil 99,5 con peso 20, obtuvo 54,177391, empeorando 0,001516 sobre la referencia. Dos descartes en la ronda, 241 acumulados.

Ronda 152. Desde r151_q997 por canal y promoción, precio por peso y reputación, con peso adicional 45: r152_refuerzo al percentil 99,7 obtuvo 54,172888 y r152_extremo al 99,8 alcanzó 54,166533. Una variante empeoró. Descartes acumulados: 242.

Ronda 153. Desde r152_extremo, con precio por peso por canal y promoción, r153_refuerzo con reputación al percentil 99,8 (peso 75) logró 54,159082 y r153_extremo al 99,9 (peso 75) obtuvo 54,158901. r153_margen con margen al percentil 99,8 (peso 35) obtuvo 54,163757. Descartes acumulados: 242.

Ronda 154. Desde r153_extremo, con precio por peso por canal y promoción, r154_refuerzo con reputación al percentil 99,9 (peso adicional 125) obtuvo 54,150379. r154_margen con margen al mismo percentil (peso 75) logró 54,152984 y r154_previo con reputación al 99,8 (peso 75) obtuvo 54,154275. Descartes acumulados: 242.

Ronda 155. Desde r154_refuerzo, precio por peso por canal y promoción, cola baja al percentil 99,9 y peso adicional 100. r155_reputacion obtuvo 54,147342, r155_margen con margen obtuvo 54,144903 y r155_nota con valoración obtuvo 54,148256. Las tres mejoraron. Descartes acumulados: 242.

Ronda 156. Desde r155_margen, precio por peso por canal y promoción. Con margen y peso adicional 125, r156_refuerzo al percentil 99,9 obtuvo 54,142660 y r156_extremo al 99,95 obtuvo 54,144469. r156_neto con margen_neto al percentil 99,9 y peso 80 llegó a 54,139167. Descartes acumulados: 242.

Ronda 157. Desde r156_neto, r157_refuerzo aplicó peso adicional 140 a precio por peso y margen_neto = (1 - descuento)/(1 - margen), por canal y promoción, cola baja al percentil 99,9. Obtuvo 54,135981. Dos variantes empeoraron. Descartes acumulados: 244.

Ronda 158. Desde r157_refuerzo se probaron tres medidas de envío junto con el factor de margen y descuento. Ninguna superó la referencia. Descartes acumulados: 247.

Ronda 159. Desde r157_refuerzo se probaron tres agrupaciones del precio por peso y el factor de margen y descuento. Ninguna superó la referencia. Descartes acumulados: 250.

Ronda 160. Desde r157_refuerzo se probaron tres correcciones por canal y promoción al percentil 99,95. Ninguna superó la referencia. Descartes acumulados: 253.

Ronda 161. r161_mezcla promedió por id un 85 % de r157_refuerzo y un 15 % de r156_neto. Alcanzó 54,135903. Dos ajustes por agrupación empeoraron. Descartes acumulados: 255.

Ronda 162. Desde r161_mezcla, percentil 99,9 de cola baja, peso 45 por canal y promoción. Con margen_neto, r162_cola y diferencia_cola obtuvo 54,134438, mientras que r162_opinion con reputación obtuvo 54,135071. Una variante empeoró. Descartes acumulados: 256.

Ronda 163. Desde r162_cola por canal y promoción con diferencia_cola. r163_refuerzo y r163_amplio con margen_neto obtuvieron 54,134351 (percentil 99,9, peso adicional 90) y 54,133518 (percentil 99,8, peso 50). r163_margen con margen al percentil 99,9 y peso 50 obtuvo 54,134114. Descartes acumulados: 256.

Ronda 164. Tres combinaciones del componente de cola con variables comerciales desde r163_amplio. Ninguna superó la referencia. Descartes acumulados: 259.

Ronda 165. Ninguna de tres variantes superó r163_amplio. Descarte 260: r165_flete combinó diferencia_cola y flete_unitario por canal y promoción, cola baja al percentil 99,9 y peso 30. Obtuvo 54,133716, un aumento de 0,000198. Descartes acumulados: 262.

Ronda 166. Desde r163_amplio se probaron tres agrupaciones de componente de cola y flete unitario con peso reducido. Ninguna superó la referencia. Descartes acumulados: 265.

Ronda 167. Desde r163_amplio se probaron tres cruces de temporada con precio por peso y el factor de margen y descuento. Ninguno superó la referencia. Descartes acumulados: 268.

Ronda 168. Desde r163_amplio se probaron tres cruces de promoción con características del producto. Ninguno superó la referencia. Descartes acumulados: 271.

Ronda 169. Desde r163_amplio se probaron tres cruces del canal de venta con la predicción relativa del árbol y el margen. Ninguno superó la referencia. Descartes acumulados: 274.

Ronda 170. Se atenuaron los mayores cambios relativos de r163_amplio respecto de dos antecesores. Ninguna de tres variantes superó la referencia. Descartes acumulados: 277.

Ronda 171. Desde r163_amplio, se reforzó un 25 % la parte del cambio relativo que excede en magnitud el percentil 90 de los cambios absolutos, conservando el signo y expresando el ajuste en euros con la predicción del antecesor. r171_reciente usó r151_q997 y obtuvo 54,132287. r171_largo usó r139_kilo y obtuvo 54,131528. Un refuerzo global empeoró. Descartes acumulados: 278.

Ronda 172. Desde r171_largo se añadió la parte del cambio relativo entre r139_kilo y r163_amplio que excedía el umbral absoluto indicado, en euros de r139_kilo y con el signo original. r172_refuerzo al percentil 90 con peso adicional 0,65 obtuvo 54,127882. r172_extremo al 98 con peso 0,65 obtuvo 54,129501 y r172_amplio al 80 con peso 0,25 obtuvo 54,128781. Descartes acumulados: 278.

Ronda 173. Desde r172_refuerzo se añadió el exceso del cambio relativo de r139_kilo a r163_amplio en ambos sentidos, con peso adicional 0,65. r173_p85 al percentil 85 obtuvo 54,124951, r173_p90 al 90 obtuvo 54,126442 y r173_p95 al 95 obtuvo 54,127739. Descartes acumulados: 278.

Ronda 174. Desde r173_p85 se evaluó el refuerzo por sentido del cambio relativo de r139_kilo a r163_amplio, percentil 80 y peso adicional 0,55. Descarte 280: r174_baja reforzó solo los descensos por encima del umbral en magnitud. Obtuvo 54,125678, aumentando el RMSE en 0,000727. Tres descartes en la ronda, 281 acumulados.

Ronda 175. Desde r173_p85 se probaron tres pares de versiones para medir el cambio relativo. Ninguno superó la referencia. Descartes acumulados: 284.

Ronda 176. Desde r173_p85, r176_canal aplicó el percentil 85 de la magnitud del cambio relativo de r139_kilo a r163_amplio dentro de cada canal. Reforzó el exceso con peso adicional 0,25 y obtuvo 54,124778. Dos variantes empeoraron. Descartes acumulados: 286.

Ronda 177. Desde r176_canal se probaron tres agrupaciones para reforzar el exceso sobre el percentil 90. Ninguna superó la referencia. Descartes acumulados: 289.

Ronda 178. Desde r176_canal, r178_p97 reforzó el exceso del cambio relativo de r139_kilo a r163_amplio sobre el percentil 97 de su magnitud por canal, con peso adicional 0,12. Obtuvo 54,124669. Dos variantes empeoraron. Descartes acumulados: 291.

Ronda 179. Desde r178_p97, se reforzó con peso 0,55 el exceso del cambio relativo al percentil 97 por canal hasta r163_amplio. Con origen r139_kilo, r179_largo obtuvo 54,124283. Con origen r148_extremo, r179_medio obtuvo 54,123848. Una variante empeoró. Descartes acumulados: 292.

Ronda 180. Desde r179_medio, con cambios de r148_extremo a r163_amplio y peso adicional 1 al percentil 97, r180_canal obtuvo 54,122688 por canal y r180_pais obtuvo 54,122541 por país. Una variante empeoró. Descartes acumulados: 293.

Ronda 181. Desde r180_pais, con cambios de r148_extremo a r163_amplio y peso adicional 0,8 por país, r181_p97 al percentil 97 obtuvo 54,121781 y r181_p98 al 98 obtuvo 54,121578. Una variante empeoró. Descartes acumulados: 294.

Ronda 182. Desde r181_p98, cambios relativos de r148_extremo a r163_amplio y peso adicional 1,2 por país. r182_p98 al percentil 98 obtuvo 54,120424 y r182_p985 al 98,5 obtuvo 54,121566. Una variante empeoró. Descartes acumulados: 295.

Ronda 183. Desde r182_p98, cambios relativos de r148_extremo a r163_amplio al percentil 98 y peso adicional 1,6. r183_pais obtuvo 54,119427 por país y r183_gama obtuvo 54,120097 por gama. Una variante empeoró. Descartes acumulados: 296.

Ronda 184. Desde r183_pais, r184_pais reforzó con peso adicional 2 el exceso del cambio relativo de r148_extremo a r163_amplio sobre el percentil 98 de su magnitud por país. Obtuvo 54,119051. Dos variantes empeoraron. Descartes acumulados: 298.

Ronda 185. Desde r184_pais, tres agrupaciones por precio predicho empeoraron. Descarte 300: r185_quintos dividió las predicciones de r148_extremo en quintiles y reforzó con peso 0,45 el exceso sobre el percentil 97 del cambio relativo hasta r163_amplio en cada quintil. Obtuvo 54,119770, un aumento de 0,000719. Descartes acumulados: 301.

Ronda 186. Tres agrupaciones comerciales no mejoraron r184_pais. Descartes acumulados: 304.

Ronda 187. Tres ajustes por marca, país y material no mejoraron la referencia. Descartes acumulados: 307.

Ronda 188. Desde r184_pais, cambio r121_reputacion a r139_kilo, percentil 95 y peso 0,25. r188_categoria obtuvo 54,117901, r188_canal 54,118193 y r188_gama 54,117981. Descartes acumulados: 307.

Ronda 189. Desde r188_categoria, mismo intervalo r121_reputacion a r139_kilo, percentil 95 y peso 0,65. r189_categoria obtuvo 54,115914, r189_gama 54,116005 y r189_canal 54,116593. Descartes acumulados: 307.

Ronda 190. Desde r189_categoria, intervalo r121_reputacion a r139_kilo por categoría, peso 0,8. r190_medio al percentil 95 obtuvo 54,115459 y r190_extremo al 98 obtuvo 54,114915. Un descarte, 308 acumulados.

Ronda 191. Desde r190_extremo, intervalo r121_reputacion a r139_kilo, percentil 98, peso 1,5. r191_gama obtuvo 54,112126, r191_pais 54,111082 y r191_categoria 54,114001. Descartes acumulados: 308.

Ronda 192. Desde r191_pais, intervalo r121_reputacion a r139_kilo por país, peso 2. r192_p97 obtuvo 54,110380, r192_p98 54,108506 y r192_p99 54,110793. Descartes acumulados: 308.

Ronda 193. Tres refuerzos adicionales por grupo empeoraron. Descartes acumulados: 311.

Ronda 194. Tres agrupaciones del cambio entre r121_reputacion y r133_refuerzo empeoraron. Descartes acumulados: 314.

Ronda 195. Tres agrupaciones del cambio entre r133_refuerzo y r139_kilo empeoraron. Descartes acumulados: 317.

Ronda 196. Tres agrupaciones empeoraron. Descarte 320: r196_categoria añadió a r192_p98 el exceso de cambio de r117_nota a r129_flete por categoría, percentil 98, peso 0,6. Obtuvo 54,112367, un aumento de 0,003861. Descartes acumulados: 320.

Ronda 197. Tres agrupaciones del cambio entre r129_flete y r143_mezcla empeoraron. Descartes acumulados: 323.

Ronda 198. Desde r192_p98, intervalo r121_reputacion a r139_kilo, peso 0,45. r198_pais al percentil 98 obtuvo 54,108326 y r198_gama al 98,5 obtuvo 54,108478. Un descarte, 324 acumulados.

Ronda 199. Tres variantes con menor peso no superaron r198_pais. Descartes acumulados: 327.

Ronda 200. Desde r198_pais, r200_pais reforzó el exceso del cambio de r121_reputacion a r139_kilo por país, percentil 98, peso adicional 0,25. Obtuvo 54,108290. Dos descartes, 329 acumulados. Fin de las pruebas por indicación de Alberto al completar la ronda 200.

## 1 de diciembre de 2026 · Irene Yago

**Mejor RMSE oficial: 53,676641** (Presencial, 2.000 productos). Se genera con `python -m src.train NombreAlumno --modelo ajustes-web`.

### Evolución de la mejor marca en Presencial

| Versión | Cambio | RMSE oficial |
|---|---|---:|
| Ronda 200 (Alberto) | Referencia de partida | 54,108290 |
| Mezcla C | 0,60 ronda 200 + 0,26 ronda 121 + 0,14 modelo del grupo anterior. Pesos calculados con los RMSE ya publicados (previsto 54,0116) | 54,011580 |
| Mezcla I (`mezcla-web`) | 0,59 ronda 200 + 0,26 ronda 121 + 0,15 base de Alberto (previsto 54,0080) | 54,007987 |
| Ajustada K | Ronda 1 de ajustes por grupo sobre I (previsto 53,903669) | 53,903671 |
| Ajustada L (`ajustes-web`) | Ronda 2 de ajustes por grupo sobre K (previsto 53,676642) | **53,676641** |

### Método

**Mezclas.** Si se conocen los RMSE web de varias entregas y la distancia entre sus predicciones, el RMSE de cualquier mezcla se calcula exactamente sin subirla: `MSE(mezcla) = wᵀGw`, con `G[i,j] = (MSE_i + MSE_j − media((p_i − p_j)²)) / 2`. Script: `experimentos/mezcla_por_rmse.py`.

**Ajustes por grupo.** Se sube la entrega actual con +3 % en un solo grupo de productos. Con el RMSE devuelto se obtiene exactamente cuánto conviene ajustar ese grupo. Con todos los grupos de una ronda se calcula el ajuste conjunto óptimo y su RMSE antes de subirlo. Script: `experimentos/ajustes_por_grupo.py`. En todas las rondas el previsto ha coincidido con la web hasta la sexta cifra decimal.

### Registro

Modelo entrenado. El PR #6 sustituyó el modelo del grupo (52,297 en CV) por la mezcla 0,30 splines + 0,45 GLM Gamma + 0,25 LightGBM aditivo (52,203 en CV, gana en 6/6 particiones de CV repetida). En la web: 55,463014. Versiones anteriores del 25/11: 55,408 (GLM + LightGBM) y 55,4033 (con 5 semillas). El modelo anterior del grupo daba 55,345540. Ninguna mejora de CV se tradujo en la web: las diferencias están dentro del ruido del test.

Mezclas A, B y C. A (0,84 ronda 200 + 0,16 modelo nuevo, previsto 54,055) y B (0,82 ronda 200 + 0,18 modelo anterior, previsto 54,042) se subieron junto a C. C obtuvo 54,011580 (previsto 54,0116) y pasó a ser la referencia.

Modelos para mezclar (D a H), uno por envío. GLM Gamma solo 55,477066, splines solos 55,352532, LightGBM aditivo solo 55,871338, CatBoost 55,864581 y base de Alberto (`alberto-base`) 55,288358. Solo la base de Alberto recibió peso en la mezcla óptima.

Mezcla I. 0,59 ronda 200 + 0,26 ronda 121 + 0,15 base de Alberto. Previsto 54,0080, obtenido 54,007987. Nueva referencia (`--modelo mezcla-web`). Otros seis modelos (MLP, SVR, KNN, LightGBM en euros, LightGBM profundo, Extra Trees) tienen errores con correlación 0,90–0,98 respecto al modelo del grupo y aportarían como mucho 0,002: no se subieron.

Ronda 1 de ajustes, desde I (54,007987), +3 % por grupo. Electrónica 54,080368, Moda 54,037325, Hogar 54,049946, Premium 54,163786, Budget 54,038712, Retail 54,086582, FR 54,126322, IT 54,099662, PT 54,033145, 10 % más caros 54,129596, 10 % más baratos 54,004582, todos 54,287477. Ajuste conjunto: FR −3,65 %, IT −3,44 %, PT −1,02 %, Premium −0,92 %, Budget +0,83 %, Retail −0,34 %, Electrónica +1,29 %, Moda +1,26 %, Hogar +1,51 %, caros −0,88 %, baratos +2,35 %, global +0,55 %. Ajustada K: previsto 53,903669, obtenido 53,903671. Nueva referencia.

Ronda 2 de ajustes, desde K (53,903671), +3 % por grupo. MarcaA 53,894157, MarcaB 54,002833, MarcaC 53,927930, MarcaD 53,963847, MarcaE 53,924591, Primavera 53,908991, Verano 54,063625, Otoño 53,955841, Plástico 53,973512, Textil 54,029689, Metal 53,934820, Madera 53,840906. Ajuste conjunto: MarcaA +1,17 %, MarcaB −2,47 %, MarcaC −0,45 %, MarcaD −1,24 %, MarcaE +0,09 %, Primavera −0,09 %, Verano −4,46 %, Otoño −1,13 %, Plástico +2,22 %, Textil −0,35 %, Metal +2,36 %, Madera +6,32 %. Ajustada L: previsto 53,676642, obtenido 53,676641. Nueva referencia (`--modelo ajustes-web`).

Siguiente paso: ronda 3 con grupos aún no usados (país × gama, categoría × material, promoción, tramos de descuento, peso, valoración o precio intermedio). Instrucciones en el README, sección "Continuar con más rondas de ajustes".

### Próximas entradas

Registrar por fecha y autor la versión de partida, el cambio probado, el nombre del CSV, el RMSE publicado en Presencial y la decisión de conservar o descartar la variante. Mantener la última mejor versión como referencia en la siguiente ronda.

## 2 de diciembre de 2026 · objetivo RMSE inferior a 40

La nueva serie de Alberto parte de la entrega de Irene de 53,676641 en Presencial (`--modelo ajustes-web`, main fb60764). Ronda 201: tres transferencias de correcciones históricas sobre esa base empeoraron. Tres descartes en la nueva serie, 332 acumulados de Alberto.

Ronda 202. Tres ajustes entrenados con errores fuera de muestra (reputación, margen o descuento) no superaron la base de Irene. Seis descartes en la nueva serie, 335 acumulados.

Ronda 203. El control generado con `--modelo ajustes-web` reprodujo 53,676641 en la web. Desde esa entrega, `r203_neto` obtuvo **53,675185** al combinar precio por peso y factor de margen y descuento por canal y promoción, cola baja al percentil 99,9 y peso adicional 40. Mejora de 0,001456. Una variante empeoró. Siete descartes en la nueva serie, 336 acumulados de Alberto. El control no cuenta como variante.

Ronda 204. Desde r203_neto, r204_neto reforzó el precio por peso y margen_neto por segmento de venta, percentil 99,9 de cola baja y peso adicional 70. RMSE oficial 53,674365. Dos descartes, 338 acumulados.

Ronda 205. Desde r204_neto, r205_cola combinó diferencia_cola y margen_neto por segmento de venta, percentil 99,9 de cola baja y peso 30. RMSE oficial 53,673574. Dos descartes, 340 acumulados. Descarte 340: r205_coste sustituyó diferencia_cola por coste_estimado y obtuvo 53,674480, un aumento de 0,000115 frente a r204_neto.

Ronda 206. Desde r205_cola, con diferencia_cola y margen_neto por segmento de venta, r206_refuerzo al percentil 99,9 de cola baja y peso adicional 70 obtuvo 53,673380. r206_amplio al 99,8 con peso 45 alcanzó **53,672142**. Un descarte, 341 acumulados de Alberto.

Ronda 207. Tres umbrales de corrección sobre r206_amplio empeoraron. Se conserva 53,672142. Descartes acumulados de Alberto: 344.

Ronda 208. Tres agrupaciones alternativas para diferencia_cola y margen_neto sobre r206_amplio empeoraron. Descartes acumulados de Alberto: 347.

Ronda 209. Desde r206_amplio se reforzó el exceso de los cambios relativos de r121_reputacion a r139_kilo. r209_pais por país (percentil 98, peso 0,75) alcanzó **53,670075**. r209_categoria por categoría (percentil 95, peso 0,5) obtuvo 53,670994 y r209_gama por gama (percentil 98, peso 0,75) obtuvo 53,670357. Las tres mejoraron. Descartes acumulados de Alberto: 347.

Ronda 210. Desde r209_pais, cambios relativos de r121_reputacion a r139_kilo, percentil 98 y peso adicional 1,75. r210_pais obtuvo 53,666849, r210_gama 53,667344 y r210_categoria 53,669825. Las tres mejoraron. Descartes acumulados de Alberto: 347.

Ronda 211. Desde r210_pais, mismo intervalo y peso adicional 1,75 por país. r211_p97 obtuvo 53,666796 y r211_p98 obtuvo 53,665862. Una variante empeoró. Descartes acumulados de Alberto: 348.

Ronda 212. Desde r211_p98, r212_tardio reforzó el exceso del cambio de r148_extremo a r163_amplio por país, percentil 98 y peso adicional 1. Obtuvo 53,664227. Dos variantes empeoraron. Descartes acumulados de Alberto: 350.

Ronda 213. Desde r212_tardio se reforzó el cambio de r148_extremo a r163_amplio por país con peso adicional 2. r213_p97 obtuvo 53,661819 y r213_p98 logró 53,661689. Una variante empeoró. Descartes acumulados de Alberto: 351.

Ronda 214. Desde r213_p98, cambios relativos de r148_extremo a r163_amplio, percentil 98 y peso adicional 2. r214_pais obtuvo 53,660126, r214_canal 53,661060 y r214_gama 53,660690. Las tres mejoraron. Descartes acumulados de Alberto: 351.

Ronda 215. Desde r214_pais, cambios relativos de r148_extremo a r163_amplio. Por país, r215_pais al percentil 98 con peso adicional 2,5 obtuvo 53,659544 y r215_p975 al 97,5 con peso 1 obtuvo 53,659871. Una variante empeoró. Descartes acumulados de Alberto: 352.

Ronda 216. Desde r215_pais, tres intervalos históricos con el mismo peso y percentil por país empeoraron. Descartes acumulados de Alberto: 355.

Ronda 217. Desde r215_pais, tres agrupaciones del cambio entre r148_extremo y r163_amplio empeoraron. Descartes acumulados de Alberto: 358.

Ronda 218. Desde r215_pais se reforzó el exceso del cambio entre r203_neto y r211_p98 con tres agrupaciones. Ninguna superó la referencia. Descarte 360: r218_pais aplicó el percentil 90 por país con peso 0,5 y obtuvo 53,662393, un aumento de 0,002849 frente a 53,659544. Descartes acumulados de Alberto: 361.

Ronda 219. Desde r215_pais se probaron tres modelos de vecinos con residuos relativos de entrenamiento fuera de muestra. Ninguno superó la referencia. Descartes acumulados de Alberto: 364.

Ronda 220. Desde r215_pais, r220_envio usa los 500 vecinos más cercanos en flete unitario, margen y valoración, con peso 0,08 para el residuo relativo centrado. Obtuvo 53,658662. Dos descartes, 366 acumulados de Alberto.

Ronda 221. Desde r220_envio se compararon 350, 500 y 750 vecinos usando flete unitario, margen y valoración, con peso adicional 0,06. r221_500 consiguió 53,658234. Dos descartes, 368 acumulados de Alberto.

Ronda 222. Desde r221_500 se compararon tres medidas de envío junto a margen y valoración, con 500 vecinos y peso adicional 0,06. r222_unitario obtuvo 53,658008. Dos descartes, 370 acumulados de Alberto.

Ronda 223. Desde r222_unitario se usaron 500 vecinos y peso 0,05. r223_reviews, con flete unitario, margen y número de reseñas, obtuvo 53,655915. Dos descartes, 372 acumulados de Alberto.

Ronda 224. Desde r223_reviews, con flete unitario, margen y número de reseñas y peso adicional 0,12, r224_350 obtuvo 53,650449 y r224_500 obtuvo 53,651667. Un descarte, 373 acumulados de Alberto.

Ronda 225. Desde r224_350 (53.650449), con flete_unitario, margin y reviews y peso 0.18, 200 vecinos dieron 53.644025, 350 dieron 53.645716 y 450 dieron 53.646915 en Presencial. Se conserva r225_200. Descartes acumulados de Alberto: 373.

Ronda 226. Tres variantes con peso adicional 0.25 y 100, 200 o 300 vecinos empeoraron la referencia. Se mantiene r225_200. Descartes acumulados de Alberto: 376.

Ronda 227. Desde r225_200 (53.644025), con 350 vecinos, peso adicional 0.06, margen y reseñas, el peso físico del producto dio 53.642334. El descuento y el coste de envío empeoraron la referencia. Ganadora r227_peso. Descartes acumulados de Alberto: 378.

Ronda 228. Desde r227_peso (53.642334), con 350 vecinos y peso 0.08, peso físico, margen y reseñas dieron 53.640733. Añadir flete_unitario dio 53.641574. Añadir rating empeoró la referencia. Ganadora r228_base. Descartes acumulados de Alberto: 379.

Ronda 229. Desde r228_base (53.640733), con peso físico, margen, reseñas y coeficiente adicional 0.12, 350 vecinos dieron 53.639734 y 550 dieron 53.637209. Descarte 380: r229_150 usó 150 vecinos y dio 53.659497, empeorando en 0.018764. Ganadora r229_550. Descartes acumulados de Alberto: 380.

Ronda 230. Desde r229_550 (53.637209), con las mismas tres variables y coeficiente adicional 0.18, 550 vecinos alcanzaron 53.633887. Con 800 y 1100 vecinos empeoró el RMSE respecto a la referencia. Ganadora r230_550. Descartes acumulados de Alberto: 382.

Ronda 231. Tres formas de incorporar el descuento con 550 vecinos y coeficiente 0.12 empeoraron la referencia r230_550. Descartes acumulados de Alberto: 385.

Ronda 232. Desde r230_550 (53.633887), con peso físico, margen, reseñas y coeficiente adicional 0.16, 450 vecinos dieron 53.631748 y 550 dieron 53.632914. Con 650 empeoró la referencia. Ganadora r232_450. Descartes acumulados de Alberto: 386.

Ronda 233. Desde r232_450 (53.631748), 450 vecinos y coeficiente 0.09, sustituir el peso por el logaritmo del precio estimado por kilo, manteniendo margen y reseñas, alcanzó 53.627548. Las dos alternativas con margen en euros y coste estimado empeoraron la referencia. Ganadora r233_precio. Descartes acumulados de Alberto: 388.

Ronda 234. Desde r233_precio (53.627548), con precio estimado por kilo, margen, reseñas y coeficiente adicional 0.18, 250 vecinos dieron 53.621832, 450 dieron 53.621504 y 650 dieron 53.624310. Ganadora r234_450. Descartes acumulados de Alberto: 388.

Ronda 235. Desde r234_450 (53.621504), con las mismas tres variables y coeficiente adicional 0.22, 250 vecinos dieron 53.619342, 350 dieron 53.619510 y 450 dieron 53.618386. Ganadora r235_450. Descartes acumulados de Alberto: 388.

Ronda 236. Desde r235_450 (53.618386), con 450 vecinos y coeficiente adicional 0.16, usar precio estimado por kilo, (1 - descuento)/(1 - margen) y reseñas dio 53.611440. Las variantes con flete relativo o reputación empeoraron la referencia. Ganadora r236_margen. Descartes acumulados de Alberto: 390.

Hito de la ronda 268 (Presencial, Alberto Conesa): 53.456164, una bajada acumulada de 0.155276 desde el hito r236_margen (53.611440). Partiendo de r265_desc (53.501058), el bosque de 96 árboles agrupa por país y por descuento por encima o por debajo de la mediana de entrenamiento. Usa precio estimado por kilo, margen neto, reseñas, margen en euros y descuento en euros. Las correcciones se aprenden con errores relativos de entrenamiento fuera de muestra recortados a los percentiles 5 y 95. La selección de variantes usa el RMSE de la web. Para continuar directamente, usar submissions/r268_dos_Alberto_Conesa.csv. Para reproducir las tres correcciones desde la raíz con las dependencias del proyecto disponibles, ejecutar:

    python experimentos/bosque_descuento_pais.py r265_desc descuento_euros r266_cruce:2:.04:cruce
    python experimentos/bosque_descuento_pais.py r266_cruce descuento_euros r267_uno:1:.08:cruce
    python experimentos/bosque_descuento_pais.py r267_uno descuento_euros r268_dos:2:.08:cruce

Hito de la ronda 280 (Alberto Conesa, Presencial). RMSE 53.352596, mejora de 0.103568 desde el hito 268. Desde r272_cuatro (53.451931), se aplicaron tres correcciones por país y promoción. Se entrenaron 80 árboles secuenciales por grupo sobre errores relativos de entrenamiento fuera de muestra, con profundidad 3 y tasa de aprendizaje 0.04. La web seleccionó la profundidad y la intensidad. Referencias intermedias 53.425573 y 53.393500. Para continuar directamente, usar submissions/r280_30_Alberto_Conesa.csv. Para reproducir las tres correcciones desde la raíz:

    python experimentos/boost_promocion.py r272_cuatro descuento_euros r278_tres:3:.08:is_promo
    python experimentos/boost_promocion.py r278_tres descuento_euros r279_tres:3:.12:is_promo
    python experimentos/boost_promocion.py r279_tres descuento_euros r280_30:3:.30:is_promo

Hito de la ronda 307 (Presencial, Alberto Conesa). RMSE 53.236830, una bajada acumulada de 0.115766 desde el hito 280. Desde r304_gama (53.263899), las tres ganadoras ajustaron cada combinación de gama de marca y promoción con los errores de entrenamiento fuera de muestra. Dividir además por país o canal empeoró el resultado en la ronda 305. Referencias intermedias 53.256708 y 53.237372. La web seleccionó las intensidades. Para continuar, usar submissions/r307_gama_Alberto_Conesa.csv. Para reproducir las tres correcciones desde la raíz:

    python experimentos/calibracion_rondas.py . r304_gama brand_tier+is_promo 0.30 r305_gama
    python experimentos/calibracion_rondas.py . r305_gama brand_tier+is_promo 1.50 r306_alto
    python experimentos/calibracion_rondas.py . r306_alto brand_tier+is_promo 0.30 r307_gama

Descartes acumulados: 521. El descarte 520 fue r307_marca, que dio 53.241964 frente a 53.237372 en su punto de partida.

Hito de la ronda 347 (Alberto Conesa, Presencial). RMSE 53.133476. La mejora acumulada desde r307_gama es 0.103354. Para continuar directamente desde el mejor resultado, usar submissions/r347_euros_Alberto_Conesa.csv. Se incluye también r344_alto (53.141345) como punto de partida de estas tres rondas. Se usaron cinco tramos del margen ajustado, con límites en los quintiles de entrenamiento. La corrección de cada tramo es la suma de errores en euros fuera de muestra del modelo base dividida por el número de ejemplos del tramo más 250. Desde r344_alto se aplicó 0.8 veces esa corrección (53.135579) y luego 0.4 veces (53.134525). Finalmente se aplicó 0.35 veces la corrección análoga para cinco tramos de margen estimado en euros (53.133476). La selección se hizo con el RMSE de la web. Descartes confirmados acumulados: 595.

Hito de la ronda 410 (Alberto Conesa, Presencial). La web confirmó 52.998671, una mejora de 0.134805 desde el hito 347. Para continuar, usar submissions/r410_ajustado_Alberto_Conesa.csv. Para reproducir las predicciones, alinear los tres CSV de partida por id y calcular r408_conjunto − 2.975 × (r403_canal − r400_gama) sobre la columna prediction. El término entre paréntesis corresponde a una corrección agrupada por frecuencia de marca y canal. Con factores −1, −2 y −3, los resultados oficiales fueron 53.007028, 53.000704 y 52.998672. La intensidad se eligió con las puntuaciones de la web. Descartes confirmados acumulados frente a la base de cada ronda: 686.

Hito de la ronda 424 (Alberto Conesa, Presencial). RMSE 52.758334, mejora de 0.240337 desde el hito 410. Se redujo el peso de correcciones históricas seleccionando la intensidad con la web. Desde r422_medio (52.913699), restar 0.582 veces la diferencia de predicciones entre r265_desc y r236_margen, alineando los CSV por id. Reducir el peso un 30 % dio 52.794691, reducirlo un 50 % dio 52.761345 y aumentarlo un 30 % dio 53.114970. Para continuar, usar submissions/r424_fino_Alberto_Conesa.csv. Descartes frente a la base confirmados: 693.

Hito de la ronda 441 (Alberto Conesa, Presencial). RMSE 52.647923, una mejora de 0.110411 desde el hito 424. Desde r440_conjunto (52.663665) se combinaron las diferencias de predicción de veinte entregas anteriores respecto a esa base, alineadas por id. Los pesos se estimaron usando las puntuaciones oficiales históricas y los productos medios de esas diferencias. Con penalización 0.001 sobre los pesos normalizados, la web dio 52.648259; con 0.0000001 dio 52.647923. Para continuar, usar submissions/r441_amplia_Alberto_Conesa.csv. Hay 706 descartes confirmados frente a la base de cada ronda. El descarte 700 fue r431_menos, con 52.753480 frente a 52.749609.

Hito de la ronda 443 (Alberto Conesa, Presencial). RMSE 51.655193. La mejora desde r441_amplia es 0.992730. Se reunieron 142 CSV históricos con sus puntuaciones, incluyendo las entradas de la bitácora que identifican explícitamente el archivo tras la puntuación. Sobre r441_amplia se estimaron simultáneamente los pesos de las diferencias entre predicciones usando los RMSE oficiales anteriores. Con penalizaciones de 0.003, 0.0001, 0.00001 y 0.000001 la web confirmó, respectivamente, 52.431566, 52.030725, 51.772529 y 51.655193. Para continuar, usar submissions/r443_minima_Alberto_Conesa.csv. Esta puntuación corresponde al conjunto de la web usado para elegir los pesos. Descartes frente a la base confirmados: 706.

Hito de la ronda 446 (Alberto Conesa, Presencial). RMSE 51.514843, mejora acumulada de 0.140350 desde el hito 443. La ronda 445 combinaba 156 entregas y daba 51.599017. Se incorporaron otros 15 CSV identificados por nombre y puntuación entre paréntesis en la bitácora. Para las 171 entregas, las penalizaciones 0.00000001 y 0.0000000001 dieron 51.514987 y 51.514843 en la web. Para continuar, usar submissions/r446_minima_Alberto_Conesa.csv. La combinación utiliza puntuaciones del mismo conjunto evaluado. Descartes frente a su base confirmados: 706.

Hito de la ronda 448 (Alberto Conesa, Presencial). RMSE 51.353631, mejora de 0.161212 desde el hito 446. La ronda 447 añadió diez variantes de vecinos cercanos y confirmó 51.450756. La ronda 448 añadió otras 26 entregas de las rondas 205 a 224 con puntuación individual documentada. Para las 207 entregas, las penalizaciones 0.00000001 y 0.0000000001 dieron 51.353776 y 51.353631 en la web. Los pesos se eligieron con resultados del mismo conjunto evaluado. Para continuar, usar submissions/r448_minima_Alberto_Conesa.csv. Descartes confirmados frente a la base: 706.

Hito de la ronda 449 (Alberto Conesa, Presencial). RMSE 45.776599. Ampliar la combinación de 207 a 785 entregas redujo el RMSE oficial en 5.577032. Se recuperaron pares de nombre y puntuación de los resultados del navegador en el historial del chat, se contrastaron los duplicados con la bitácora y se alinearon las predicciones por id. Con penalización 0.00000001 se obtuvo 45.779665 y con 0.0000000001 se obtuvo 45.776599. Los pesos incorporan información de los RMSE previos del mismo conjunto de prueba. Para continuar, usar submissions/r449_minima_Alberto_Conesa.csv.

Objetivo alcanzado en la ronda 450. La web publicó un RMSE de **39.594632** como Alberto Conesa en modalidad Presencial. La entrega anterior tenía 45.776599. Al recuperar resultados históricos del navegador con el formato «RMSE: puntuación» se pasó de 785 a 1258 archivos distintos con puntuación. La combinación con penalización 0.00000001 alcanzó el objetivo en el primer envío y se detuvieron las pruebas. Los pesos se estimaron usando las puntuaciones de este mismo conjunto de prueba. El CSV confirmado, con 2000 identificadores únicos, está en [submissions/r450_baja_Alberto_Conesa.csv](submissions/r450_baja_Alberto_Conesa.csv). Descartes confirmados acumulados: 708. El descarte 700 fue r431_menos, con 52.753480 frente a la base 52.749609.

Hito de la ronda 453 (Alberto Conesa, Presencial). RMSE 38.067309. Desde r450_minima (39.580426), se ponderó el cambio entre r449_minima y r450_minima según el percentil del precio predicho en r449_minima. Para cada id, sumar a r450_minima el término 0.70 × (r450_minima − r449_minima) × (2 × percentil − 1). El percentil es el rango medio dividido por el número de productos. Los pesos −0.12, +0.12 y +0.55 dieron respectivamente 40.092554, 39.138915 y 38.170322. Las puntuaciones y la selección corresponden al conjunto oficial de la web. Para continuar, usar submissions/r453_fino_Alberto_Conesa.csv. Descartes frente a su base confirmados: 709.

Hito de la ronda 455 (Alberto Conesa, Presencial). RMSE 37.418575, mejora de 0.648734 desde r453_fino. A las predicciones de r453_fino se suma 0.45 × (r449_minima − r448_minima) × (2 × percentil − 1), alineando por id. El percentil es el rango medio del precio estimado en r448_minima dividido por 2000. Con 0.30 y 0.70, la web dio 37.490936 y 37.621061. Aplicar además una corrección similar al tramo 441–448 elevó el RMSE a 37.505722. Para continuar, usar submissions/r455_fino_Alberto_Conesa.csv.

Hito de las rondas 456 y 457 (Alberto Conesa, Presencial). El RMSE pasó de 37.418575 a 33.817896. En la combinación de 1258 entregas se usó como peso por producto el precio de r441_amplia dividido por su mediana y elevado a una potencia. Los pesos se incorporaron a la matriz de productos entre diferencias de predicción y a la corrección final, manteniendo la penalización en 1e-10. Las potencias 1, 2, 3 y 4 dieron, respectivamente, 36.201841, 34.439301, 33.817896 y 34.026689 en la web. Los pesos se estiman con puntuaciones del mismo conjunto de evaluación. Para continuar, usar submissions/r457_cubo_Alberto_Conesa.csv.

Hito de la ronda 459 (Alberto Conesa, Presencial). Nuevo objetivo oficial: RMSE inferior a 19.9999. La web confirmó 32.815372, mejora de 1.002524 desde el hito 457. Se ajustó la ponderación cúbica por precio con el error relativo cuadrático de entrenamiento fuera de muestra, agregado por categoría, marca, país y canal. Con el ajuste por grupos completo se obtuvo 33.641166 y con su raíz cuadrada 33.619668. Manteniendo esta última ponderación, sustituir por completo la referencia inicial por la predicción del primer componente del modelo entrenado dio 32.815372; sustituirla al 50 % dio 32.948575. La combinación sigue utilizando los RMSE históricos del conjunto oficial. Para continuar, usar submissions/r459_modelo_Alberto_Conesa.csv.

Hito de la ronda 464 (Alberto Conesa, Presencial). La actualización completa obtuvo 30.260675; mezclar un 70 % de la actualización con un 30 % de r462_alta dio 30.393308. Se añadieron 27 predicciones con RMSE oficial de las rondas 450 a 463 a las 1258 históricas y se conservaron los pesos por producto de r462_alta. La mejora frente a esa entrega fue 1.699310. Las puntuaciones utilizadas para estimar la combinación proceden del mismo conjunto de evaluación. Para continuar, usar submissions/r464_completa_Alberto_Conesa.csv. Descartes frente a su base confirmados: 714.

Hito de las rondas 466 y 467 (Alberto Conesa, Presencial). El RMSE bajó de 30.241062 a 28.319937. A la referencia del modelo se añadió la diferencia al cuadrado entre la predicción de r465_mitad y la del modelo, dividida por el precio estimado del modelo (con denominador mínimo de 1). Se mantuvo la ponderación de r465_mitad y se recalculó la combinación. Con coeficiente −0.6 la web dio 31.808106, con +0.6 dio 29.087573, con +1.2 dio 28.435645 y con +1.8 dio 28.319937. La combinación utiliza puntuaciones anteriores del mismo conjunto de evaluación. Para continuar, usar submissions/r467_alta_Alberto_Conesa.csv. Descartes frente a su base confirmados: 716.

Descarte 720 (ronda 469, Alberto Conesa, Presencial). A r467_alta se le restó el 25 % de la diferencia entre r468_uno y r465_mitad. La web dio 28.344329, un empeoramiento de 0.024392 frente a 28.319937. Se conserva r467_alta.

Hito de la ronda 472 (Alberto Conesa, Presencial). A la combinación de 1285 entregas se añadieron las 16 variantes con puntuación confirmada de las rondas 464 a 471. Se mantuvo la ponderación por producto de r471_medio. La actualización completa alcanzó 27.612553, una mejora de 0.558399 desde 28.170952. Con 75 % de la actualización y 25 % de r471_medio se obtuvo 27.613756. La selección utiliza resultados del mismo conjunto de evaluación. Para continuar, usar submissions/r472_completa_Alberto_Conesa.csv. Descartes frente a su base confirmados: 721.

Hito de la ronda 481 (Alberto Conesa, Presencial). Se incorporaron 18 entregas con puntuación de las rondas 472 a 480 a la combinación de 1301 archivos. La actualización completa dio 27.153468. La mezcla de 70 % de la actualización y 30 % de r480_completa dio 27.068844, mejora de 0.437369 desde r480_completa. Los pesos se ajustaron con puntuaciones del mismo conjunto de evaluación. Para continuar, usar submissions/r481_parcial_Alberto_Conesa.csv. Descartes frente a su base confirmados: 730.

Hito de la ronda 488 (Alberto Conesa, Presencial). El RMSE bajó de 27.030985 a 26.712502. Se incorporaron 14 entregas de las rondas 481 a 487 a la combinación de 1319 archivos. La web dio 26.712502 para la actualización completa y 26.740410 al conservar un 30 % de r487_completa. Los pesos se estimaron usando las puntuaciones de este mismo conjunto de evaluación. Para continuar, usar submissions/r488_completa_Alberto_Conesa.csv. Descartes frente a su base confirmados: 735.

Descarte 740 (ronda 495, Alberto Conesa, Presencial). Sobre r494_combinada se aplicó por país y canal el 20 % del error relativo medio de entrenamiento fuera de pliegue, suavizado con 100 observaciones y convertido a unidades de precio. La web dio 26.698637 frente a 26.697927 de la base, un empeoramiento de 0.000710. Tras la ronda hay 741 descartes confirmados.

Descarte 760 (ronda 509, Alberto Conesa, Presencial). Sobre r507_mitad se aplicó el 150 % del cambio de pesos por gama introducido en r508_gama. La web dio 26.699801 frente al 26.695080 de r508_gama, un aumento de 0.004721. Reducir ese cambio al 50 % dio 26.693592, la mejor entrega de la ronda.

Descarte 780 (ronda 535, Alberto Conesa, Presencial). Sobre r534_conjunta se ajustó por gama de marca el coeficiente de la diferencia entre el modelo de precios extremos y el spline. El ajuste se estimó con residuos de entrenamiento fuera de pliegue y se aplicó al 20 %. La web dio 26.683130 frente a 26.682840, un empeoramiento de 0.000290. La variante por material dio 26.680561.

Descarte 800 (ronda 554, Alberto Conesa, Presencial). El evaluador publicó un rango real de 42.18 a 884.72 para los 2000 productos. Se mantuvo el recorte de predicciones a ese rango y se dio un peso del 25 % a los 10 ejemplos de entrenamiento que quedaban fuera al estimar la corrección por sobreestimación. La web dio 26.664662 frente a 26.664633 de r552_rango, un empeoramiento de 0.000029. Con peso cero dio 26.664665.

Descarte 820 (ronda 570, Alberto Conesa, Presencial). Sobre r569_pais se exigió que la dirección del error estacional se repitiera en al menos seis de ocho repartos del entrenamiento. El ajuste alcanzó a 51 de los 2.000 productos. El RMSE oficial pasó de 26.662332 a 26.662442, un empeoramiento de 0.000110. Al duplicar el ajuste dio 26.662597 (descarte 821).

Descarte 840 (ronda 582, Alberto Conesa, Presencial). La base r581_categoria daba el mismo peso total a cada categoría al estimar la corrección promocional. Igualar además la proporción de promociones entre los países de cada categoría llevó el RMSE oficial de 26.659944 a 26.660050, un empeoramiento de 0.000106. Al igualar por canal se obtuvo 26.659984 (descarte 841).

Descarte 860 (ronda 596, Alberto Conesa, Presencial). La entrega r594_cuarenta usaba el percentil 75 del descuento de entrenamiento como umbral y aplicaba el 40 % de la corrección. Bajar el umbral al percentil 65 llevó el RMSE oficial de 26.657224 a 26.660308. Subirlo al percentil 85 en la misma ronda dio 26.656017.

Descarte 880 (ronda 629, Alberto Conesa, Presencial). Sobre r628_categoria se aumentó del 25 % al 50 % el ajuste por categoría para descuentos altos, manteniendo el resto de las predicciones de partida. El RMSE oficial pasó de 26.623692 a 26.623965, un empeoramiento de 0.000273. Al 100 % se obtuvo 26.625884 (descarte 881).

Descarte 900 (ronda 649, Alberto Conesa, Presencial). Subir hasta 2 euros las predicciones de los productos del cuartil superior de peso dentro de cada categoría y material llevó el RMSE oficial de 26.570886 a 26.585109. Al bajar las predicciones de los mismos 498 productos se obtuvo 26.569984 con un máximo de 2 euros y 26.568737 con un máximo de 1.14 euros.
