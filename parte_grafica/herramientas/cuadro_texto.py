"""Genera la capa del cuadro de diálogo (estilo Pokémon, color sepia) para la parte inferior de la pantalla.

Se dibuja a 1/4 de resolución y se amplía sin suavizar para que tenga aspecto pixel art.
Salida: assets/interfaz/cuadro_texto.png (1840x190, transparente fuera del cuadro).
"""
import os
from PIL import Image, ImageDraw

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
ANCHO, ALTO, PIXEL = 1840, 190, 4

BORDE = (74, 52, 34)        # marrón oscuro
MARCO = (190, 150, 100)     # marco intermedio (tono cuero)
INTERIOR = (246, 236, 212)  # sepia claro

w, h = ANCHO // PIXEL, ALTO // PIXEL
img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rounded_rectangle((0, 0, w - 1, h - 1), radius=6, fill=BORDE)        # borde exterior
d.rounded_rectangle((1, 1, w - 2, h - 2), radius=5, fill=MARCO)        # marco
d.rounded_rectangle((3, 3, w - 4, h - 4), radius=4, fill=BORDE)        # línea interior
d.rounded_rectangle((4, 4, w - 5, h - 5), radius=3, fill=INTERIOR)     # zona de texto

os.makedirs(f"{A}/interfaz", exist_ok=True)
img.resize((ANCHO, ALTO), Image.NEAREST).save(f"{A}/interfaz/cuadro_texto.png")
print("ok")
