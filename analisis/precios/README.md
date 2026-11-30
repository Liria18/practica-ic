# ¿Dónde hay margen para bajar de 50?

La mejor entrega en Presencial de Alberto Conesa tiene un RMSE de **55,288358**. Llegar a 50 exige recortar **un 18,21 % del error cuadrático total** sobre los mismos productos del test. El diagnóstico apunta al precio esperado de los productos caros como primer campo de prueba.

## Datos y alcance

Se examinaron 8.000 productos de entrenamiento y 2.000 de test. El precio real solo está disponible en entrenamiento. Para estudiar errores se reconstruyeron las predicciones históricas de una mezcla de splines e interacciones. Cada producto fue predicho por un modelo entrenado en los otros cuatro pliegues. Esta referencia difiere del ganador oficial. Se reprodujo por separado el detector de extremos del ganador, ajustando el precio típico, el umbral por gama y el clasificador dentro de cada pliegue. Las proporciones de error que siguen describen entrenamiento y pueden variar en el test.

- El precio va de 29,96 a 1.238,25 €. La mediana es 139,82 €, el percentil 90 es 247,96 € y el 99 es 427,86 €.
- Solo falta material, en 252 productos de entrenamiento y 58 de test. Las categorías del test aparecen en entrenamiento. Un valor de número de reseñas cae fuera del intervalo de entrenamiento. Los conjuntos tienen identificadores distintos y carecen de filas de atributos idénticas tanto dentro de cada conjunto como entre ambos.
- La gama queda determinada por la marca. Entre las variables numéricas, las asociaciones de Spearman más altas con precio y error absoluto corresponden al peso (0,54 y 0,24) y al coste de envío (0,40 y 0,17). No permiten atribuir causalidad.
- Categoría y canal presentan las mayores diferencias de composición entre conjuntos (distancia de variación total de 0,060 y 0,055). Reponderar los errores históricos por las frecuencias de categoría y canal del test mueve su RMSE diagnóstico de 52,48 a 52,52. Añadir gama lo lleva a 52,96. La composición merece seguimiento, pero por sí sola explica poco en este ejercicio.
- Entre 621 pares de vecinos cercanos de igual marca y categoría, la diferencia mediana de precio es 33,45 € y en el 30,9 % llega al menos a 50 €. Se eligió el 10 % de pares únicos más próximos según peso, reseñas, valoración, envío, margen y descuento estandarizados. Pueden diferir en otros atributos. Este resultado no establece un límite mínimo del RMSE.

[Perfil de cada variable y diferencias entre conjuntos](perfil.csv)

## Concentración y dirección de los errores

Un error positivo significa que el precio real superó la predicción. La referencia presenta un sesgo medio de +0,17 €, un error absoluto medio de 33,34 € y **1.576 fallos de al menos 50 €** (19,7 %). El recuento da el mismo peso a cada fallo. El porcentaje del error cuadrático permite entender qué mueve el RMSE oficial.

| Grupo en entrenamiento | Productos | Parte del error cuadrático total | ¿Se puede seleccionar antes de conocer el precio? |
|---|---:|---:|---|
| Infravalorados en al menos 100 € | 245 | 50,08 % | Solo retrospectivamente |
| Sobrevalorados en al menos 100 € | 79 | 6,23 % | Solo retrospectivamente |
| 80 mayores errores absolutos | 80 | 38,60 % | Solo retrospectivamente |
| Gama Premium | 2.375 | 50,42 % | Sí, por marca |
| 10 % con mayor precio estimado | 800 | 35,47 % | Sí, con el modelo base |
| Premium dentro de ese 10 % | 347 | 19,16 % | Sí, combinando ambos criterios |

Los grupos se solapan. La gama Media aporta el 32,77 % y Budget el 16,81 %. Por categoría destacan electrónica (27,70 %), hogar (19,62 %) y deporte (19,07 %). El 10 % de mayor precio estimado empieza alrededor de 230 € y tiene un 52,25 % de fallos de al menos 50 €. Sin embargo, su sesgo medio es solo +2,09 €. Dentro de su subconjunto Premium es −2,28 €. Una subida uniforme trataría como iguales productos que necesitan correcciones de signo distinto.

El 0,1 % de productos con peor error observado aporta el 17,94 % del error cuadrático. La concentración persiste, aunque varía: en cuatro bloques consecutivos de 2.000 filas, las infravaloraciones de al menos 100 € explican entre el 39,8 % y el 58,5 % del error de cada bloque. Los bloques corresponden al orden del fichero, sin interpretación temporal.

![Comparación del error acumulado y distribución por precio estimado](concentracion.png)

[Desglose completo por atributos y por tramos](segmentos.csv)

## ¿Podemos anticipar los extremos?

El detector considera extremo un precio particularmente alto respecto al precio típico de su gama. Encontró 262 extremos observados en los pliegues reservados (3,28 %). En ese grupo, el precio real mediano fue 1,85 veces el típico y el percentil 95 llegó a 3,17 veces. Estos casos acumulan el 46,93 % del error cuadrático de la referencia.

Clasificando los 800 productos de mayor riesgo, el detector recupera 36 extremos (precisión del 4,5 %, cobertura del 13,7 %). El área bajo la curva ROC es 0,534 y la precisión media, 0,0415 frente a una prevalencia de 0,0328. Esos 800 productos acumulan el 17,08 % del error cuadrático. Seleccionar el mismo número por **precio estimado** concentra más del doble. Ambas listas podrían servir para experimentar, pero la concentración de error por sí sola no indica cuánto se puede corregir.

## Experimentos propuestos en orden de prioridad

1. **Especialista en productos de precio estimado alto.** Conservar el ganador como base. Obtener predicciones fuera de pliegue de esa misma arquitectura en entrenamiento y aprender una corrección en euros con precio estimado, marca, categoría, peso y envío. Regularizar las interacciones y aumentar gradualmente la corrección entre los percentiles 80 y 95 de precio previsto. Así podemos aprender correcciones de ambos signos y aprovechar el 20 % más caro, que concentra el 52,45 % del error. Primera entrega con esta única modificación.
2. **Estimar cuánto cuesta el extremo.** Mantener la probabilidad del detector y el precio típico del ganador. Cambiar únicamente la estimación de la severidad por una media del multiplicador extremo por gama y nivel de precio típico, acercándola a la media global cuando haya pocos casos. La dispersión entre 1,68 y 2,14 veces en el 50 % central de los extremos justifica investigar diferencias. Los 262 casos y la escasa capacidad de detección limitan la complejidad razonable.
3. **Modelar la distribución del precio.** Entrenar un bosque que estime la distribución condicional del multiplicador de precio. Convertirla a precio medio en euros e incorporar esa predicción como componente minoritario del ganador. Conservar el extremo superior de la distribución al calcular la media. Usar solo la mediana respondería a un objetivo distinto del RMSE. [Quantile Regression Forests, Meinshausen (2006)](https://www.jmlr.org/papers/volume7/meinshausen06a/meinshausen06a.pdf)
4. **Buscar información que distinga productos parecidos.** Si la fuente original proporciona subcategoría, modelo de producto o coste de adquisición para ambos conjuntos, medirlos como un bloque adicional. Hoy son hipótesis de variables ausentes. Con las columnas disponibles, investigar primero las interacciones peso–envío y margen–descuento dentro de categoría. Al auditar su contribución, tratar juntos los atributos muy correlacionados. [Documentación de importancia por permutación](https://scikit-learn.org/stable/modules/permutation_importance/)

**Magnitud necesaria.** Si el reparto de errores del test fuese similar y toda la mejora procediera de Premium, habría que reducir alrededor del 36 % su error cuadrático de grupo. Si se actuara únicamente sobre el decil de precio estimado más alto, haría falta alrededor del 51 %. Son escenarios para dimensionar el objetivo, no mejoras pronosticadas.

Cada variante partirá del mismo CSV ganador para sus componentes fijos. Se registrará una medición oficial individual como Alberto Conesa en Presencial y su diferencia respecto de 55,288358. Un resultado mejor sustituirá al control para la siguiente ronda. Las comparaciones repetidas sobre el mismo test describen el progreso en esa web; no dan una estimación independiente de generalización.

## Reproducción

Desde la raíz del repositorio, con NumPy, pandas, scikit-learn, SciPy, Matplotlib, CatBoost y threadpoolctl instalados:

```sh
python experimentos/referencia_diagnostico.py data/raw/train.csv referencia_oof.csv
python experimentos/diagnostico.py data/raw/train.csv data/raw/test.csv referencia_oof.csv analisis/precios
```

La reconstrucción conserva los identificadores del archivo histórico y reproduce sus predicciones con diferencia máxima inferior a 0,000000001 €. Estos comandos generan diagnósticos de entrenamiento. El RMSE oficial de cada entrega procede de la web en modalidad Presencial.
