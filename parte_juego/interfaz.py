"""Interfaz Pygame del juego (en construcción).

Paso actual: fondo + Ramón en espera (3 poses) o en acción (gesto + carta + dedos).
Teclas: 1, 2, 3 = pose de espera · ESPACIO = Ramón juega gesto y carta al azar · ESC = salir.

Los valores de posición vienen de la sesión gráfica (CLAUDE.md, "Parte gráfica"):
están medidos sobre el fondo original de 1672x941 y aquí se escalan a la pantalla.
"""
import os
import random
import pygame

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
A = os.path.join(RAIZ, "parte_grafica", "assets")

ANCHO, ALTO = 1920, 1080
ESC = ANCHO / 1672                      # fondo original 1672x941 -> pantalla 1920x1080

# Ramón sobre el fondo original (sin escalar a pantalla)
TAM_RAMON = (592, 813)
X_RAMON = 540
Y_ESPERA = {1: -26, 2: -23, 3: -26}
ARCHIVO_ESPERA = {1: "ramon_sentado_limpio", 2: "ramon_sentado2_limpio", 3: "ramon_sentado3_limpio"}
Y_ACCION = {"atacar": -20, "defender": -19, "curarse": -17, "huir": -14, "cargar": -5}
CARTAS = ["volcan", "marea", "vendaval", "rayo", "hongo"]


def cargar(ruta, tam):
    """Carga un PNG y lo escala al tamaño de pantalla."""
    img = pygame.image.load(ruta).convert_alpha()
    return pygame.transform.smoothscale(img, tam)


def main():
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO, ALTO), pygame.SCALED)  # se reescala si no cabe
    pygame.display.set_caption("Elementos y Acciones")
    reloj = pygame.time.Clock()

    fondo = cargar(f"{A}/fondo/fondo_prueba3.png", (ANCHO, round(941 * ESC)))
    tam = (round(TAM_RAMON[0] * ESC), round(TAM_RAMON[1] * ESC))
    espera = {n: cargar(f"{A}/personaje/espera/{f}.png", tam) for n, f in ARCHIVO_ESPERA.items()}
    gestos = {g: cargar(f"{A}/personaje/accion/ramon_gesto_{g}_limpio.png", tam) for g in Y_ACCION}
    cartas = {c: cargar(f"{A}/capas/capa_carta_{c}.png", tam) for c in CARTAS}
    dedos = cargar(f"{A}/capas/capa_dedos.png", tam)
    fuente = pygame.font.SysFont(None, 48)

    pose = 1            # pose de espera
    jugada = None       # (gesto, carta) si Ramón está en acción; None si está esperando
    seguir = True
    while seguir:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                seguir = False
            elif e.type == pygame.KEYDOWN and e.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                pose = {pygame.K_1: 1, pygame.K_2: 2, pygame.K_3: 3}[e.key]
                jugada = None
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
                jugada = (random.choice(list(Y_ACCION)), random.choice(CARTAS))

        # Orden de dibujo: fondo -> Ramón
        pantalla.blit(fondo, (0, 0))
        x = round(X_RAMON * ESC)
        if jugada is None:
            pantalla.blit(espera[pose], (x, round(Y_ESPERA[pose] * ESC)))
        else:
            gesto, carta = jugada
            y = round(Y_ACCION[gesto] * ESC)
            for capa in (gestos[gesto], cartas[carta], dedos):   # gesto -> carta -> dedos
                pantalla.blit(capa, (x, y))
            pantalla.blit(fuente.render(f"{gesto} + {carta}", True, (255, 255, 255)), (40, 40))

        pygame.display.flip()
        reloj.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
