"""Datos de entrenamiento para la conversión de temperaturas."""

import numpy as np

# Temperaturas de entrada en grados Celsius (las mismas del notebook original)
CELSIUS = np.array(
    [-40, -10, 0, 8, 15, 22, 38, 50, 100, -25, 5, 30, 60, 75, 90],
    dtype=float,
)


def crear_datos():
    """Devuelve las entradas en Celsius y las salidas reales en Fahrenheit y Kelvin.

    Salidas:
        celsius:    arreglo de forma (n_muestras,)
        fahrenheit: arreglo de forma (n_muestras,)
        kelvin:     arreglo de forma (n_muestras,)
        salidas:    matriz de forma (n_muestras, 2) con [fahrenheit, kelvin]
    """
    fahrenheit = CELSIUS * 9 / 5 + 32
    kelvin = CELSIUS + 273.15
    salidas = np.column_stack((fahrenheit, kelvin))
    return CELSIUS, fahrenheit, kelvin, salidas
