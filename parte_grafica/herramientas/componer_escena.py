"""Monta la escena del juego (fondo + Ramón) con los valores fijados en la sesión 3.

Sirve de referencia para programar el juego en Pygame y genera vistas previas en parte_grafica/previews/.
Orden de dibujo: fondo -> Ramón (pose de espera, o gesto + capa de carta + capa de dedos).
"""
import os
from PIL import Image

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
A = os.path.join(RAIZ, "assets")

FONDO = f"{A}/fondo/fondo_prueba3.png"   # 1672x941, la mesa ya está dibujada (borde en la fila 748)
TAM_RAMON = (592, 813)                    # lienzo 1070x1470 escalado x0.553
X_RAMON = 540                             # centrado en el fondo

# y (esquina superior del lienzo de Ramón ya escalado) por pose: ajustada a ojo con Alberto
Y_ESPERA = {1: -26, 2: -23, 3: -26}
Y_ACCION = {"atacar": -20, "defender": -19, "curarse": -17, "huir": -14, "cargar": -5}
ESPERA = {1: "ramon_sentado_limpio", 2: "ramon_sentado2_limpio", 3: "ramon_sentado3_limpio"}


def ramon_accion(gesto, carta):
    """Gesto + carta + dedos, en el lienzo 1070x1470 (sin escalar)."""
    im = Image.open(f"{A}/personaje/accion/ramon_gesto_{gesto}_limpio.png").copy()
    im.alpha_composite(Image.open(f"{A}/capas/capa_carta_{carta}.png"))
    im.alpha_composite(Image.open(f"{A}/capas/capa_dedos.png"))
    return im


def escena(ramon, y):
    out = Image.open(FONDO).convert("RGBA")
    out.alpha_composite(ramon.resize(TAM_RAMON, Image.LANCZOS), (X_RAMON, y))
    return out


if __name__ == "__main__":
    salida = os.path.join(RAIZ, "previews")
    os.makedirs(salida, exist_ok=True)
    for n, f in ESPERA.items():
        escena(Image.open(f"{A}/personaje/espera/{f}.png"), Y_ESPERA[n]).convert("RGB").save(f"{salida}/espera_{n}.png")
    for g, c in [("atacar", "volcan"), ("defender", "marea"), ("curarse", "vendaval"), ("huir", "rayo"), ("cargar", "hongo")]:
        escena(ramon_accion(g, c), Y_ACCION[g]).convert("RGB").save(f"{salida}/accion_{g}_{c}.png")
    print("vistas previas en", salida)
