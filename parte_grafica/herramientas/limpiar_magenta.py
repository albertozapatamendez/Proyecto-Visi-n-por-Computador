"""Alinea los gestos con la maestra (defender) y quita el fondo magenta de gestos y cartas."""
import numpy as np, cv2, os

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
P, C = f"{A}/personaje", f"{A}/cartas"


def alinear(base, img):
    """Busca escala + traslación que mejor encajan img sobre base (zona cabeza/torso/mano carta)."""
    b = cv2.cvtColor(base, cv2.COLOR_BGR2GRAY).astype(np.float32)
    m = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    roi = (slice(300, 1000), slice(100, 800))
    h, w = b.shape
    best = None
    for s in np.arange(0.97, 1.031, 0.005):
        M = cv2.getRotationMatrix2D((w / 2, h / 2), 0, s)
        wm = cv2.warpAffine(m, M, (w, h))
        (dx, dy), _ = cv2.phaseCorrelate(b[roi], wm[roi])
        for sg in (1, -1):
            M3 = M.copy(); M3[0, 2] += sg * dx; M3[1, 2] += sg * dy
            e = np.abs(cv2.warpAffine(m, M3, (w, h))[roi] - b[roi]).mean()
            if best is None or e < best[0]:
                best = (e, M3)
    # rellenar lo que queda fuera con magenta para que luego se quite
    return cv2.warpAffine(img, best[1], (w, h), flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 0, 255)), best[0]


def quitar_magenta(img):
    f = img.astype(np.float32)
    B, G, R = f[..., 0], f[..., 1], f[..., 2]
    # "cuánto es magenta": R y B altos, G bajo
    mag = np.minimum(R, B) - G
    fondo = (mag > 150).astype(np.uint8)
    # (incluye huecos cerrados, p. ej. entre los dedos; el dibujo no tiene magenta puro)
    # franja de borde de 2 px: alpha suave y quitar el tinte magenta
    dil = cv2.dilate(fondo, np.ones((5, 5), np.uint8))
    franja = (dil == 1) & (fondo == 0)
    alpha = np.where(fondo == 1, 0, 255).astype(np.float32)
    a_fr = np.clip(1 - (mag - 40) / 110, 0, 1) * 255
    alpha[franja] = np.minimum(alpha[franja], a_fr[franja])
    out = f.copy()
    exceso = np.clip(np.minimum(R, B) - G, 0, None)
    out[..., 0][franja] -= exceso[franja] * 0.6
    out[..., 2][franja] -= exceso[franja] * 0.6
    out = np.clip(out, 0, 255).astype(np.uint8)
    return np.dstack([out, alpha.astype(np.uint8)])


base = cv2.imread(f"{P}/originales/ramon_gesto_defender.png")
for g in ["defender", "atacar", "cargar", "curarse", "huir"]:
    img = cv2.imread(f"{P}/originales/ramon_gesto_{g}.png")
    if g != "defender":
        img, e = alinear(base, img)
        print(g, "error tras alinear", round(e, 1))
    cv2.imwrite(f"{P}/accion/ramon_gesto_{g}_limpio.png", quitar_magenta(img))

for nombre, f in [("rayo", "carta_rayo_pixel"), ("vendaval", "carta_vendaval_pixel"),
                  ("volcan", "carta_volcan_pixel"), ("hongo", "hongo_carta_pixel"),
                  ("marea", "marea_carta_pixel")]:
    img = cv2.imread(f"{C}/originales/{f}.png")
    cv2.imwrite(f"{C}/carta_{nombre}_limpio.png", quitar_magenta(img))
print("ok")
