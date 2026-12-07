"""Genera los corazones de vida (pixel art, 13x12 píxeles) a partir de una cuadrícula.

Salida en assets/interfaz/: corazon_lleno.png, corazon_medio.png, corazon_vacio.png
Cada píxel del dibujo se amplía ESCALA veces (sin suavizar).
"""
import os
from PIL import Image

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
ESCALA = 5

# K = contorno negro · D = rojo oscuro · R = rojo · W = brillo blanco · . = transparente
DIBUJO = [
    "..KKK...KKK..",
    ".KDDDK.KDDDK.",
    "KDRRRDKDRWRDK",
    "KDRRRRDRRRWDK",
    "KDRRRRRRRWRDK",
    "KDRRRRRRRRRDK",
    ".KDRRRRRRRDK.",
    "..KDRRRRRDK..",
    "...KDRRRDK...",
    "....KDRDK....",
    ".....KDK.....",
    "......K......",
]
LLENO = {"K": (0, 0, 0), "D": (185, 25, 30), "R": (237, 28, 36), "W": (255, 255, 255)}
VACIO = {"K": (0, 0, 0), "D": (55, 30, 30), "R": (75, 45, 45), "W": (75, 45, 45)}   # hueco oscuro


def corazon(colores_izq, colores_der, mitad=6):
    """Columnas 0..mitad con colores_izq, el resto con colores_der."""
    img = Image.new("RGBA", (13, 12), (0, 0, 0, 0))
    for y, fila in enumerate(DIBUJO):
        for x, c in enumerate(fila):
            if c != ".":
                img.putpixel((x, y), (colores_izq if x <= mitad else colores_der)[c] + (255,))
    return img.resize((13 * ESCALA, 12 * ESCALA), Image.NEAREST)


os.makedirs(f"{A}/interfaz", exist_ok=True)
corazon(LLENO, LLENO).save(f"{A}/interfaz/corazon_lleno.png")
corazon(LLENO, VACIO).save(f"{A}/interfaz/corazon_medio.png")
corazon(VACIO, VACIO).save(f"{A}/interfaz/corazon_vacio.png")
print("ok")
