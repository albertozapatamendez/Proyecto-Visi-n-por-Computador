"""Detección de gestos por webcam para el juego (MediaPipe + clasificador SVM propio).

Uso desde el juego (cada fotograma):
    detector = DetectorGestos()
    img, accion, progreso, estado = detector.actualizar(activo, frame)   # frame opcional: sin él lee la cámara
    ...
    detector.cerrar()

- img:       fotograma RGB (numpy) con los 21 puntos dibujados, o None si no hay cámara.
- accion:    "Atacar" / "Defender" / "Curarse" / "Huir" / "Cargar" cuando el gesto se ha
             mantenido ESTABILIDAD segundos; si no, None.
- progreso:  0.0 a 1.0 (barra de "detectando...").
- estado:    texto corto para mostrar bajo la ventanita.
- activo:    False cuando no es el turno del jugador. Al volver a ser True hay que haber
             quitado el gesto antes de que cuente uno nuevo (evita repetir la jugada sola).

Archivos necesarios en esta misma carpeta: modelo_gestos.joblib y gesture_recognizer.task.
"""
import os
import time

import cv2 as cv
import joblib
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

AQUI = os.path.dirname(os.path.abspath(__file__))

UMBRAL = 0.8        # si la confianza es menor, se considera "ninguno"
ESTABILIDAD = 1.0   # segundos que hay que mantener el gesto

# etiqueta del modelo -> acción del juego (nombres de reglas.ACCIONES)
ACCION = {
    "puno": "Atacar",
    "palma": "Defender",
    "pulgar": "Curarse",
    "tequiero": "Huir",
    "indice": "Cargar",
}


def normalizar(puntos):
    """Misma normalización que en entrenar.py (tiene que ser idéntica)."""
    p = np.array([[q.x, q.y, q.z] for q in puntos])
    p = p - p[0]
    escala = np.max(np.linalg.norm(p, axis=1))
    return (p / escala).flatten()


class DetectorGestos:
    def __init__(self, camara=0):
        self.modelo = joblib.load(os.path.join(AQUI, "modelo_gestos.joblib"))
        opciones = vision.GestureRecognizerOptions(
            base_options=python.BaseOptions(
                model_asset_path=os.path.join(AQUI, "gesture_recognizer.task")))
        self.reconocedor = vision.GestureRecognizer.create_from_options(opciones)  # solo para los 21 puntos
        self.cap = cv.VideoCapture(camara)
        self.gesto = None        # gesto válido del fotograma anterior
        self.inicio = 0.0        # cuándo empezó a mantenerse
        self.bloqueado = True    # hasta que se vea un fotograma sin gesto válido

    def actualizar(self, activo=True, frame=None):
        """frame: fotograma BGR de la cámara SIN voltear. Si es None, se lee aquí de la cámara.
        (El juego lo lee una sola vez y se lo pasa también al detector de cartas.)"""
        if frame is None:
            ok, frame = self.cap.read()
            if not ok:
                return None, None, 0.0, "Sin cámara"
        frame = cv.flip(frame, 1)  # espejo, igual que al grabar los datos
        rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
        resultado = self.reconocedor.recognize(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))

        vista = rgb.copy()
        gesto, hay_mano = None, False
        if resultado.hand_landmarks:
            hay_mano = True
            mano = resultado.hand_landmarks[0]
            h, w = vista.shape[:2]
            for p in mano:
                cv.circle(vista, (int(p.x * w), int(p.y * h)), 5, (255, 0, 0), -1)
            prob = self.modelo.predict_proba([normalizar(mano)])[0]
            etiqueta = self.modelo.classes_[prob.argmax()]
            if prob.max() >= UMBRAL and etiqueta != "ninguno":
                gesto = etiqueta

        ahora = time.time()
        if not activo:                       # no es el turno del jugador
            self.bloqueado, self.gesto, self.inicio = True, None, ahora
            return vista, None, 0.0, "No hay jugada"
        if self.bloqueado:
            if gesto is None:                # ya ha quitado el gesto: se puede jugar
                self.bloqueado = False
            else:
                return vista, None, 0.0, "Quita la mano"

        if gesto != self.gesto:              # cambia o desaparece: reinicia el cronómetro
            self.gesto, self.inicio = gesto, ahora
        progreso = min((ahora - self.inicio) / ESTABILIDAD, 1.0) if gesto else 0.0

        if gesto and progreso >= 1.0:
            return vista, ACCION[gesto], 1.0, f"{ACCION[gesto]}: confirmado"
        if gesto:
            return vista, None, progreso, f"{ACCION[gesto]}... mantenlo"
        return vista, None, 0.0, "Ningún gesto" if hay_mano else "No veo mano"

    def cerrar(self):
        self.cap.release()
