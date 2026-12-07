"""Interfaz Pygame del juego (en construcción).

Paso actual: ventana 1920x1080 con el fondo y Ramón en sus 3 poses de espera.
Teclas: 1, 2, 3 = cambiar pose de espera · ESC = salir.

Los valores de posición vienen de la sesión gráfica (CLAUDE.md, "Parte gráfica"):
están medidos sobre el fondo original de 1672x941 y aquí se escalan a la pantalla.
"""
import os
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

    pose = 1
    seguir = True
    while seguir:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                seguir = False
            elif e.type == pygame.KEYDOWN and e.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                pose = {pygame.K_1: 1, pygame.K_2: 2, pygame.K_3: 3}[e.key]

        # Orden de dibujo: fondo -> Ramón
        pantalla.blit(fondo, (0, 0))
        pantalla.blit(espera[pose], (round(X_RAMON * ESC), round(Y_ESPERA[pose] * ESC)))

        pygame.display.flip()
        reloj.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
