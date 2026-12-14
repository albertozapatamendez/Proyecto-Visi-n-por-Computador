"""Detección de cartas por webcam para el juego (SIFT + homografía, vision_cartas.py de Rodrigo).

Uso desde el juego (cada fotograma, con el fotograma de la cámara SIN voltear):
    detector = DetectorCartas()
    elemento, progreso, estado, quad = detector.actualizar(activo, frame)
    ...
    detector.cerrar()

- elemento:  "Volcán" / "Marea" / "Vendaval" / "Rayo" / "Hongo" cuando la carta se ha
             mantenido ESTABILIDAD segundos; si no, None.
- progreso:  0.0 a 1.0 (barra de "detectando...").
- estado:    texto corto para mostrar bajo la ventanita.
- quad:      4 esquinas de la carta en el fotograma (para dibujarla) o None.
- activo:    False cuando no es el turno del jugador. Al volver a ser True hay que haber
             quitado la carta antes de que cuente una nueva (igual que en gestos.py).

SIFT tarda ~130 ms por fotograma: se ejecuta en un hilo aparte con el último fotograma
recibido, para que el juego no se trabe (va a ~30 fps, lo que da la webcam).
"""
import os
import threading
import time

from vision_cartas import CardRecognizer

AQUI = os.path.dirname(os.path.abspath(__file__))

ESTABILIDAD = 1.0       # segundos que hay que mantener la carta
TOLERANCIA = 0.3        # pérdidas más cortas que esto no reinician el cronómetro

# nombre del reconocedor -> elemento del juego (nombres de reglas.ELEMENTOS)
ELEMENTO = {"VOLCAN": "Volcán", "MAREA": "Marea", "VENDAVAL": "Vendaval", "RAYO": "Rayo", "HONGO": "Hongo"}


class DetectorCartas:
    def __init__(self):
        self.reconocedor = CardRecognizer(os.path.join(AQUI, "referencias"))
        self.frame = None                    # último fotograma pendiente de analizar
        self.resultado = (None, None, 0.0)   # (nombre, quad, instante) del último análisis
        self.cerrojo = threading.Lock()
        self.seguir = True
        self.hilo = threading.Thread(target=self._bucle, daemon=True)
        self.hilo.start()

        self.carta = None        # carta que se está manteniendo
        self.inicio = 0.0        # cuándo empezó a mantenerse
        self.visto = 0.0         # última vez que se vio
        self.bloqueado = True    # hasta que se vea un momento sin carta

    def _bucle(self):
        """Hilo: analiza siempre el fotograma más reciente."""
        while self.seguir:
            with self.cerrojo:
                frame, self.frame = self.frame, None
            if frame is None:
                time.sleep(0.01)
                continue
            r, _ = self.reconocedor.recognize(frame)
            with self.cerrojo:
                self.resultado = (r.name, r.quad, time.time()) if r else (None, None, time.time())

    def actualizar(self, activo, frame):
        if frame is not None:
            with self.cerrojo:
                self.frame = frame
        with self.cerrojo:
            nombre, quad, _ = self.resultado

        ahora = time.time()
        if nombre:
            self.visto = ahora
        elif ahora - self.visto < TOLERANCIA and self.carta:   # pérdida breve: seguimos con la carta
            nombre = self.carta

        if not activo:                       # no es el turno del jugador
            self.bloqueado, self.carta, self.inicio = True, None, ahora
            return None, 0.0, "No hay jugada", quad
        if self.bloqueado:
            if nombre is None:               # ya ha quitado la carta: se puede jugar
                self.bloqueado = False
            else:
                return None, 0.0, "Quita la carta", quad

        if nombre != self.carta:             # cambia o desaparece: reinicia el cronómetro
            self.carta, self.inicio = nombre, ahora
        if nombre is None:
            return None, 0.0, "No veo carta", None
        progreso = min((ahora - self.inicio) / ESTABILIDAD, 1.0)
        elemento = ELEMENTO[nombre]
        if progreso >= 1.0:
            return elemento, 1.0, f"{elemento}: confirmada", quad
        return None, progreso, f"{elemento}... mantenla", quad

    def cerrar(self):
        self.seguir = False
