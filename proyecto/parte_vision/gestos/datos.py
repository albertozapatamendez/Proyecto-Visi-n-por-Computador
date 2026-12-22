import cv2 as cv
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import os, csv, time

# ajustes de la captura
MUESTRAS = 80 # muestras por gesto y ronda
DURACION = 20 # segundos que dura la captura
INTERVALO = DURACION / MUESTRAS # segundos entre muestras (0.25 s)

# datos de esta sesion (para saber luego quien y con que mano)
persona = input("Nombre de la persona: ")
mano = ""
while mano not in ("derecha", "izquierda"):
    mano = input("Mano (derecha/izquierda): ").strip().lower()

# etiquetas por tecla y gesto
etiquetas = {
    ord('1'): "puno", ord('2'): "palma", ord('3'): "pulgar",
    ord('4'): "tequiero", ord('5'): "indice", ord('0'): "ninguno",
}

# carpetas y CSV
os.makedirs("dataset/fotos", exist_ok=True) # crear carpeta
csv_path = "dataset/puntos.csv" # guarda la ruta del aarchivo donde esatran los puntos de las manos
nuevo = not os.path.exists(csv_path)
f = open(csv_path, "a", newline="") # abre en modo append, añadiendo sin borrar nada
writer = csv.writer(f)
if nuevo:
    cabecera = ["gesto", "persona", "mano", "foto"]
    cabecera += [f"{c}{i}" for i in range(21) for c in ("x", "y", "z")] # 3 coordenadas por cada uno de los 21 pts
    writer.writerow(cabecera)

# modelo (solo para ver los puntos y comprobar que detecta la mano)
base_options = python.BaseOptions(model_asset_path='gesture_recognizer.task')
options = vision.GestureRecognizerOptions(base_options=base_options)
recognizer = vision.GestureRecognizer.create_from_options(options)
cap = cv.VideoCapture(0) # abrir la camara
contador = {} # contador de muestras de la mano (vacio al princicpio) 

# captura automatica
capturando = False
gesto_actual = None # q gesto se esta grabando
guardadas = 0 # num de muestras guardads en la ronda
ultima_muestra = 0 # hora de la ult musestra

while True:
    ret, frame = cap.read()
    if not ret:
        break
    frame = cv.flip(frame, 1) # modo espejo
    limpio = frame.copy() # se guarda como foto sin los 21 pts
    rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB) # passar de bgr a rgb para mediapipe
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb) # convertir a formato mediapiep
    result = recognizer.recognize(mp_image) # busca la mano y devuelve los 21 pts
    h, w = frame.shape[:2] # guardar alto y ancho pixeles
    if result.hand_landmarks:
        for punto in result.hand_landmarks[0]:
            cv.circle(frame, (int(punto.x * w), int(punto.y * h)), 5, (0, 0, 255), -1) #guardar en coordenadas par maeidapipe
    # guardar hora actual para usalor en intervalo de muestras
    ahora = time.time() 

    # Guardar una muestra cada INTERVALO segundos mientras dura la captura
    if capturando and ahora - ultima_muestra >= INTERVALO:
        ultima_muestra = ahora # apuntar la hora de la muestra para el siguiente intervalo
        # solo guardar si hay mano o se ha elegido ninguno
        if result.hand_landmarks or gesto_actual == "ninguno": 
            nombre = f"{gesto_actual}_{persona}_{mano}_{int(ahora*1000)}.jpg" # guardar las fotos
            cv.imwrite(f"dataset/fotos/{nombre}", limpio) # guardr la foto sin los puntos
            # guardar los 21 puntos y sus coordenads
            fila = [gesto_actual, persona, mano, nombre] 
            if result.hand_landmarks:
                for p in result.hand_landmarks[0]:
                    fila += [p.x, p.y, p.z]
            else:
                fila += [""] * 63
            writer.writerow(fila) # escribirlo en el csv
            f.flush() # guardar
            guardadas += 1
            contador[gesto_actual] = contador.get(gesto_actual, 0) + 1
        # si no hay mano esa muestra se salta (no cuenta)
        if guardadas >= MUESTRAS:
            capturando = False
            print(f"Terminado: {guardadas} muestras de {gesto_actual}")

    # textos en pantalla
    cv.putText(frame, f"{persona} | {mano} (m = cambiar mano)", (20, 30),
               cv.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    cv.putText(frame, str(contador), (20, 60),
               cv.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
    if capturando:
        cv.putText(frame, f"GRABANDO {gesto_actual}: {guardadas}/{MUESTRAS}",
                   (20, 90), cv.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    cv.imshow('Recoger datos', frame)
    # espera pulsar una tecla
    tecla = cv.waitKey(1) & 0xFF
    # salir del programa
    if tecla == ord('q'):
        break
    # cambiar de mano (si no se esta grabando)
    if tecla == ord('m') and not capturando:
        mano = "izquierda" if mano == "derecha" else "derecha"
        contador = {}
        print(f"Mano: {mano}")
    # elegir gesto (si no se esta grabando)
    if tecla in etiquetas and not capturando:
        gesto_actual = etiquetas[tecla]
        capturando = True
        guardadas = 0
        ultima_muestra = 0
        print(f"Capturando {gesto_actual}...")

f.close()
cap.release()
cv.destroyAllWindows()