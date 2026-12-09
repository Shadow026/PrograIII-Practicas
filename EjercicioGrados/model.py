from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable

import numpy as np

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "saved_model" / "celsius_model.json"

# Exact training dataset from Tarea_Celsius_a_Fahrenheit_y_Kelvin.ipynb
DEFAULT_CELSIUS = np.array(
    [-40, -10, 0, 8, 15, 22, 38, 50, 100, -25, 5, 30, 60, 75, 90],
    dtype=float,
)


@dataclass
class ModelArtifact:
    weights: list[list[float]]  # shape (1, 2)
    bias: list[float]  # shape (2,)
    media_c: float
    std_c: float
    media_s: list[float]  # [mean_f, mean_k]
    std_s: list[float]  # [std_f, std_k]
    epochs: int
    learning_rate: float
    final_loss: float
    loss_history: list[float]
    training_samples: int


class CelsiusNeuralConverter:
    """
    Replicates the 1-layer Dense(units=2, input_shape=[1]) neural network
    from Tarea_Celsius_a_Fahrenheit_y_Kelvin.ipynb using Z-score normalization,
    MSE loss, and the Adam optimizer.
    """

    def __init__(self, artifact: ModelArtifact) -> None:
        self.artifact = artifact
        self.W = np.array(artifact.weights, dtype=float)
        self.b = np.array(artifact.bias, dtype=float)
        self.media_c = float(artifact.media_c)
        self.std_c = float(artifact.std_c)
        self.media_s = np.array(artifact.media_s, dtype=float)
        self.std_s = np.array(artifact.std_s, dtype=float)

    @classmethod
    def train(
        cls,
        epochs: int = 1000,
        learning_rate: float = 0.05,
        seed: int = 42,
    ) -> "CelsiusNeuralConverter":
        celsius = DEFAULT_CELSIUS.copy()
        fahrenheit = celsius * 9.0 / 5.0 + 32.0
        kelvin = celsius + 273.15
        salidas = np.column_stack((fahrenheit, kelvin))

        media_c = float(celsius.mean())
        std_c = float(celsius.std())
        media_s = salidas.mean(axis=0)
        std_s = salidas.std(axis=0)

        x_norm = ((celsius - media_c) / std_c)[:, None]  # (N, 1)
        y_norm = (salidas - media_s) / std_s  # (N, 2)

        rng = np.random.default_rng(seed)
        limit = np.sqrt(6.0 / (1.0 + 2.0))  # Glorot uniform
        W = rng.uniform(-limit, limit, size=(1, 2))
        b = np.zeros(2, dtype=float)

        # Adam state
        beta1, beta2, eps = 0.9, 0.999, 1e-7
        m_W = np.zeros_like(W)
        v_W = np.zeros_like(W)
        m_b = np.zeros_like(b)
        v_b = np.zeros_like(b)

        loss_history: list[float] = []

        for t in range(1, epochs + 1):
            y_pred = x_norm @ W + b
            diff = y_pred - y_norm
            loss = float(np.mean(diff ** 2))
            loss_history.append(loss)

            d_y = (2.0 / diff.size) * diff
            dW = x_norm.T @ d_y
            db = np.sum(d_y, axis=0)

            m_W = beta1 * m_W + (1.0 - beta1) * dW
            v_W = beta2 * v_W + (1.0 - beta2) * (dW ** 2)
            m_W_hat = m_W / (1.0 - beta1 ** t)
            v_W_hat = v_W / (1.0 - beta2 ** t)
            W -= learning_rate * m_W_hat / (np.sqrt(v_W_hat) + eps)

            m_b = beta1 * m_b + (1.0 - beta1) * db
            v_b = beta2 * v_b + (1.0 - beta2) * (db ** 2)
            m_b_hat = m_b / (1.0 - beta1 ** t)
            v_b_hat = v_b / (1.0 - beta2 ** t)
            b -= learning_rate * m_b_hat / (np.sqrt(v_b_hat) + eps)

        artifact = ModelArtifact(
            weights=W.tolist(),
            bias=b.tolist(),
            media_c=media_c,
            std_c=std_c,
            media_s=media_s.tolist(),
            std_s=std_s.tolist(),
            epochs=epochs,
            learning_rate=learning_rate,
            final_loss=loss_history[-1] if loss_history else 0.0,
            loss_history=loss_history,
            training_samples=len(celsius),
        )
        return cls(artifact)

    def save(self, path: Path = MODEL_PATH) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(asdict(self.artifact), indent=2), encoding="utf-8")

    @classmethod
    def load_or_train(cls, path: Path = MODEL_PATH) -> "CelsiusNeuralConverter":
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            return cls(ModelArtifact(**data))
        model = cls.train()
        model.save(path)
        return model

    def predict_one(self, celsius_value: float) -> dict:
        c = float(celsius_value)
        c_norm = (c - self.media_c) / self.std_c
        raw_norm = np.array([[c_norm]]) @ self.W + self.b
        denorm = raw_norm[0] * self.std_s + self.media_s

        f_ai = float(denorm[0])
        k_ai = float(denorm[1])
        f_exact = c * 9.0 / 5.0 + 32.0
        k_exact = c + 273.15

        return {
            "celsius": c,
            "fahrenheit_ai": f_ai,
            "kelvin_ai": k_ai,
            "fahrenheit_exact": f_exact,
            "kelvin_exact": k_exact,
            "error_fahrenheit": abs(f_ai - f_exact),
            "error_kelvin": abs(k_ai - k_exact),
            "celsius_norm": float(c_norm),
            "output_norm": [float(raw_norm[0][0]), float(raw_norm[0][1])],
        }

    def predict_batch(self, celsius_values: Iterable[float]) -> list[dict]:
        return [self.predict_one(v) for v in celsius_values]

    def effective_parameters(self) -> dict:
        """
        Computes the effective denormalized linear equations learned by the
        single-layer network:
            y = ((x - media_c) / std_c) * W + b) * std_s + media_s
              = slope * x + intercept
        """
        slopes = (self.W[0] * self.std_s) / self.std_c
        intercepts = self.media_s + self.std_s * (
            self.b - (self.W[0] * self.media_c) / self.std_c
        )
        return {
            "normalized_weights": {
                "w_fahrenheit": float(self.W[0][0]),
                "w_kelvin": float(self.W[0][1]),
                "b_fahrenheit": float(self.b[0]),
                "b_kelvin": float(self.b[1]),
            },
            "normalization_stats": {
                "media_c": self.media_c,
                "std_c": self.std_c,
                "media_f": float(self.media_s[0]),
                "std_f": float(self.std_s[0]),
                "media_k": float(self.media_s[1]),
                "std_k": float(self.std_s[1]),
            },
            "learned_equations": {
                "fahrenheit": {
                    "slope": float(slopes[0]),
                    "intercept": float(intercepts[0]),
                    "theoretical_slope": 1.8,
                    "theoretical_intercept": 32.0,
                },
                "kelvin": {
                    "slope": float(slopes[1]),
                    "intercept": float(intercepts[1]),
                    "theoretical_slope": 1.0,
                    "theoretical_intercept": 273.15,
                },
            },
        }

    def metadata(self) -> dict:
        # Downsample loss history cleanly if very large while keeping key points
        history = self.artifact.loss_history
        total = len(history)
        step = max(1, total // 120)
        sampled = [
            {"epoch": i + 1, "loss": history[i]}
            for i in range(0, total, step)
        ]
        if total > 0 and sampled[-1]["epoch"] != total:
            sampled.append({"epoch": total, "loss": history[-1]})

        dataset = [
            {
                "celsius": float(c),
                "fahrenheit": float(c * 9.0 / 5.0 + 32.0),
                "kelvin": float(c + 273.15),
            }
            for c in DEFAULT_CELSIUS
        ]

        return {
            "architecture": "Sequential([Dense(units=2, input_shape=[1])])",
            "optimizer": "Adam",
            "loss_function": "mean_squared_error",
            "epochs": self.artifact.epochs,
            "learning_rate": self.artifact.learning_rate,
            "final_loss": self.artifact.final_loss,
            "training_samples": self.artifact.training_samples,
            "parameters": self.effective_parameters(),
            "loss_curve": sampled,
            "dataset": dataset,
        }
