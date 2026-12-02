"""Red neuronal implementada con NumPy puro.

Se usa cuando TensorFlow no está instalado o la CPU no soporta AVX.
Reproduce una capa ``Dense(1 -> 2)`` entrenada con Adam y error cuadrático medio.
"""

import numpy as np


class _Historial:
    """Objeto mínimo compatible con ``keras.callbacks.History``."""

    def __init__(self, perdida):
        self.history = {"loss": perdida}


class RedNeuronalNumPy:
    """Perceptrón de una capa (regresión lineal) entrenado con Adam."""

    def __init__(self, learning_rate: float = 0.05, seed: int = 42):
        self.learning_rate = learning_rate
        self.seed = seed
        self.pesos: np.ndarray | None = None
        self.sesgo: np.ndarray | None = None
        self.historial: _Historial | None = None

    def entrenar(self, entradas, salidas, epochs: int = 1000, verbose: int = 0):
        """Entrena la red y devuelve el historial con la pérdida por época."""
        entradas = np.asarray(entradas, dtype=float).reshape(-1, 1)
        salidas = np.asarray(salidas, dtype=float)

        n_entradas = entradas.shape[1]
        n_salidas = salidas.shape[1]

        # Inicialización Glorot uniforme, como la capa Dense de Keras.
        rng = np.random.default_rng(self.seed)
        limite = np.sqrt(6 / (n_entradas + n_salidas))
        self.pesos = rng.uniform(-limite, limite, size=(n_entradas, n_salidas))
        self.sesgo = np.zeros(n_salidas)

        # Estado del optimizador Adam (mismos hiperparámetros que Keras).
        beta1, beta2, epsilon = 0.9, 0.999, 1e-7
        m_pesos = np.zeros_like(self.pesos)
        v_pesos = np.zeros_like(self.pesos)
        m_sesgo = np.zeros_like(self.sesgo)
        v_sesgo = np.zeros_like(self.sesgo)

        perdidas = []
        n_muestras = entradas.shape[0]

        for epoca in range(1, epochs + 1):
            prediccion = entradas @ self.pesos + self.sesgo
            diferencia = prediccion - salidas

            # MSE medio sobre todas las muestras y salidas.
            perdida = float(np.mean(diferencia**2))
            perdidas.append(perdida)

            # Gradientes de la pérdida respecto a pesos y sesgo.
            gradiente_salida = 2 * diferencia / (n_muestras * n_salidas)
            grad_pesos = entradas.T @ gradiente_salida
            grad_sesgo = gradiente_salida.sum(axis=0)

            # Actualización Adam.
            m_pesos = beta1 * m_pesos + (1 - beta1) * grad_pesos
            v_pesos = beta2 * v_pesos + (1 - beta2) * grad_pesos**2
            m_sesgo = beta1 * m_sesgo + (1 - beta1) * grad_sesgo
            v_sesgo = beta2 * v_sesgo + (1 - beta2) * grad_sesgo**2

            correccion1 = 1 - beta1**epoca
            correccion2 = 1 - beta2**epoca
            self.pesos -= self.learning_rate * (m_pesos / correccion1) / (
                np.sqrt(v_pesos / correccion2) + epsilon
            )
            self.sesgo -= self.learning_rate * (m_sesgo / correccion1) / (
                np.sqrt(v_sesgo / correccion2) + epsilon
            )

            if verbose and (epoca == 1 or epoca % 100 == 0):
                print(f"Época {epoca}/{epochs} - pérdida: {perdida:.6f}")

        self.historial = _Historial(perdidas)
        return self.historial

    def predecir(self, entradas):
        """Devuelve la salida de la red para una o varias entradas."""
        if self.pesos is None or self.sesgo is None:
            raise RuntimeError("La red todavía no ha sido entrenada.")

        entradas = np.asarray(entradas, dtype=float).reshape(-1, 1)
        return entradas @ self.pesos + self.sesgo
