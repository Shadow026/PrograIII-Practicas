from __future__ import annotations

from pathlib import Path
from threading import Lock

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from model import CelsiusNeuralConverter

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="ThermoAI — Conversor Neuronal Celsius a Fahrenheit y Kelvin",
    description="Herramienta web interactiva basada en el modelo neuronal de Tarea_Celsius_a_Fahrenheit_y_Kelvin.ipynb",
    version="1.0.0",
)

model_lock = Lock()
model = CelsiusNeuralConverter.load_or_train()


class PredictRequest(BaseModel):
    celsius: float = Field(..., ge=-273.15, le=100000.0)


class BatchPredictRequest(BaseModel):
    values: list[float] = Field(..., min_length=1, max_length=500)


class TrainRequest(BaseModel):
    epochs: int = Field(default=1000, ge=5, le=5000)
    learning_rate: float = Field(default=0.05, gt=0.0001, le=2.0)
    seed: int = Field(default=42, ge=0, le=999999)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "epochs": model.artifact.epochs}


@app.get("/api/model")
def get_model() -> dict:
    with model_lock:
        return model.metadata()


@app.post("/api/predict")
def predict(payload: PredictRequest) -> dict:
    with model_lock:
        return model.predict_one(payload.celsius)


@app.post("/api/predict-batch")
def predict_batch(payload: BatchPredictRequest) -> dict:
    for val in payload.values:
        if val < -273.15 or val > 100000.0:
            raise HTTPException(
                status_code=422,
                detail=f"Temperatura fuera de rango físico [-273.15, 100000]: {val}",
            )
    with model_lock:
        results = model.predict_batch(payload.values)
    return {"count": len(results), "results": results}


@app.post("/api/train")
def retrain(payload: TrainRequest) -> dict:
    global model
    new_model = CelsiusNeuralConverter.train(
        epochs=payload.epochs,
        learning_rate=payload.learning_rate,
        seed=payload.seed,
    )
    with model_lock:
        new_model.save()
        model = new_model
        return model.metadata()


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")
