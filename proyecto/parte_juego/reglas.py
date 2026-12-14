"""Elementos y Acciones - reglas del juego (las usa juego.py).
También se puede jugar por terminal: python parte_juego/reglas.py"""
import random

# Counters validos: lo que la maquina juega -> respuestas que lo vencen
ELEMENTOS = {
    "Volcán": ["Marea", "Vendaval"],
    "Marea": ["Hongo", "Rayo"],
    "Vendaval": ["Marea", "Rayo"],
    "Rayo": ["Volcán", "Hongo"],
    "Hongo": ["Volcán", "Vendaval"],
}
ACCIONES = {
    "Atacar": ["Defender", "Huir"],
    "Defender": ["Curarse", "Cargar"],
    "Curarse": ["Atacar", "Cargar"],
    "Huir": ["Defender", "Curarse"],
    "Cargar": ["Atacar", "Huir"],
}

# Teclas (cada pregunta tiene su propio conjunto, asi que 'h' puede repetirse)
TECLAS_ELEMENTO = {"v": "Volcán", "m": "Marea", "e": "Vendaval", "r": "Rayo", "h": "Hongo"}
TECLAS_ACCION = {"a": "Atacar", "d": "Defender", "c": "Curarse", "h": "Huir", "g": "Cargar"}

VIDAS_INICIALES = 6
PUNTOS_ACIERTO = 10  # solo se puntúa si aciertas las dos partes


def turno_maquina(anterior):
    """Elige elemento y accion al azar, sin repetir la combinacion anterior."""
    while True:
        jugada = (random.choice(list(ELEMENTOS)), random.choice(list(ACCIONES)))
        if jugada != anterior:
            return jugada


def pedir(texto, teclas):
    opciones = ", ".join(f"{k}={v}" for k, v in teclas.items())
    while True:
        t = input(f"{texto} ({opciones}): ").strip().lower()
        if t in teclas:
            return teclas[t]
        print("Tecla no válida.")


def resolver(jugador, maquina):
    """Devuelve (puntos, vidas_perdidas, perfecto)."""
    ok_elem = jugador[0] in ELEMENTOS[maquina[0]]
    ok_acc = jugador[1] in ACCIONES[maquina[1]]
    if ok_elem and ok_acc:
        return PUNTOS_ACIERTO, 0, True
    if ok_elem or ok_acc:
        return 0, 1, False
    return 0, 2, False


def multiplicador(racha):
    """x1 por defecto; +0.5 cada 3 aciertos seguidos (3->1.5, 6->2, 9->2.5...)."""
    return 1 + 0.5 * (racha // 3)


def main():
    vidas, puntos, racha = VIDAS_INICIALES, 0, 0
    anterior = None
    print("=== Elementos y Acciones ===")
    while vidas > 0:
        maquina = turno_maquina(anterior)
        anterior = maquina
        print(f"\nVidas: {vidas}  Puntos: {puntos}  Racha: {racha}")
        print(f"La máquina juega: {maquina[0]} + {maquina[1]}")
        jugador = (pedir("Tu elemento", TECLAS_ELEMENTO), pedir("Tu acción", TECLAS_ACCION))
        pts, perdidas, perfecto = resolver(jugador, maquina)
        mult = multiplicador(racha)  # usa la racha de turnos anteriores (efecto retrasado 1 turno)
        racha = racha + 1 if perfecto else 0
        ganados = pts * mult
        puntos += ganados
        vidas -= perdidas
        print(f"Tú: {jugador[0]} + {jugador[1]} -> +{ganados:g} puntos (x{mult:g}), -{perdidas} vidas")
    print(f"\nFin de la partida. Puntuación final: {puntos}")


if __name__ == "__main__":
    main()
