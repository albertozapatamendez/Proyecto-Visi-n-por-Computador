"""Interfaz Pygame del juego (en construcción).

Paso actual: partida completa con teclado (la visión llegará después).
- Pantalla inicial: Ramón en la pose de espera 1 + "Pulsa ESPACIO para jugar".
- Cada turno: Ramón empieza en una pose de espera al azar (1, 2 o 3) durante ESPERA_MS
  y después saca la carta y hace el gesto (pose de acción: gesto + carta + dedos).
  Mientras espera, las teclas del jugador no cuentan.
- El jugador responde, en cualquier orden:
    elemento: 1 Volcán · 2 Marea · 3 Vendaval · 4 Rayo · 5 Hongo
    acción:   A Atacar · D Defender · C Curarse · H Huir · G Cargar
- Con las dos partes elegidas se resuelve el turno (reglas de juego.py).
- ESPACIO = siguiente turno · R = nueva partida (al acabar) · ESC = salir.

Los valores de posición vienen de la sesión gráfica (CLAUDE.md, "Parte gráfica"):
están medidos sobre el fondo original de 1672x941 y aquí se escalan a la pantalla.
"""
import os
import random
import pygame

import juego  # reglas: ELEMENTOS, ACCIONES, resolver, multiplicador, turno_maquina...

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
A = os.path.join(RAIZ, "parte_grafica", "assets")

ANCHO, ALTO = 1920, 1080
ESC = ANCHO / 1672                      # fondo original 1672x941 -> pantalla 1920x1080

# Ramón sobre el fondo original (sin escalar a pantalla)
TAM_RAMON = (592, 813)
X_RAMON = 540
Y_ESPERA = {1: -26, 2: -23, 3: -26}
ARCHIVO_ESPERA = {1: "ramon_sentado_limpio", 2: "ramon_sentado2_limpio", 3: "ramon_sentado3_limpio"}
Y_ACCION = {"Atacar": -20, "Defender": -19, "Curarse": -17, "Huir": -14, "Cargar": -5}

# Teclas del jugador (provisionales hasta tener la visión)
TECLAS_ELEMENTO = {pygame.K_1: "Volcán", pygame.K_2: "Marea", pygame.K_3: "Vendaval",
                   pygame.K_4: "Rayo", pygame.K_5: "Hongo"}
TECLAS_ACCION = {pygame.K_a: "Atacar", pygame.K_d: "Defender", pygame.K_c: "Curarse",
                 pygame.K_h: "Huir", pygame.K_g: "Cargar"}

ESPERA_MS = 2000   # tiempo que Ramón pasa en espera al empezar cada turno

BLANCO, VERDE, ROJO, AMARILLO = (255, 255, 255), (120, 230, 120), (240, 100, 100), (250, 220, 120)


def archivo(nombre):
    """'Volcán' -> 'volcan' (nombre usado en los archivos de imagen)."""
    return nombre.lower().replace("á", "a")


def cargar(ruta, tam):
    """Carga un PNG y lo escala al tamaño de pantalla."""
    img = pygame.image.load(ruta).convert_alpha()
    return pygame.transform.smoothscale(img, tam)


def texto(pantalla, fuente, msg, pos, color=BLANCO):
    """Texto con sombra para que se lea sobre el fondo."""
    pantalla.blit(fuente.render(msg, True, (0, 0, 0)), (pos[0] + 2, pos[1] + 2))
    pantalla.blit(fuente.render(msg, True, color), pos)


class Partida:
    def __init__(self):
        self.vidas, self.puntos, self.racha = juego.VIDAS_INICIALES, 0, 0
        self.maquina = None
        self.nuevo_turno()

    def nuevo_turno(self):
        self.maquina = juego.turno_maquina(self.maquina)   # (elemento, acción), sin repetir la anterior
        self.pose_espera = random.choice(list(Y_ESPERA))   # pose con la que empieza el turno
        self.inicio = pygame.time.get_ticks()              # para saber cuándo saca la carta
        self.elemento = self.accion = None                 # respuesta del jugador
        self.resultado = None                              # se rellena al resolver

    @property
    def esperando(self):
        """True durante los primeros ESPERA_MS del turno (Ramón aún no ha jugado)."""
        return pygame.time.get_ticks() - self.inicio < ESPERA_MS

    def elegir(self, elemento=None, accion=None):
        if self.resultado or self.esperando:
            return
        self.elemento = elemento or self.elemento
        self.accion = accion or self.accion
        if self.elemento and self.accion:
            self.resolver()

    def resolver(self):
        pts, perdidas, perfecto = juego.resolver((self.elemento, self.accion), self.maquina)
        mult = juego.multiplicador(self.racha)     # efecto retrasado 1 turno (ver juego.py)
        self.racha = self.racha + 1 if perfecto else 0
        ganados = pts * mult
        self.puntos += ganados
        self.vidas -= perdidas
        self.resultado = {
            "ok_elem": self.elemento in juego.ELEMENTOS[self.maquina[0]],
            "ok_acc": self.accion in juego.ACCIONES[self.maquina[1]],
            "ganados": ganados, "mult": mult, "perdidas": perdidas,
        }

    @property
    def terminada(self):
        return self.vidas <= 0


def main():
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO, ALTO), pygame.SCALED)  # se reescala si no cabe
    pygame.display.set_caption("Elementos y Acciones")
    reloj = pygame.time.Clock()

    fondo = cargar(f"{A}/fondo/fondo_prueba3.png", (ANCHO, round(941 * ESC)))
    tam = (round(TAM_RAMON[0] * ESC), round(TAM_RAMON[1] * ESC))
    espera = {n: cargar(f"{A}/personaje/espera/{f}.png", tam) for n, f in ARCHIVO_ESPERA.items()}
    gestos = {g: cargar(f"{A}/personaje/accion/ramon_gesto_{archivo(g)}_limpio.png", tam) for g in Y_ACCION}
    cartas = {c: cargar(f"{A}/capas/capa_carta_{archivo(c)}.png", tam) for c in juego.ELEMENTOS}
    dedos = cargar(f"{A}/capas/capa_dedos.png", tam)
    f_grande, f_normal = pygame.font.SysFont(None, 64), pygame.font.SysFont(None, 44)

    partida = None      # None = pantalla inicial
    seguir = True
    while seguir:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                seguir = False
            elif e.type != pygame.KEYDOWN:
                continue
            elif partida is None:
                if e.key == pygame.K_SPACE:
                    partida = Partida()
            elif partida.terminada:
                if e.key == pygame.K_r:
                    partida = Partida()
            elif e.key in TECLAS_ELEMENTO:
                partida.elegir(elemento=TECLAS_ELEMENTO[e.key])
            elif e.key in TECLAS_ACCION:
                partida.elegir(accion=TECLAS_ACCION[e.key])
            elif e.key == pygame.K_SPACE and partida.resultado:
                partida.nuevo_turno()

        # --- Dibujo: fondo -> Ramón -> textos ---
        pantalla.blit(fondo, (0, 0))
        x = round(X_RAMON * ESC)
        if partida is None:                                   # pantalla inicial
            pantalla.blit(espera[1], (x, round(Y_ESPERA[1] * ESC)))
            texto(pantalla, f_grande, "Pulsa ESPACIO para jugar", (660, 960), AMARILLO)
            pygame.display.flip()
            reloj.tick(60)
            continue
        if partida.terminada:
            pantalla.blit(espera[1], (x, round(Y_ESPERA[1] * ESC)))
        elif partida.esperando:
            p = partida.pose_espera
            pantalla.blit(espera[p], (x, round(Y_ESPERA[p] * ESC)))
        else:
            elem_m, acc_m = partida.maquina
            y = round(Y_ACCION[acc_m] * ESC)
            for capa in (gestos[acc_m], cartas[elem_m], dedos):   # gesto -> carta -> dedos
                pantalla.blit(capa, (x, y))

        # Marcador (provisional, el paso 6 lo hará bonito)
        texto(pantalla, f_normal, f"Vidas: {partida.vidas}   Puntos: {partida.puntos:g}   "
              f"Racha: {partida.racha} (x{juego.multiplicador(partida.racha):g})", (40, 30))

        if partida.terminada:
            texto(pantalla, f_grande, f"Fin de la partida - Puntos: {partida.puntos:g}", (560, 940), AMARILLO)
            texto(pantalla, f_normal, "R = nueva partida   ESC = salir", (720, 1010))
        elif partida.esperando:
            texto(pantalla, f_grande, "Ramón está pensando...", (40, 930))
        else:
            texto(pantalla, f_normal, f"Ramón juega: {elem_m} + {acc_m}", (40, 80), AMARILLO)
            r = partida.resultado
            elem = partida.elemento or "?"
            acc = partida.accion or "?"
            if r is None:
                texto(pantalla, f_grande, f"Tu jugada: {elem} + {acc}", (40, 930))
                texto(pantalla, f_normal, "Elemento: 1 Volcán  2 Marea  3 Vendaval  4 Rayo  5 Hongo     "
                      "Acción: A Atacar  D Defender  C Curarse  H Huir  G Cargar", (40, 1010))
            else:
                texto(pantalla, f_grande, f"Tu jugada: ", (40, 930))
                x0 = 40 + f_grande.size("Tu jugada: ")[0]
                texto(pantalla, f_grande, elem, (x0, 930), VERDE if r["ok_elem"] else ROJO)
                x0 += f_grande.size(elem + " + ")[0]
                texto(pantalla, f_grande, "+", (x0 - f_grande.size("+ ")[0], 930))
                texto(pantalla, f_grande, acc, (x0, 930), VERDE if r["ok_acc"] else ROJO)
                res = f"+{r['ganados']:g} puntos (x{r['mult']:g})" if r["ganados"] else f"-{r['perdidas']} vida(s)"
                texto(pantalla, f_normal, f"{res}      ESPACIO = siguiente turno", (40, 1010))

        pygame.display.flip()
        reloj.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
