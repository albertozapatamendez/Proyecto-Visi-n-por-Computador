"""Interfaz Pygame del juego (en construcción).

Paso actual: partida completa con teclado (la visión llegará después).
- Pantalla inicial: Ramón en la pose de espera 1 + "Pulsa ESPACIO para jugar".
- Cada turno: Ramón empieza en una pose de espera al azar (1, 2 o 3) durante un tiempo al azar (ESPERA_MS)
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
import math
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

# Animaciones (por código, sin frames nuevos)
SALTO = [(220, 24), (120, 6)]   # saltito al sacar la carta: (duración ms, altura px) = salto + rebote pequeño
LETRAS_POR_SEG = 40             # velocidad del texto tipo máquina de escribir

# --- PRUEBA: respiración en las poses de espera. Para quitarla: RESPIRAR = False ---
RESPIRAR = True
RESPIRA_PX = 2                  # cuánto se estira hacia arriba (px) al coger aire
RESPIRA_MS = 2500               # duración de un ciclo de respiración
FILA_MESA = 748                 # borde de la mesa en el fondo original (los codos no se mueven)

ESPERA_MS = (1500, 3500)   # Ramón espera entre 1.5 y 3.5 s al empezar cada turno

# Frases de Ramón tras resolver el turno, según las vidas que pierde el jugador (0, 1 o 2)
FRASES = {
    0: ["Vaya vaya...", "Sabes jugar", "No dejaré que nadie me gane a este juego",
        "¿Dónde has aprendido a jugar?", "Buena elección"],
    1: ["Sigue intentándolo", "Jamás me ganarás", "Has fallado una", "Casi... fallaste 1",
        "Te ha faltado la mitad"],
    2: ["¿Has bebido...?", "Has fallado las 2", "Fallas todo", "No has acertado ni una...",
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


def fuente(tam):
    """Fuente "Pokemon Classic" si está en assets/fuentes/; si no, la de Pygame por defecto."""
    carpeta = os.path.join(A, "fuentes")
    ttf = [f for f in os.listdir(carpeta) if f.lower().endswith((".ttf", ".otf"))] if os.path.isdir(carpeta) else []
    if ttf:
        return pygame.font.Font(os.path.join(carpeta, ttf[0]), tam)
    return pygame.font.SysFont(None, round(tam * 1.4))


def desplazamiento_salto(ms):
    """Cuánto sube Ramón (px, negativo = arriba) ms milisegundos después de sacar la carta."""
    for dur, alto in SALTO:
        if ms < dur:
            u = ms / dur
            return -round(alto * 4 * u * (1 - u))   # parábola: sube y baja
        ms -= dur
    return 0


def frames_respiracion(img, fila_ancla):
    """Versiones de img estiradas 0..RESPIRA_PX px hacia arriba; lo que está por debajo de
    fila_ancla (brazos sobre la mesa) no se mueve."""
    w, h = img.get_size()
    arriba, abajo = img.subsurface((0, 0, w, fila_ancla)), img.subsurface((0, fila_ancla, w, h - fila_ancla))
    frames = []
    for k in range(RESPIRA_PX + 1):
        s = pygame.Surface((w, h + k), pygame.SRCALPHA)
        s.blit(pygame.transform.smoothscale(arriba, (w, fila_ancla + k)), (0, 0))
        s.blit(abajo, (0, fila_ancla + k))
        frames.append(s)
    return frames


def dibujar_espera(pantalla, frames, x, y):
    """Dibuja una pose de espera; con RESPIRAR, alterna los frames en un ciclo suave."""
    if not RESPIRAR:
        pantalla.blit(frames[0], (x, y))
        return
    fase = (pygame.time.get_ticks() % RESPIRA_MS) / RESPIRA_MS
    k = round(RESPIRA_PX * (1 - math.cos(2 * math.pi * fase)) / 2)   # 0 -> max -> 0
    pantalla.blit(frames[k], (x, y - k))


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


class Partida:
    def __init__(self):
        self.vidas, self.puntos, self.racha = juego.VIDAS_INICIALES, 0, 0
        self.maquina = None
        self.nuevo_turno()

    def nuevo_turno(self):
        self.maquina = juego.turno_maquina(self.maquina)   # (elemento, acción), sin repetir la anterior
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
            "frase": random.choice(FRASES[perdidas]),
            "pose": random.choice(list(Y_ESPERA)),   # pose de espera mientras habla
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
    espera = {n: frames_respiracion(img, round(FILA_MESA * ESC) - round(Y_ESPERA[n] * ESC))
              for n, img in espera.items()}     # cada pose de espera = lista de frames de respiración
    gestos = {g: cargar(f"{A}/personaje/accion/ramon_gesto_{archivo(g)}_limpio.png", tam) for g in Y_ACCION}
    cartas = {c: cargar(f"{A}/capas/capa_carta_{archivo(c)}.png", tam) for c in juego.ELEMENTOS}
    dedos = cargar(f"{A}/capas/capa_dedos.png", tam)
    cuadro = pygame.image.load(f"{A}/interfaz/cuadro_texto.png").convert_alpha()
    f_dialogo = fuente(32)
    f_grande, f_normal, f_peq = pygame.font.SysFont(None, 56), pygame.font.SysFont(None, 44), pygame.font.SysFont(None, 34)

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

        # --- Dibujo: fondo -> Ramón -> cuadro de diálogo -> textos ---
        pantalla.blit(fondo, (0, 0))
        x = round(X_RAMON * ESC)
        if partida is None:                                   # pantalla inicial
            dibujar_espera(pantalla, espera[1], x, round(Y_ESPERA[1] * ESC))
            dialogo(pantalla, cuadro, f_dialogo, ["Pulsa ESPACIO para jugar"], flecha=True)
            pygame.display.flip()
            reloj.tick(60)
            continue
        if partida.terminada:
            dibujar_espera(pantalla, espera[1], x, round(Y_ESPERA[1] * ESC))
        elif partida.esperando or partida.resultado:     # piensa o habla: pose de espera
            p = partida.resultado["pose"] if partida.resultado else partida.pose_espera
            dibujar_espera(pantalla, espera[p], x, round(Y_ESPERA[p] * ESC))
        else:                                            # juega: pose de acción
            elem_m, acc_m = partida.maquina
            y = round(Y_ACCION[acc_m] * ESC)
            y += desplazamiento_salto(pygame.time.get_ticks() - partida.inicio - partida.espera_ms)
            for capa in (gestos[acc_m], cartas[elem_m], dedos):   # gesto -> carta -> dedos
                pantalla.blit(capa, (x, y))

        # Marcador arriba a la izquierda (provisional)
        texto(pantalla, f_normal, f"Vidas: {partida.vidas}   Puntos: {partida.puntos:g}   "
              f"Racha: {partida.racha} (x{juego.multiplicador(partida.racha):g})", (40, 30))

        r = partida.resultado
        if partida.terminada:
            dialogo(pantalla, cuadro, f_dialogo, [f"Fin de la partida. Puntos: {partida.puntos:g}",
                                                  "R = nueva partida    ESC = salir"])
        elif partida.esperando:
            dialogo(pantalla, cuadro, f_dialogo, ["Ramón está pensando..."])
        elif r is None:
            dialogo(pantalla, cuadro, f_dialogo, [f"Ramón juega {elem_m} + {acc_m}."])
            texto(pantalla, f_peq, "Elemento: 1 Volcán  2 Marea  3 Vendaval  4 Rayo  5 Hongo", (40, 80))
            texto(pantalla, f_peq, "Acción: A Atacar  D Defender  C Curarse  H Huir  G Cargar", (40, 115))
        else:
            dialogo(pantalla, cuadro, f_dialogo, [f"Ramón: {r['frase']}"], flecha=True)

        # Tu jugada arriba a la derecha (provisional)
        if not partida.terminada and not partida.esperando:
            elem, acc = partida.elemento or "?", partida.accion or "?"
            col_e = BLANCO if r is None else (VERDE if r["ok_elem"] else ROJO)
            col_a = BLANCO if r is None else (VERDE if r["ok_acc"] else ROJO)
            partes = [("Tu jugada: ", BLANCO), (elem, col_e), (" + ", BLANCO), (acc, col_a)]
            x0 = ANCHO - 40 - sum(f_grande.size(s)[0] for s, _ in partes)
            for s, c in partes:
                texto(pantalla, f_grande, s, (x0, 30), c)
                x0 += f_grande.size(s)[0]
            if r is not None:
                res = f"+{r['ganados']:g} puntos (x{r['mult']:g})" if r["ganados"] else f"-{r['perdidas']} vida(s)"
                texto(pantalla, f_normal, res, (ANCHO - 40 - f_normal.size(res)[0], 90))

        pygame.display.flip()
        reloj.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
