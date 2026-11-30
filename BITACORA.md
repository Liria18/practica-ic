# Bitácora de modelos de Alberto Conesa

## 30 de noviembre de 2026

**Mejor RMSE oficial: 55,295332.** El evaluador publicó el resultado en modalidad **Presencial** para los 2.000 productos del test. El objetivo de la siguiente ronda es mejorar esta referencia y el objetivo de la práctica que perseguimos es bajar de 50.

[Evaluador oficial](https://ic2526p1.streamlit.app/) · [Modelo de partida del repositorio](https://github.com/Liria18/practica-ic/tree/2e26e621f5b92763d5d396b0cd53bd11d2d1a95d)

### Evolución de la mejor marca en Presencial

| Versión | Cambio | RMSE oficial |
|---|---|---:|
| Base | Mezcla del modelo del repositorio (70 %) y un modelo que estima la probabilidad de precios extremos (30 %) | 55,330188 |
| Gama y categoría | Corrección del error relativo por combinación de gama de marca y categoría, con regularización | 55,307245 |
| Ponderación lineal | Dar a cada producto un peso proporcional a su precio estimado al calcular la corrección. Regularización de 120 | 55,301852 |
| Errores relativos acotados | Limitar los errores extremos dentro de cada gama antes de calcular la corrección por categoría | **55,295332** |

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

### Cómo identificar la versión elegida

Para la corrección se usaron precios estimados fuera de muestra en entrenamiento. Se calculó el error relativo como precio real dividido por precio estimado menos uno. Dentro de cada gama se acotó ese error a los percentiles 1,5 y 98,5 y se restauró su media ponderada. La corrección final se obtuvo por gama y categoría usando pesos proporcionales al precio estimado. La mejora frente a la ponderación lineal anterior fue de 0,006520 puntos en el test oficial.

Fichero de predicciones en la copia de trabajo: `submissions/residuos_acotados_Alberto_Conesa.csv`. Los CSV generados se guardan localmente según la convención del repositorio. SHA-256 del fichero enviado: `cb694217d2dd5962f68b52a70ddabb446ab35fc691c2cebaad5a2202471ae6bd`.

### Próximas entradas

Registrar por fecha la versión de partida, el cambio probado, el nombre del CSV, el RMSE publicado en Presencial y la decisión de conservar o descartar la variante. Mantener la última mejor versión como referencia en la siguiente ronda.
