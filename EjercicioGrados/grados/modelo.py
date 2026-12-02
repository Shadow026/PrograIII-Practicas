"""Red neuronal que aprende a convertir grados Celsius a Fahrenheit y Kelvin.

El backend se elige automáticamente:

* ``tensorflow`` si está instalado y la CPU soporta AVX.
* ``numpy`` en caso contrario (implementación equivalente sin TensorFlow).
"""

import numpy as np

from .backend import elegir_backend


class ModeloGrados:
    """Modelo de regresión con una capa densa y dos salidas.

    La entrada (Celsius) y las salidas (Fahrenheit, Kelvin) se normalizan
    con media 0 y desviación 1 antes de entrenar, y se desnormalizan al predecir.
    """

    def __init__(self, learning_rate: float = 0.05, backend: str = "auto"):
        self.learning_rate = learning_rate
        self.backend = elegir_backend(backend)
        self.media_c: float | None = None
        self.std_c: float | None = None
        self.media_s: np.ndarray | None = None
        self.std_s: np.ndarray | None = None
        self.historial = None

        if self.backend == "tensorflow":
            from .backend_tensorflow import RedNeuronalTensorFlow

            self.red = RedNeuronalTensorFlow(learning_rate=learning_rate)
        else:
            from .backend_numpy import RedNeuronalNumPy

            self.red = RedNeuronalNumPy(learning_rate=learning_rate)

    def _normalizar_entrada(self, celsius):
        return (np.asarray(celsius, dtype=float) - self.media_c) / self.std_c

    def entrenar(self, celsius, salidas, epochs: int = 1000, verbose: int = 0):
        """Normaliza los datos, entrena la red y devuelve el historial."""
        celsius = np.asarray(celsius, dtype=float)
        salidas = np.asarray(salidas, dtype=float)

        # Normalización (media 0, desviación 1)
        self.media_c, self.std_c = celsius.mean(), celsius.std()
        self.media_s, self.std_s = salidas.mean(axis=0), salidas.std(axis=0)

        celsius_norm = self._normalizar_entrada(celsius)
        salidas_norm = (salidas - self.media_s) / self.std_s

        self.historial = self.red.entrenar(
            celsius_norm, salidas_norm, epochs=epochs, verbose=verbose
        )
        return self.historial

    def predecir(self, celsius):
        """Predice [Fahrenheit, Kelvin] para uno o varios valores en Celsius."""
        if self.historial is None:
            raise RuntimeError("El modelo todavía no ha sido entrenado.")

        entrada = self._normalizar_entrada(celsius)
        return self.red.predecir(entrada) * self.std_s + self.media_s

    def predecir_uno(self, valor: float):
        """Predice Fahrenheit y Kelvin para un único valor en Celsius."""
        resultado = self.predecir(np.array([valor]))
        return float(resultado[0][0]), float(resultado[0][1])

    @property
    def perdida(self):
        """Lista con la pérdida registrada en cada época."""
        if self.historial is None:
            return []
        return self.historial.history["loss"]
