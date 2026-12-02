"""Red neuronal implementada con TensorFlow/Keras."""

import numpy as np


class RedNeuronalTensorFlow:
    """Capa ``Dense(1 -> 2)`` de Keras entrenada con Adam y MSE."""

    def __init__(self, learning_rate: float = 0.05):
        import tensorflow as tf

        self.tf = tf
        self.learning_rate = learning_rate
        self.modelo = None
        self.historial = None

    def entrenar(self, entradas, salidas, epochs: int = 1000, verbose: int = 0):
        entradas = np.asarray(entradas, dtype=float).reshape(-1, 1)
        salidas = np.asarray(salidas, dtype=float)

        self.modelo = self.tf.keras.Sequential(
            [self.tf.keras.layers.Dense(units=2, input_shape=(1,))]
        )
        self.modelo.compile(
            optimizer=self.tf.keras.optimizers.Adam(learning_rate=self.learning_rate),
            loss="mean_squared_error",
        )

        self.historial = self.modelo.fit(
            entradas, salidas, epochs=epochs, verbose=verbose
        )
        return self.historial

    def predecir(self, entradas):
        if self.modelo is None:
            raise RuntimeError("El modelo todavía no ha sido entrenado.")

        entradas = np.asarray(entradas, dtype=float).reshape(-1, 1)
        return self.modelo.predict(entradas, verbose=0)
