# ThermoAI — Conversor Neuronal (°C → °F y K)

Herramienta web interactiva basada en el modelo neuronal entrenado en `Tarea_Celsius_a_Fahrenheit_y_Kelvin.ipynb` (`Dense(units=2, input_shape=[1])`, normalización Z-score, pérdida MSE y optimizador Adam).

## Estructura

- `model.py`: Implementación, entrenamiento, persistencia e inferencia de la red neuronal.
- `app.py`: Servidor FastAPI y endpoints REST (`/api/model`, `/api/predict`, `/api/predict-batch`, `/api/train`).
- `saved_model/celsius_model.json`: Pesos entrenados y curva de pérdida persistidos.
- `static/`: Interfaz web (`index.html`, `styles.css`, `app.js`).

## Ejecución local

```bash
pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Luego abre `http://127.0.0.1:8000` en tu navegador.
