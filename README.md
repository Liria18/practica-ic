# Práctica 1 · Predicción del precio de productos

Práctica de **Ingeniería del Conocimiento** (Grado en Ingeniería Informática). Se predice el precio (`price`) de productos de un e-commerce a partir de 14 variables de catálogo y de mercado.

**Grupo:** Jose, Irene, Alberto, Pablo y Juan.

## Resultados

| Medición | RMSE |
|---|---:|
| Validación cruzada (5 particiones, semilla 42) | 52,615 ± 4,104 |
| Evaluador de la práctica (modalidad Presencial) | **55,0407** (1.º) |

El modelo es un ensamblado de **30 % Ridge con splines + 45 % GLM Gamma + 25 % LightGBM** (media de 5 semillas), con la configuración de hiperparámetros h225.

## Estructura del repositorio

```
├── data/raw/                      # Datos originales: train.csv, test.csv y submission_ejemplo.csv
├── notebooks/informe_final.ipynb  # Informe y todo el código: EDA, preprocesado, modelos, CV y submission
├── submissions/                   # Aquí se genera el CSV de entrega (no se sube a GitHub)
├── documentacion/                 # Bitácora de los 227 ensayos de hiperparámetros
├── HISTORIAL.md                   # Resumen de las mejoras del modelo
└── requirements.txt               # Dependencias con versiones fijas
```

## Cómo ejecutarlo

1. Instala Python 3.12 o 3.13 y crea un entorno virtual:
   ```
   python -m venv .venv
   .venv\Scripts\activate        # Windows (en Linux/Mac: source .venv/bin/activate)
   python -m pip install -r requirements.txt
   ```
2. Abre `notebooks/informe_final.ipynb` en VS Code o Jupyter y selecciona el kernel `.venv`.
3. Pulsa **Ejecutar todo**. Tarda alrededor de un minuto.

El notebook muestra el EDA, calcula la validación cruzada (52,615) y genera `submissions/submission_notebook.csv` con las columnas `id` y `prediction` para los 2.000 productos de test. Para entregarlo, renómbralo a `submission_NombreAlumno.csv`.

## Cómo contribuir

1. Crea una rama desde `main`.
2. Haz los cambios en `notebooks/informe_final.ipynb` y ejecútalo entero con **Ejecutar todo**.
3. Abre un pull request con la CV y el RMSE del evaluador antes y después del cambio. Un compañero lo revisa antes de fusionarlo.

## Documentación

- [Historial de mejoras del modelo](HISTORIAL.md)
- [Bitácora de los 227 ensayos de hiperparámetros](documentacion/BITACORA_ALBERTO_CONESA_V2.md)
- [Evaluador de la práctica](https://ic2526p1.streamlit.app/)