# Práctica 1 · Predicción del precio de productos

**La rama principal `main` contiene Alberto Conesa v2.** El punto de partida para continuar es **h225**, con **55,040693 de RMSE** en el evaluador de la práctica, modalidad **Presencial**, sobre los 2.000 productos de `test-1`.

## Modelo actual

| Referencia | Hiperparámetros | RMSE en Presencial |
|---|---|---:|
| Modelo de partida del grupo | Configuración inicial de Irene | 55,463014 |
| h195 | Gamma con 25 nudos, `alpha=0.029` y `tol=0.012` | 55,042128 |
| **h225** | Desde h195, Gamma con `max_iter=9` y `tol=1e-8` | **55,040693** |

El ajuste de hiperparámetros redujo el RMSE en **0,422321** respecto al modelo de partida. La mezcla original del grupo asigna un 30 % a Ridge con splines, un 45 % a Gamma y un 25 % a LightGBM con cinco semillas. V2 conserva esos componentes, sus variables y sus pesos. Cada entrega contiene las predicciones directas del modelo. El resultado web se utilizó para elegir entre configuraciones.

**Validación cruzada sobre entrenamiento.** Al ejecutar cinco particiones, h225 obtuvo **52,615 ± 4,104** de RMSE. El modelo de partida tenía **52,203** en el historial del grupo. La selección por RMSE web mejoró el resultado en Presencial y empeoró la media de validación cruzada en 0,412.

## Cómo reproducir h225

Desde la raíz de `main`, con Python 3.13 (versión comprobada en Windows, 3.13.15), ejecuta lo siguiente.

```bash
python -m pip install -r requirements.txt
python -m src.train
```

El comando entrena con `data/raw/train.csv` y escribe `submissions/submission_Alberto_Conesa_v2.csv` en el orden de `data/raw/test.csv`. El aviso de convergencia de Gamma aparece al alcanzar las nueve iteraciones configuradas en h225. Para identificar la entrega en la web, usa **Alberto Conesa v2** y **Presencial**. [Evaluador de la práctica](https://ic2526p1.streamlit.app/).

## Cómo continuar

1. Crea una rama desde `main` y modifica solo los valores de los hiperparámetros en `src/modelo.py`. Conserva los CSV originales, las variables, los componentes, los pesos y las semillas.
2. Genera un archivo con nombre propio, por ejemplo con `python -m src.train Alberto_Conesa_v2_siguiente`. Usa la salida directa de ese comando para la evaluación presencial.
3. Para medir también la validación cruzada sobre entrenamiento, ejecuta `python -m src.evaluar`. Usa cinco particiones y semilla 42. Al comparar dos RMSE, indica siempre si ambos proceden de la web o si ambos proceden de validación cruzada.
4. Si propones un cambio para `main`, incluye en el PR los valores anteriores y nuevos, la referencia con la que comparaste y el resultado. [Historial de mejoras](HISTORIAL.md) · [Bitácora de los 227 ensayos](documentacion/BITACORA_ALBERTO_CONESA_V2.md).

## Archivo anterior a Alberto Conesa v2

El antiguo `main`, con sus cuadernos, informes, scripts de ajuste sobre entregas y CSV históricos, se conserva en una rama de archivo. Esos resultados pertenecen a la etapa anterior. [Consultar el antiguo main](https://github.com/Liria18/practica-ic/tree/archivo/main-anterior-a-v2).
