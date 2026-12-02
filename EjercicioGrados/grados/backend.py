"""Selección del backend de cálculo para la red neuronal."""

import importlib.util
import pathlib


def _cpu_soporta_avx() -> bool:
    """Comprueba si la CPU soporta AVX (necesario para TensorFlow oficial).

    En sistemas que no son Linux se asume que sí; si no, se intenta usar
    TensorFlow y, si falla, el usuario puede forzar el backend ``numpy``.
    """
    try:
        cpuinfo = pathlib.Path("/proc/cpuinfo").read_text()
    except OSError:
        return True

    for linea in cpuinfo.splitlines():
        if linea.startswith("flags"):
            return "avx" in linea.split()
    return True


def tensorflow_utilizable() -> bool:
    """Indica si TensorFlow está instalado y puede ejecutarse en esta CPU."""
    return importlib.util.find_spec("tensorflow") is not None and _cpu_soporta_avx()


def elegir_backend(preferido: str = "auto") -> str:
    """Devuelve el backend a usar: ``"tensorflow"`` o ``"numpy"``.

    Args:
        preferido: ``"auto"``, ``"tensorflow"`` o ``"numpy"``.
    """
    preferido = preferido.lower()

    if preferido == "numpy":
        return "numpy"

    if preferido == "tensorflow":
        if not _cpu_soporta_avx():
            raise RuntimeError(
                "TensorFlow no puede ejecutarse en esta CPU porque no soporta AVX. "
                "Usa el backend 'numpy' (opción por defecto con 'auto')."
            )
        if importlib.util.find_spec("tensorflow") is None:
            raise RuntimeError(
                "TensorFlow no está instalado. Ejecuta: "
                "pip install -r requirements-tensorflow.txt"
            )
        return "tensorflow"

    if preferido != "auto":
        raise ValueError(
            f"Backend desconocido: {preferido!r}. Usa 'auto', 'numpy' o 'tensorflow'."
        )

    return "tensorflow" if tensorflow_utilizable() else "numpy"
