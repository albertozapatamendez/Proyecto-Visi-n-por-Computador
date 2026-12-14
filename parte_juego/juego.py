"""Elementos y Acciones: el juego (Pygame). Ejecutar: python parte_juego/juego.py

Partida completa: carta y gesto por webcam (parte_vision/cartas y parte_vision/gestos) o teclado (modo prueba).
- Pantalla inicial: Ramón en la pose de espera 1 + "Pulsa ESPACIO para jugar".
- Cada turno: Ramón empieza en una pose de espera al azar (1, 2 o 3) durante un tiempo al azar (ESPERA_MS)
  y después saca la carta y hace el gesto (pose de acción: gesto + carta + dedos).
  Mientras espera, las teclas del jugador no cuentan.
- El jugador responde, en cualquier orden:
    elemento: 1 Volcán · 2 Marea · 3 Vendaval · 4 Rayo · 5 Hongo
    acción:   A Atacar · D Defender · C Curarse · H Huir · G Cargar
- Con las dos partes elegidas se resuelve el turno (reglas de reglas.py).
- ESPACIO = siguiente turno · R = nueva partida (al acabar) · F11 = pantalla completa/ventana · F1 = mostrar/ocultar ayuda de teclas · ESC = salir.

Los valores de posición vienen de la sesión gráfica (CLAUDE.md, "Parte gráfica"):
están medidos sobre el fondo original de 1672x941 y aquí se escalan a la pantalla.
"""
import math
import os
import random
import sys
import cv2 as cv
import numpy as np
import pygame

import reglas  # reglas: ELEMENTOS, ACCIONES, resolver, multiplicador, turno_maquina...

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
A = os.path.join(RAIZ, "parte_grafica", "assets")

# Visión: detector de gestos por webcam (parte_vision/gestos/gestos.py)
sys.path.insert(0, os.path.join(RAIZ, "parte_vision", "gestos"))
sys.path.insert(0, os.path.join(RAIZ, "parte_vision", "cartas"))
from gestos import DetectorGestos
from detector_cartas import DetectorCartas   # cartas por SIFT (parte_vision/cartas/)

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

# Animaciones (por código, sin frames nuevos)
SALTO = [(220, 24), (120, 6)]   # saltito al sacar la carta: (duración ms, altura px) = salto + rebote pequeño
LETRAS_POR_SEG = 40             # velocidad del texto tipo máquina de escribir
MENEO = [(-2, 45), (2, 45), (-1, 45), (1, 45)]   # al entrar en pose de espera: (px en x, ms); [] = sin meneo
SACUDIDA = [(-8, 50), (8, 50), (-6, 50), (6, 50), (-3, 50), (3, 50)]   # corazones al perder vida: (px en x, ms)


# Marcador (puntos y racha) estilo recreativa
F_DIALOGO, F_NUMEROS, F_ETIQUETAS = "Pokemon Classic.ttf", "PressStart2P-Regular.ttf", "Silkscreen-Regular.ttf"
DORADO = (255, 200, 40)
CONTAR_MS = 500            # los puntos suben poco a poco hasta el valor nuevo en este tiempo
POP = (250, 0.35)          # al ganar puntos el número crece: (duración ms, cuánto crece: 0.35 = +35 %)
LATIDO = (300, 0.4)        # al subir el multiplicador: (duración ms, cuánto crece)

AYUDA_VISIBLE = False      # ayuda de teclas al arrancar (F1 la muestra/oculta)
ESPERA_MS = (1500, 3500)   # Ramón espera entre 1.5 y 3.5 s al empezar cada turno
PAUSA_JUGADA = 1000        # ms que se queda "Has jugado X + Y." (ya escrito) antes de la frase de Ramón

# Frases de Ramón tras resolver el turno, según las vidas que pierde el jugador (0, 1 o 2)
FRASES = {
    0: ["Vaya vaya...", "Sabes jugar...", "No dejaré que nadie me gane a este juego...",
        "¿¿Dónde has aprendido a jugar??", "Buena elección..."],
    1: ["Sigue intentándolo...", "Jamás me ganarás", "Has fallado una...", "Casi... fallaste 1",
        "Te ha faltado la mitad..."],
    2: ["Has fallado ambas jugadas... noob","Estabas para no venir", "Has fallado las 2...", "Fallas todo...", "No has acertado ni una...",
        "¿Sabes jugar?"],
}

BLANCO, VERDE, ROJO, AMARILLO = (255, 255, 255), (120, 230, 120), (240, 100, 100), (250, 220, 120)


def archivo(nombre):
    """'Volcán' -> 'volcan' (nombre usado en los archivos de imagen)."""
    return nombre.lower().replace("á", "a")


def cargar(ruta, tam):
    """Carga un PNG y lo escala al tamaño de pantalla."""
    img = pygame.image.load(ruta).convert_alpha()
    return pygame.transform.smoothscale(img, tam)


TEXTO_CUADRO = (60, 40, 25)   # marrón oscuro para escribir dentro del cuadro sepia
CUADRO_POS = (40, 875)        # cuadro de diálogo (assets/interfaz/cuadro_texto.png, 1840x190)


def fuente(tam, nombre=F_DIALOGO):
    """Fuente de assets/fuentes/ por nombre de archivo; si no está, la de Pygame por defecto."""
    ruta = os.path.join(A, "fuentes", nombre)
    if os.path.isfile(ruta):
        return pygame.font.Font(ruta, tam)
    return pygame.font.SysFont(None, round(tam * 1.4))


def desplazamiento_salto(ms):
    """Cuánto sube Ramón (px, negativo = arriba) ms milisegundos después de sacar la carta."""
    for dur, alto in SALTO:
        if ms < dur:
            u = ms / dur
            return -round(alto * 4 * u * (1 - u))   # parábola: sube y baja
        ms -= dur
    return 0


def desplazamiento_meneo(ms, pasos=MENEO):
    """Pequeño movimiento izquierda-derecha (px en x) ms milisegundos después de cambiar de pose de espera."""
    for dx, dur in pasos:
        if ms < dur:
            return dx
        ms -= dur
    return 0


_texto_actual = {"lineas": None, "inicio": 0}


def dialogo(pantalla, cuadro, f, lineas, flecha=False):
    """Cuadro de diálogo inferior estilo Pokémon con 1-2 líneas de texto.
    Las letras aparecen una a una (máquina de escribir); flecha = 'pulsa para seguir' al terminar."""
    ahora = pygame.time.get_ticks()
    if lineas != _texto_actual["lineas"]:                         # texto nuevo: empezar a escribir
        _texto_actual.update(lineas=lineas, inicio=ahora)
    visibles = int((ahora - _texto_actual["inicio"]) * LETRAS_POR_SEG / 1000)
    x, y = CUADRO_POS
    pantalla.blit(cuadro, (x, y))
    for i, l in enumerate(lineas[:2]):
        parte = l[:max(0, visibles)]
        visibles -= len(l)
        if parte:
            pantalla.blit(f.render(parte, True, TEXTO_CUADRO), (x + 55, y + 40 + i * 62))
    completo = visibles >= 0
    if flecha and completo and (ahora // 400) % 2:               # flecha parpadeando abajo a la derecha
        fx, fy = x + cuadro.get_width() - 70, y + cuadro.get_height() - 55
        pygame.draw.polygon(pantalla, TEXTO_CUADRO, [(fx, fy), (fx + 24, fy), (fx + 12, fy + 16)])


def texto(pantalla, fuente, msg, pos, color=BLANCO):
    """Texto con sombra para que se lea sobre el fondo."""
    pantalla.blit(fuente.render(msg, True, (0, 0, 0)), (pos[0] + 2, pos[1] + 2))
    pantalla.blit(fuente.render(msg, True, color), pos)


def texto_borde(f, msg, color, grosor=3):
    """Texto pixel (sin suavizado) con contorno negro alrededor, estilo recreativa."""
    base, negro = f.render(msg, False, color), f.render(msg, False, (0, 0, 0))
    sup = pygame.Surface((base.get_width() + 2 * grosor, base.get_height() + 2 * grosor), pygame.SRCALPHA)
    for dx in (-grosor, 0, grosor):
        for dy in (-grosor, 0, grosor):
            sup.blit(negro, (grosor + dx, grosor + dy))
    sup.blit(base, (grosor, grosor))
    return sup


def crecer(ms, efecto):
    """Escala de un 'pop': 1 -> 1+extra -> 1 en 'dur' ms (ms = tiempo desde que empezó)."""
    dur, extra = efecto
    return 1 + extra * math.sin(math.pi * ms / dur) if 0 <= ms < dur else 1


def poner(pantalla, sup, pos, escala=1):
    """Dibuja sup con su esquina izquierda-centro en pos, escalado sin suavizar (para que siga pixelado)."""
    if escala != 1:
        sup = pygame.transform.scale(sup, (round(sup.get_width() * escala), round(sup.get_height() * escala)))
    pantalla.blit(sup, (pos[0], pos[1] - sup.get_height() // 2))
    return sup.get_width()


CAM_TAM = (400, 300)                       # ventanita de la webcam (arriba a la derecha)
CAM_POS = (ANCHO - 40 - CAM_TAM[0], 25)


def dibujar_camara(pantalla, img, barras, f):
    """Ventanita de la webcam + una barra de 'detectando...' por cada parte (carta y gesto).
    barras = [(nombre, progreso 0-1, estado), ...]; cada barra se rellena al mantener ~1 s."""
    x, y = CAM_POS
    if img is not None:
        sup = pygame.image.frombuffer(img.tobytes(), (img.shape[1], img.shape[0]), "RGB")
        pantalla.blit(pygame.transform.smoothscale(sup, CAM_TAM), (x, y))
    pygame.draw.rect(pantalla, BLANCO, (x - 3, y - 3, CAM_TAM[0] + 6, CAM_TAM[1] + 6), 3)
    for i, (nombre, progreso, estado) in enumerate(barras):
        yb = y + CAM_TAM[1] + 14 + i * 66
        pygame.draw.rect(pantalla, BLANCO, (x, yb, CAM_TAM[0], 22), 3)
        pygame.draw.rect(pantalla, VERDE if progreso >= 1 else DORADO, (x + 3, yb + 3, round((CAM_TAM[0] - 6) * progreso), 16))
        texto(pantalla, f, f"{nombre}: {estado}", (x, yb + 30))


class Marcador:
    """Puntos que suben poco a poco con 'pop' y multiplicador dorado con latido al subir."""

    def __init__(self):
        self.desde = self.objetivo = 0
        self.t_puntos = self.t_mult = -10 ** 6
        self.mult = 1

    def dibujar(self, pantalla, partida, f_num, f_etq):
        ahora = pygame.time.get_ticks()
        if partida.puntos != self.objetivo:                      # puntos nuevos: empezar a contar
            self.desde, self.objetivo, self.t_puntos = self.mostrados(ahora), partida.puntos, ahora
        mult = reglas.multiplicador(partida.racha)
        if mult > self.mult:                                     # sube el multiplicador: latido
            self.t_mult = ahora
        self.mult = mult

        # PUNTOS
        poner(pantalla, texto_borde(f_etq, "PUNTOS", BLANCO), (40, 112))
        poner(pantalla, texto_borde(f_num, f"{round(self.mostrados(ahora)):06d}", BLANCO),
              (40, 150), crecer(ahora - self.t_puntos, POP))
        # RACHA (+ multiplicador si lo hay)
        poner(pantalla, texto_borde(f_etq, "RACHA", BLANCO), (330, 112))
        ancho = poner(pantalla, texto_borde(f_num, str(partida.racha), BLANCO), (330, 150))
        if mult > 1:
            poner(pantalla, texto_borde(f_num, f"x{mult:g}", DORADO), (330 + ancho + 20, 150),
                  crecer(ahora - self.t_mult, LATIDO))

    def mostrados(self, ahora):
        u = min(1, (ahora - self.t_puntos) / CONTAR_MS)
        return self.desde + (self.objetivo - self.desde) * u


class Partida:
    def __init__(self):
        self.vidas, self.puntos, self.racha = reglas.VIDAS_INICIALES, 0, 0
        self.maquina = None
        self.nuevo_turno()

    def nuevo_turno(self):
        self.maquina = reglas.turno_maquina(self.maquina)   # (elemento, acción), sin repetir la anterior
        self.pose_espera = random.choice(list(Y_ESPERA))   # pose con la que empieza el turno
        self.inicio = pygame.time.get_ticks()              # para saber cuándo saca la carta
        self.espera_ms = random.randint(*ESPERA_MS)        # cuánto tarda en sacarla este turno
        self.elemento = self.accion = None                 # respuesta del jugador
        self.resultado = None                              # se rellena al resolver

    @property
    def esperando(self):
        """True durante los primeros ESPERA_MS del turno (Ramón aún no ha jugado)."""
        return pygame.time.get_ticks() - self.inicio < self.espera_ms

    def elegir(self, elemento=None, accion=None):
        if self.resultado or self.esperando:
            return
        self.elemento = elemento or self.elemento
        self.accion = accion or self.accion
        if self.elemento and self.accion:
            self.resolver()

    def resolver(self):
        pts, perdidas, perfecto = reglas.resolver((self.elemento, self.accion), self.maquina)
        mult = reglas.multiplicador(self.racha)     # efecto retrasado 1 turno (ver reglas.py)
        self.racha = self.racha + 1 if perfecto else 0
        ganados = pts * mult
        self.puntos += ganados
        self.vidas -= perdidas
        jugada = f"Has jugado {self.elemento} + {self.accion}."
        self.resultado = {
            "ok_elem": self.elemento in reglas.ELEMENTOS[self.maquina[0]],
            "ok_acc": self.accion in reglas.ACCIONES[self.maquina[1]],
            "ganados": ganados, "mult": mult, "perdidas": perdidas,
            "frase": random.choice(FRASES[perdidas]),
            "pose": random.choice(list(Y_ESPERA)),   # pose de espera mientras habla
            "t_res": pygame.time.get_ticks(),         # cuándo se resolvió (sacudida de corazones y pop de tu jugada)
            "jugada": jugada,                         # primero se muestra esta línea...
            "t": pygame.time.get_ticks() + len(jugada) * 1000 // LETRAS_POR_SEG + PAUSA_JUGADA,
            # ...y en el instante "t" Ramón empieza a hablar (pose de espera + meneo + frase)
        }

    @property
    def terminada(self):
        return self.vidas <= 0


def main():
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO, ALTO), pygame.SCALED | pygame.FULLSCREEN)  # pantalla completa, se reescala a cualquier resolución
    pygame.display.set_caption("Elementos y Acciones")
    reloj = pygame.time.Clock()
    detector = DetectorGestos()          # abre la webcam y carga el modelo de gestos
    detector_cartas = DetectorCartas()   # carga las 5 cartas de referencia (analiza en un hilo aparte)

    fondo = cargar(f"{A}/fondo/fondo_prueba3.png", (ANCHO, round(941 * ESC)))
    tam = (round(TAM_RAMON[0] * ESC), round(TAM_RAMON[1] * ESC))
    espera = {n: cargar(f"{A}/personaje/espera/{f}.png", tam) for n, f in ARCHIVO_ESPERA.items()}
    gestos = {g: cargar(f"{A}/personaje/accion/ramon_gesto_{archivo(g)}_limpio.png", tam) for g in Y_ACCION}
    cartas = {c: cargar(f"{A}/capas/capa_carta_{archivo(c)}.png", tam) for c in reglas.ELEMENTOS}
    dedos = cargar(f"{A}/capas/capa_dedos.png", tam)
    cuadro = pygame.image.load(f"{A}/interfaz/cuadro_texto.png").convert_alpha()
    corazon = {n: pygame.image.load(f"{A}/interfaz/corazon_{n}.png").convert_alpha() for n in ("lleno", "medio", "vacio")}
    f_dialogo = fuente(32)
    f_num, f_etq = fuente(32, F_NUMEROS), fuente(24, F_ETIQUETAS)
    f_peq = pygame.font.SysFont(None, 34)

    partida = None      # None = pantalla inicial
    ver_ayuda = AYUDA_VISIBLE
    seguir = True
    while seguir:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                seguir = False
            elif e.type != pygame.KEYDOWN:
                continue
            elif e.key == pygame.K_F1:                       # F1 = mostrar/ocultar ayuda de teclas
                ver_ayuda = not ver_ayuda
                continue
            elif e.key == pygame.K_F11:                      # F11 = pantalla completa <-> ventana
                pygame.display.toggle_fullscreen()
                continue
            elif partida is None:
                if e.key == pygame.K_SPACE:
                    partida, marcador = Partida(), Marcador()
            elif partida.terminada:
                if e.key == pygame.K_r:
                    partida, marcador = Partida(), Marcador()
            elif e.key in TECLAS_ELEMENTO:
                partida.elegir(elemento=TECLAS_ELEMENTO[e.key])
            elif e.key in TECLAS_ACCION:
                partida.elegir(accion=TECLAS_ACCION[e.key])
            elif e.key == pygame.K_SPACE and partida.resultado:
                partida.nuevo_turno()

        # --- Visión: la webcam solo cuenta cuando es el turno del jugador ---
        activo = partida is not None and not partida.terminada and not partida.esperando and partida.resultado is None
        ok, frame = detector.cap.read()               # la cámara se lee UNA vez y va a los dos detectores
        frame = frame if ok else None
        if frame is not None:
            img, accion, progreso, estado = detector.actualizar(activo, frame)   # gestos (voltea la imagen)
        else:
            img, accion, progreso, estado = None, None, 0.0, "Sin cámara"
        elemento, prog_c, estado_c, quad = detector_cartas.actualizar(activo, frame)  # cartas (sin voltear)
        if quad is not None and img is not None:      # contorno de la carta, en espejo como la imagen
            esquinas = [(img.shape[1] - 1 - int(px), int(py)) for px, py in quad]
            cv.polylines(img, [np.array(esquinas, np.int32)], True, (0, 255, 0), 3)
        barras = [("Carta", prog_c, estado_c), ("Gesto", progreso, estado)]
        if elemento:
            partida.elegir(elemento=elemento)
        if accion:
            partida.elegir(accion=accion)

        # --- Dibujo: fondo -> Ramón -> cuadro de diálogo -> textos ---
        pantalla.blit(fondo, (0, 0))
        x = round(X_RAMON * ESC)
        if partida is None:                                   # pantalla inicial
            pantalla.blit(espera[1], (x, round(Y_ESPERA[1] * ESC)))
            dialogo(pantalla, cuadro, f_dialogo, ["Pulsa ESPACIO para jugar"], flecha=True)
            dibujar_camara(pantalla, img, barras, f_peq)
            pygame.display.flip()
            reloj.tick(60)
            continue
        if partida.terminada:
            pantalla.blit(espera[1], (x, round(Y_ESPERA[1] * ESC)))
        elif partida.esperando or (partida.resultado and pygame.time.get_ticks() >= partida.resultado["t"]):
            # piensa o habla: pose de espera
            p = partida.resultado["pose"] if partida.resultado else partida.pose_espera
            desde = partida.resultado["t"] if partida.resultado else partida.inicio
            dx = desplazamiento_meneo(pygame.time.get_ticks() - desde)
            pantalla.blit(espera[p], (x + dx, round(Y_ESPERA[p] * ESC)))
        else:                                            # juega: pose de acción
            elem_m, acc_m = partida.maquina
            y = round(Y_ACCION[acc_m] * ESC)
            y += desplazamiento_salto(pygame.time.get_ticks() - partida.inicio - partida.espera_ms)
            for capa in (gestos[acc_m], cartas[elem_m], dedos):   # gesto -> carta -> dedos
                pantalla.blit(capa, (x, y))

        # Marcador arriba a la izquierda (provisional)
        # Vidas: 3 corazones, cada uno vale 2 vidas (lleno, medio o vacío)
        r = partida.resultado
        sacude = desplazamiento_meneo(pygame.time.get_ticks() - r["t_res"], SACUDIDA) if r and r["perdidas"] else 0
        for i in range(3):
            resto = partida.vidas - 2 * i
            pantalla.blit(corazon["lleno" if resto >= 2 else "medio" if resto == 1 else "vacio"], (40 + sacude + i * 75, 25))
        # Puntos y racha (el multiplicador solo cuando lo hay)
        marcador.dibujar(pantalla, partida, f_num, f_etq)

        r = partida.resultado
        if partida.terminada:
            dialogo(pantalla, cuadro, f_dialogo, [f"Fin de la partida. Puntos: {partida.puntos:g}",
                                                  "R = nueva partida    ESC = salir"])
        elif partida.esperando:
            dialogo(pantalla, cuadro, f_dialogo, ["Ramón está pensando..."])
        elif r is None:
            dialogo(pantalla, cuadro, f_dialogo, ["Ramón juega {} + {}.".format(*partida.maquina)])
            if ver_ayuda:
                for i, ayuda in enumerate(("1 Volcán  2 Marea  3 Vendaval", "4 Rayo  5 Hongo", "",
                                           "A Atacar  D Defender  C Curarse", "H Huir  G Cargar")):
                    texto(pantalla, f_peq, ayuda, (ANCHO - 40 - f_peq.size(ayuda)[0], 660 + i * 35))   # abajo a la derecha
        elif pygame.time.get_ticks() < r["t"]:           # primero tu jugada...
            dialogo(pantalla, cuadro, f_dialogo, [r["jugada"]])
        else:                                            # ...y después habla Ramón
            dialogo(pantalla, cuadro, f_dialogo, [f"Ramón: {r['frase']}"], flecha=True)

        # Tu jugada, debajo del marcador (mismo estilo); verde/rojo al resolver
        if not partida.terminada and not partida.esperando:
            col_e = BLANCO if r is None else (VERDE if r["ok_elem"] else ROJO)
            col_a = BLANCO if r is None else (VERDE if r["ok_acc"] else ROJO)
            for etq, valor, col, xx in (("TU CARTA", partida.elemento, col_e, 40), ("TU GESTO", partida.accion, col_a, 330)):
                poner(pantalla, texto_borde(f_etq, etq, BLANCO), (xx, 207))
                pop = crecer(pygame.time.get_ticks() - r["t_res"], POP) if r else 1   # pop al ponerse verde/rojo
                poner(pantalla, texto_borde(f_num, (valor or "?").upper(), col), (xx, 245), pop)

        dibujar_camara(pantalla, img, barras, f_peq)
        pygame.display.flip()
        reloj.tick(60)

    detector.cerrar()
    detector_cartas.cerrar()
    pygame.quit()


if __name__ == "__main__":
    main()
