import time
import cv2 as cv
import mediapipe as mp
import numpy as np
import joblib
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# si la confianza es menor q UMBRAL se considera "ninguno"
UMBRAL = 0.8
# segs que hay que mantener el gesto para que cuente como jugada
ESTABILIDAD = 1.0

# modelo entrenado con entrenar.py
modelo = joblib.load("modelo_gestos.joblib")

# nombre del gesto -> accion del juego
acciones = {
    "puno": "Atacar",
    "palma": "Defender",
    "pulgar": "Curarse",
    "tequiero": "Huir",
    "indice": "Cargar",
    "ninguno": "Ningun gesto",
}

# MediaPipe para sacar los 21 puntos de la mano, no decide el gesto
base_options = python.BaseOptions(model_asset_path='gesture_recognizer.task')
options = vision.GestureRecognizerOptions(base_options=base_options)
recognizer = vision.GestureRecognizer.create_from_options(options)

cap = cv.VideoCapture(0)

# misma normalizacion que en entrenar.py
def normalizar(puntos):
    p = np.array([[q.x, q.y, q.z] for q in puntos])
    p = p - p[0]
    escala = np.max(np.linalg.norm(p, axis=1))
    return (p / escala).flatten()

# estado de la estabilidad
gesto_mantenido = None # gesto valido que se esta manteniendo (None = ninguno)
inicio = 0.0 # momento en que empieza a mantenerse

while True:
    ret, frame = cap.read()
    if not ret:
        break
    frame = cv.flip(frame, 1)  # espejo, igual que al grabar los datos

    rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB) # pasar a rgb
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb) # formato mediapipe
    result = recognizer.recognize(mp_image) # devolver 21 pts de la mano

    h, w = frame.shape[:2] # alto y ancho en pixelse
    gesto_frame = None # gesto valido del fotograma (None si no hay)
    confianza = 0.0
    if result.hand_landmarks:
        mano = result.hand_landmarks[0]
        for punto in mano:
            cv.circle(frame, (int(punto.x * w), int(punto.y * h)), 5, (0, 0, 255), -1)
        probabilidades = modelo.predict_proba([normalizar(mano)])[0] # probabilidad de cada gesto
        confianza = probabilidades.max() # la probabilidad mas alta
        gesto = modelo.classes_[probabilidades.argmax()] # nombre del gesto con esa prob
        if confianza >= UMBRAL and gesto != "ninguno": # solo vale si supera el umbral y si no es nignuo
            gesto_frame = gesto 
 
    # estabilidad: si el gesto cambia o desaparece, se reinicia el cronometro
    ahora = time.time()
    # mirar si ha cambiado el gesto
    if gesto_frame != gesto_mantenido:
        gesto_mantenido = gesto_frame
        inicio = ahora # reiniciar crono
    if gesto_mantenido:
        tiempo = ahora - inicio 
    else:
        tiempo = 0.0
    if tiempo >= ESTABILIDAD:
        confirmado = gesto_mantenido
    else:
        confirmado = None
    # para el juego la jugada es valida solo cuando confirmado != None
 
    if confirmado:
        texto = f"JUGADA: {acciones[confirmado]}"
        color = (0, 255, 0) # verde confirmado
    elif gesto_mantenido:
        texto = f"{acciones[gesto_mantenido]} ({confianza:.2f}) - mantenlo"
        color = (0, 255, 255) # amarillo por confirmrar
    elif result.hand_landmarks:
        texto = "Ningun gesto"
        color = (0, 0, 255) # rojo gesto no valido
    else:
        texto = "No veo mano"
        color = (0, 0, 255) # rojo no hay mano
 
    # barra de progreso de la estabilidad
    progreso = min(tiempo / ESTABILIDAD, 1.0)
    cv.rectangle(frame, (20, 70), (220, 90), (255, 255, 255), 2)
    cv.rectangle(frame, (20, 70), (20 + int(200 * progreso), 90), color, -1)

    cv.putText(frame, texto, (20, 50), cv.FONT_HERSHEY_SIMPLEX,
               1.0, (0, 255, 0), 2)
    cv.imshow('Probar modelo', frame)

    if cv.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv.destroyAllWindows()