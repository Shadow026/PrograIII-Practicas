# Conversión de grados con una red neuronal (VS Code)
Nota: Algunos cambios realizados en el proyecto se deben a que fue trabajado en una computadorea con kali linux
Proyecto en Python equivalente al notebook `Tarea_Celsius_a_Fahrenheit_y_Kelvin.ipynb`.
Entrena una red neuronal que recibe grados **Celsius** y devuelve **Fahrenheit** y
**Kelvin** al mismo tiempo.

## Estructura

```
EjercicioGrados/
├── main.py                     # Punto de entrada: entrena, grafica y predice
├── grados/
│   ├── __init__.py
│   ├── datos.py                # Datos de entrenamiento y conversiones reales
│   ├── modelo.py               # Modelo: normalización, entrenamiento, predicción
│   ├── backend.py              # Elige TensorFlow o NumPy según el equipo
│   ├── backend_tensorflow.py   # Red neuronal con TensorFlow/Keras
│   ├── backend_numpy.py        # Red neuronal equivalente con NumPy puro
│   └── graficas.py             # Gráfica de la pérdida
├── requirements.txt            # Dependencias básicas (NumPy + Matplotlib)
├── requirements-tensorflow.txt # TensorFlow opcional
├── .vscode/
│   ├── launch.json             # Ejecutar con F5
│   └── settings.json
└── README.md
```

## Requisitos

- Python 3.10 o superior
- NumPy y Matplotlib
- TensorFlow (opcional, ver más abajo)

## Instalación

Desde la carpeta del proyecto:

```bash
python3 -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

En VS Code, selecciona el intérprete del entorno virtual:
`Ctrl+Shift+P` → **Python: Select Interpreter** → `.venv/bin/python`.

### TensorFlow opcional

El proyecto funciona sin TensorFlow: incluye una implementación equivalente en
NumPy que entrena la misma red (capa densa 1→2, Adam, MSE y normalización).

Si quieres usar TensorFlow:

```bash
pip install -r requirements-tensorflow.txt
```

El backend se elige automáticamente:

- **TensorFlow** si está instalado y la CPU soporta AVX.
- **NumPy** en caso contrario.

> **Nota sobre el hardware:** los binarios oficiales de TensorFlow requieren una
> CPU con AVX. En equipos sin AVX (por ejemplo, Intel Celeron N5100) TensorFlow
> termina con `SIGILL`. En ese caso el proyecto usa NumPy automáticamente.

Puedes forzar el backend con `--backend numpy` o `--backend tensorflow`.

## Ejecución

```bash
python main.py
```

Salida esperada:

```
-40.0 °C = -40.0 °F = 233.14999999999998 K
-10.0 °C = 14.0 °F = 263.15 K
0.0 °C = 32.0 °F = 273.15 K
8.0 °C = 46.4 °F = 281.15 K
15.0 °C = 59.0 °F = 288.15 K
Backend: numpy
¡Modelo entrenado!

51.0 °C ->
  Fahrenheit (IA): 123.80 °F  | real: 123.80 °F
  Kelvin (IA):     324.15 K   | real: 324.15 K
```

Opciones disponibles:

```bash
python main.py --celsius 100          # Convertir otro valor
python main.py --epochs 2000          # Cambiar las épocas de entrenamiento
python main.py --sin-grafica          # No abrir la ventana de la gráfica
python main.py --backend numpy        # Forzar NumPy
python main.py --backend tensorflow   # Forzar TensorFlow (si es compatible)
```

La gráfica de la pérdida se guarda como `perdida.png` en la carpeta del proyecto.

También puedes ejecutar el proyecto desde VS Code con `F5`
(configuración **Entrenar y predecir (Python)**).

## Cómo funciona

1. `grados/datos.py` genera los datos de entrenamiento y las salidas reales.
2. `grados/modelo.py` normaliza los datos (media 0, desviación 1), entrena una
   capa `Dense(units=2)` con el optimizador Adam y pérdida `mean_squared_error`,
   y desnormaliza las predicciones.
3. `main.py` entrena el modelo, muestra la gráfica de la pérdida y compara la
   predicción de la IA con la fórmula real.
