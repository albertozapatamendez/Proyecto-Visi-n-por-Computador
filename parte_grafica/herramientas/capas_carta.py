"""Genera las capas de la pose de acción (lienzo 1070x1470, alineadas con ramon_gesto_*_limpio.png).

Orden de dibujo en el juego:  ramon_gesto_<accion>_limpio.png  ->  capa_carta_<elemento>.png  ->  capa_dedos.png
"""
import os
import numpy as np
from PIL import Image

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
SALIDA = os.path.join(A, "capas")

# Ajustes fijados con Alberto: carta recta, pixelado x3
ALTO, CX, BASE_Y, PIXEL = 330, 250, 775, 3
ZONA_DEDOS = (150, 725, 350, 875)  # x0, y0, x1, y1


def mascara_dedos(pose):
    """Píxeles de piel de los dedos de la mano de la carta."""
    hsv = np.asarray(pose.convert("RGB").convert("HSV")).astype(int)
    a = np.asarray(pose)[..., 3]
    piel = (a > 0) & (hsv[..., 1] > 50) & (hsv[..., 2] > 90) & ((hsv[..., 0] < 30) | (hsv[..., 0] > 245))
    x0, y0, x1, y1 = ZONA_DEDOS
    zona = np.zeros_like(piel); zona[y0:y1, x0:x1] = True
    return Image.fromarray(((piel & zona) * 255).astype(np.uint8))


os.makedirs(SALIDA, exist_ok=True)
pose = Image.open(f"{A}/personaje/accion/ramon_gesto_defender_limpio.png")
dedos = pose.copy(); dedos.putalpha(mascara_dedos(pose))
dedos.save(f"{SALIDA}/capa_dedos.png")

for nombre in ["volcan", "marea", "vendaval", "rayo", "hongo"]:
    c = Image.open(f"{A}/cartas/carta_{nombre}_limpio.png")
    c = c.crop(c.getbbox())
    w = int(c.width * ALTO / c.height)
    c = c.resize((w // PIXEL, ALTO // PIXEL), Image.LANCZOS).resize((w, ALTO), Image.NEAREST)
    capa = Image.new("RGBA", pose.size, (0, 0, 0, 0))
    capa.alpha_composite(c, (CX - w // 2, BASE_Y - ALTO))
    capa.save(f"{SALIDA}/capa_carta_{nombre}.png")
print("capas generadas en", SALIDA)
