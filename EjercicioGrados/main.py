"""Entrena la red neuronal y muestra la conversión de Celsius a Fahrenheit y Kelvin.

Equivalente al notebook Tarea_Celsius_a_Fahrenheit_y_Kelvin.ipynb.
"""

import argparse

from grados import crear_datos
from grados.graficas import graficar_perdida
from grados.modelo import ModeloGrados


def pedir_temperatura(mensaje: str = "Ingresa una temperatura en °C (Enter para salir): "):
    """Pide un número por teclado.

    Devuelve el valor como ``float`` o ``None`` si el usuario deja el campo vacío
    (o si se cierra la entrada). Acepta coma decimal, por ejemplo ``25,5``.
    """
    while True:
        try:
            texto = input(mensaje).strip()
        except EOFError:
            return None

        if not texto:
            return None

        try:
            return float(texto.replace(",", "."))
        except ValueError:
            print("  Valor inválido. Escribe un número, por ejemplo 25 o -10.5")


def mostrar_conversion(modelo: ModeloGrados, valor: float):
    """Muestra la predicción de la IA y la compara con la fórmula real."""
    pred_f, pred_k = modelo.predecir_uno(valor)

    print(f"\n{valor} °C ->")
    print(
        f"  Fahrenheit (IA): {pred_f:.2f} °F  | real: {valor * 9 / 5 + 32:.2f} °F"
    )
    print(f"  Kelvin (IA):     {pred_k:.2f} K   | real: {valor + 273.15:.2f} K")


def main():
    parser = argparse.ArgumentParser(
        description="Convierte grados Celsius a Fahrenheit y Kelvin con una red neuronal."
    )
    parser.add_argument(
        "--celsius",
        type=float,
        default=None,
        help=(
            "Temperatura en Celsius que se desea convertir. "
            "Si se omite, el programa la pide por teclado."
        ),
    )
    parser.add_argument(
        "--epochs",
        type=int,
        default=1000,
        help="Número de épocas de entrenamiento (por defecto: 1000).",
    )
    parser.add_argument(
        "--sin-grafica",
        action="store_true",
        help="No mostrar la gráfica de la pérdida.",
    )
    parser.add_argument(
        "--backend",
        choices=["auto", "numpy", "tensorflow"],
        default="auto",
        help="Motor de cálculo: auto (por defecto), numpy o tensorflow.",
    )
    args = parser.parse_args()

    # Datos de entrenamiento
    celsius, fahrenheit, kelvin, salidas = crear_datos()

    for c, f, k in zip(celsius[:5], fahrenheit[:5], kelvin[:5]):
        print(f"{c} °C = {f} °F = {k} K")

    # Entrenamiento
    modelo = ModeloGrados(learning_rate=0.05, backend=args.backend)
    print(f"Backend: {modelo.backend}")
    modelo.entrenar(celsius, salidas, epochs=args.epochs)
    print("¡Modelo entrenado!")

    # Gráfica de la pérdida
    graficar_perdida(modelo.perdida, mostrar=not args.sin_grafica)

    # Si se pasó --celsius, se convierte ese único valor.
    if args.celsius is not None:
        mostrar_conversion(modelo, args.celsius)
        return

    # Modo interactivo: el usuario escribe valores hasta dejar vacío.
    print("\nModo interactivo. Escribe una temperatura en °C.")
    while True:
        valor = pedir_temperatura()
        if valor is None:
            print("¡Hasta luego!")
            break
        mostrar_conversion(modelo, valor)


if __name__ == "__main__":
    main()
