"""Gráfica del error de entrenamiento."""

import matplotlib.pyplot as plt


def graficar_perdida(perdida, archivo: str = "perdida.png", mostrar: bool = True):
    """Dibuja la pérdida por época, la guarda en disco y opcionalmente la muestra."""
    plt.figure()
    plt.xlabel("Época")
    plt.ylabel("Pérdida (error)")
    plt.plot(perdida)

    if archivo:
        plt.savefig(archivo, bbox_inches="tight")

    if mostrar:
        plt.show()

    plt.close()
