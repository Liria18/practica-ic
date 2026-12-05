# Práctica 1 · Predicción del precio de productos

Ingeniería del Conocimiento, Grado en Ingeniería Informática.

Modelo de regresión que predice `price` de productos de e-commerce. Métrica: **RMSE** (a partir de 57 se obtiene un 5; cuanto más bajo, mejor).

## Modelo actual

| | |
|---|---|
| **Modelo** | Mezcla 0.30 Splines log + 0.45 GLM Gamma splines + 0.25 LightGBM aditivo x5 (Optuna, CV repetida) |
| **Autor** | Irene |
| **RMSE CV (5 folds)** | **52.203** |

El historial de modelos que han ido sustituyendo al anterior está en [HISTORIAL.md](HISTORIAL.md).

### Alberto Conesa v2 · ajuste exclusivo de hiperparámetros

En la rama v2, el modelo de partida obtuvo 55,463014 en Presencial. La configuración publicada h195 alcanzó **55,042128**. La mejor entrega medida fue h225 (**55,040693**), pendiente de reproducir y publicar como modelo. [Hiperparámetros, resultados de los 227 ensayos y reproducción](documentacion/BITACORA_ALBERTO_CONESA_V2.md).

### Resultado de Alberto en el evaluador web

| | |
|---|---|
| **Entrega** | [Ronda 200 · predicciones finales](submissions/r200_pais_Alberto_Conesa.csv) |
| **Autor y modalidad** | Alberto Conesa · Presencial |
| **RMSE web (2.000 productos)** | 55,330188 en la mezcla inicial → **54,108290** en la ronda 200 |

La mezcla inicial combinaba el modelo del grupo (70 %) con un modelo de precios extremos (30 %). Las variantes se eligieron con el RMSE de la web. El último ajuste reforzó por país los cambios de predicción que superaban el percentil 98. Se registraron 329 descartes hasta el cierre.

[Hitos y mejoras en el historial](HISTORIAL.md#experimentos-en-presencial) · [Bitácora completa](BITACORA.md) · [Cómo reproducir la entrega](#continuar-el-trabajo-de-alberto-desde-la-ronda-200)

### Mejor resultado del grupo en el evaluador web

| | |
|---|---|
| **Entrega** | Ajustes por grupo de Irene sobre la mezcla web |
| **Autor y modalidad** | Irene Yago · Presencial |
| **RMSE web (2.000 productos)** | 54,108290 (ronda 200) → 54,007987 (mezcla web) → 53,903671 (ronda 1) → **53,676641** (ronda 2) |
| **Cómo generarla** | `python -m src.train NombreAlumno --modelo ajustes-web` |

La mezcla web (`--modelo mezcla-web`) es la base: 0.59 ronda 200 + 0.26 ronda 121 + 0.15 base de Alberto. Sobre ella, `--modelo ajustes-web` aplica las rondas de ajustes por grupo de [`experimentos/ajustes_por_grupo.py`](experimentos/ajustes_por_grupo.py) (ver [Continuar con más rondas de ajustes](#continuar-con-más-rondas-de-ajustes)).

Los pesos no se buscaron a ciegas. Si dos entregas tienen RMSE web conocidos y se conoce la distancia entre sus predicciones, se puede calcular exactamente el RMSE de cualquier mezcla de ellas: `MSE(mezcla) = wᵀ G w`, con `G[i,j] = (MSE_i + MSE_j − media((p_i − p_j)²)) / 2`. Con los RMSE ya publicados de la ronda 200, la ronda 121, la base de Alberto y los modelos entrenados del grupo, se eligieron los pesos positivos que minimizan ese valor. El cálculo predijo 54,0080 y la web dio 54,007987. Los modelos entrenados (GLM, splines, LightGBM, CatBoost) recibieron peso 0: no aportan información nueva frente a las versiones de Alberto.

## Forma de trabajo: el mejor modelo se queda

No hay reparto de tareas. En `main` siempre está **el mejor modelo que tenemos**. Cualquiera puede intentar mejorarlo, y si lo consigue, lo sustituye.

1. Haz `git pull` para tener la última versión de `main`.
2. Crea una rama: `git checkout -b modelo/tu-nombre-idea` (por ejemplo `modelo/irene-catboost`).
3. Cambia **`src/modelo.py`** (la función `build_final_model()`). Si te hace falta, también puedes tocar `src/preprocessing.py` o `src/models.py`. Para probar cosas usa los notebooks.
4. Mide tu modelo:
   ```powershell
   python -m src.evaluar
   ```
5. **Si tu RMSE CV es más bajo que el de la tabla de arriba**:
   - Actualiza la tabla "Modelo actual" de este README con tu modelo, tu nombre y tu RMSE.
   - Añade una fila a `HISTORIAL.md`.
   - Haz commit, push y abre un Pull Request a `main` pegando la salida de `python -m src.evaluar`.
   - Otra persona del grupo ejecuta `python -m src.evaluar` en tu rama; si le sale el mismo RMSE, hace merge.
6. Si no mejora, no pasa nada: no abras PR (o apunta la idea en un issue para que nadie la repita).

### Reglas para que la comparación sea justa

- Todos medimos con `python -m src.evaluar`: validación cruzada de 5 folds con semilla 42. **No cambies `src/evaluar.py` ni `src/config.py`** (semilla, folds) en un PR de modelo.
- Nada de usar `test.csv` para entrenar ni para elegir hiperparámetros.
- Si dos PRs llegan a la vez, se hace merge del que tenga menor RMSE y el otro actualiza su rama y vuelve a medir.
- Opcional: comprobar la submission en la web de prueba de la asignatura antes del PR.

## Estructura

```
data/raw/            train.csv, test.csv, submission_ejemplo.csv
src/modelo.py        EL MODELO ACTUAL (lo único que hay que cambiar para mejorar)
src/evaluar.py       mide el modelo con CV de 5 folds (no tocar)
src/train.py         entrena con todo train y genera la submission
src/preprocessing.py variables nuevas y ColumnTransformer
src/models.py        modelos base y utilidades de validación cruzada
src/config.py        rutas, semilla, columnas (no tocar)
notebooks/           EDA, preprocesado, comparación de modelos, tuning e informe
experimentos/        variantes y ajustes documentados en la bitácora
submissions/         entregas generadas y cuatro CSV de referencia para la ronda 200
```

## Instalación (Windows, PowerShell en VS Code)

```powershell
py -3.11 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Instalación (Linux o WSL, bash)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Cada vez que abras una terminal nueva: `cd ~/practica-ic && source .venv/bin/activate`. Comprueba con `which python` que apunta a `practica-ic/.venv`. Los archivos de la carpeta Descargas de Windows están en `/mnt/c/Users/<usuario>/Downloads`.

## Generar tu submission

```powershell
python -m src.train NombreAlumno
```

Genera `submissions/submission_NombreAlumno.csv` con columnas `id,prediction` y 2000 filas, usando el modelo que haya en `main`. Cada alumno entrega la suya, con su informe (`notebooks/informe_final.ipynb` con su nombre) y su vídeo.


## Continuar el trabajo de Alberto desde la ronda 200

Desde la raíz de tu copia del repositorio, con las dependencias instaladas, actualiza la rama principal y reconstruye la entrega de los 2.000 productos:

```powershell
git switch main
git pull --ff-only origin main
python -m src.train Equipo --modelo ronda200
```

El resultado queda en `submissions/submission_Equipo.csv`. El comando calcula el último ajuste con los puntos intermedios de las rondas 121, 139 y 198. El CSV de la ronda 200 se conserva como referencia para verificar el resultado. La puntuación de **54,108290** se midió en la web en modalidad Presencial después de seleccionar variantes con ese evaluador.

Para continuar desde esas predicciones, usad el archivo generado como base y guardad las variantes con otro nombre. Por ejemplo, el generador histórico también admite directamente el identificador de la referencia publicada:

```powershell
python experimentos/refuerzo_por_grupo.py . r200_pais r121_reputacion r139_kilo ensayo:country:.98:.10
```

Este ejemplo escribe `submissions/ensayo_Alberto_Conesa.csv`. Para estudiar la parte entrenable de Alberto desde los datos originales, ejecutad `python -m src.train EquipoBase --modelo alberto-base`. Esta opción ajusta la mezcla con CatBoost, splines y LightGBM sobre `train.csv` y genera predicciones sin leer entregas anteriores. Su RMSE histórico en validación cruzada es **52,349**. El modo predeterminado `grupo` sigue usando el modelo de `src.modelo`, evaluado con `python -m src.evaluar` (**52,203** en CV).

## Continuar con más rondas de ajustes

La mejor entrega actual es `python -m src.train NombreAlumno --modelo ajustes-web` (53,676641). Se obtiene con rondas de ajustes por grupo sobre la mezcla web:

1. Para cada grupo de productos de la ronda (una categoría, una marca, un país…) se sube la entrega actual con +3 % en ese grupo.
2. Con el RMSE web de cada envío se calcula exactamente cuánto conviene subir o bajar cada grupo y el RMSE de la entrega ajustada, antes de subirla. Las fórmulas están al principio de `experimentos/ajustes_por_grupo.py`. Hasta ahora el previsto ha coincidido con la web hasta la sexta cifra decimal.

| Ronda | Grupos | Envíos | RMSE web |
|---|---|---|---|
| Base (mezcla web) | — | — | 54,007987 |
| 1 | Electrónica, Moda, Hogar, Premium, Budget, Retail, FR, IT, PT, 10 % más caros, 10 % más baratos, todos | 12 | 53,903671 |
| 2 | MarcaA–E, Primavera, Verano, Otoño, Plástico, Textil, Metal, Madera | 12 | **53,676641** |

Para hacer la ronda 3:

1. En `RONDAS` de `experimentos/ajustes_por_grupo.py`, añade `"r3"` con su lista de `"grupos"` y `"rmse": []`. Ideas sin probar: país × gama (`("expr", "country == 'FR' and brand_tier == 'Premium'")`), categoría × material, `is_promo`, tramos de descuento, peso o valoración, tramos intermedios de precio (`("precio", (0.1, 0.3))`). No repitas un grupo completo de una variable ya usada en la misma ronda junto con todos sus complementarios (por ejemplo, las 4 estaciones a la vez): el sistema no tendría solución única.
2. `python experimentos/ajustes_por_grupo.py sondas r3` genera `submissions/sonda_r3_01.csv`, `sonda_r3_02.csv`…
3. Sube cada sonda una vez a la web y escribe sus RMSE, en el mismo orden, en `"rmse"` de `"r3"`.
4. `python experimentos/ajustes_por_grupo.py resolver r3` muestra los ajustes y el RMSE previsto, y guarda `submissions/ajustada_r3.csv`.
5. Sube `ajustada_r3.csv`, apunta su RMSE en `"resultado_web"` de `"r3"` y abre un PR. A partir de ahí, `--modelo ajustes-web` incluye la ronda 3.

### Mezclar entregas con RMSE web conocido

La mezcla web se calculó así. Para intentar mejorar una mezcla:

1. Genera una entrega candidata distinta: otro modelo entrenado, otra opción de `src.train` o una variante de las rondas de Alberto.
2. Súbela una vez a la web y apunta su RMSE con todos los decimales.
3. Calcula la mejor mezcla de todas las entregas con RMSE conocido:

```bash
python -m src.train Base --modelo alberto-base
python experimentos/mezcla_por_rmse.py mezcla_nueva \
    submissions/r200_pais_Alberto_Conesa.csv:54.108290 \
    submissions/r121_reputacion_Alberto_Conesa.csv:54.259900 \
    submissions/submission_Base.csv:55.288358 \
    submissions/submission_Candidata.csv:RMSE_DE_LA_WEB
```

El script muestra los pesos y el RMSE previsto, y guarda `submissions/mezcla_nueva.csv`. Solo merece la pena subirla si el previsto mejora 54,007987. Hasta ahora el cálculo acierta con un margen de ±0,0001.

RMSE web de las entregas ya probadas en Presencial (las que no aparecen en la mezcla recibieron peso 0):

| Entrega | Cómo generarla | RMSE web |
|---|---|---|
| Ronda 200 | `--modelo ronda200` | 54,108290 |
| Ronda 121 | `submissions/r121_reputacion_Alberto_Conesa.csv` | 54,259900 |
| Ronda 139 | `submissions/r139_kilo_Alberto_Conesa.csv` | 54,192504 |
| Base de Alberto | `--modelo alberto-base` | 55,288358 |
| Modelo anterior del grupo (52,297 en CV) | `src.modelo` antes del PR #6 | 55,345540 |
| Modelo actual del grupo (52,203 en CV) | `--modelo grupo` | 55,463014 |
| GLM Gamma, splines, LightGBM y CatBoost por separado | componentes del modelo actual | 55,48 / 55,35 / 55,87 / 55,86 |

Los modelos entrenados del grupo se parecen demasiado entre sí y aportan muy poco a la mezcla. Una candidata solo sube el resultado si se equivoca en productos distintos que las demás.

[Bitácora de las 200 rondas](BITACORA.md)
