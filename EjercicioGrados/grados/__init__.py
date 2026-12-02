"""Paquete para entrenar y usar una red neuronal que convierte grados Celsius."""

from .backend import elegir_backend
from .datos import CELSIUS, crear_datos
from .modelo import ModeloGrados

__all__ = ["CELSIUS", "crear_datos", "elegir_backend", "ModeloGrados"]
