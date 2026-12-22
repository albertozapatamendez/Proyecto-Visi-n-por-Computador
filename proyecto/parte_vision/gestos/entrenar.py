import numpy as np
import pandas as pd
import joblib
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report, ConfusionMatrixDisplay

# True = en la prueba entre manos, refleja la izquierda para parecerse a la derecha
ESPEJAR_IZQ = True

# umbral que usa el juego (el mismo que UMBRAL en probar_modelo.py) -> de este se guarda la matriz
UMBRAL = 0.8
# umbrales a comparar en la prueba 3 (solo se imprimen sus resultados)
UMBRALES_PRUEBA = [0.5, 0.7, 0.8, 0.9]

# 1. cargar datos y quitar filas vacias (sin manos)
# en puntos.csv cada fila = una foto con sus 63 numeros: 21 puntos · x, y, z
df = pd.read_csv("dataset/puntos.csv")
columnas = [f"{c}{i}" for i in range(21) for c in ("x", "y", "z")]
df = df.dropna(subset=columnas).reset_index(drop=True) # quitar las fotos en las q no detecta mano
print("Muestras por gesto y mano:")
print(pd.crosstab(df["gesto"], df["mano"]), "\n") # imprime una tabla con cuantas muestras hay de cada gesto y mano


# 2. normalizar: muñeca como origen y escala por tamaño de la mano
def normalizar(fila):
    p = np.array(fila).reshape(21, 3)
    p = p - p[0] # restar la muñeca para q la muñeca sea las coord (0,0,0)
    escala = np.max(np.linalg.norm(p, axis=1))
    return (p / escala).flatten()


X = np.array([normalizar(f) for f in df[columnas].values]) # los 63 num normalizados por foto
y = df["gesto"].values # el gesto real
manos = df["mano"].values
personas = df["persona"].values

# version con la mano izq reflejada (solo para la prueba entre manos para poder comparar una con la otra)
# reflejar = cambiar de signo la coord x (posiciones 0, 3, 6... de cada fila)
X_esp = X.copy()
if ESPEJAR_IZQ:
    for i in range(len(X_esp)):
        if manos[i] == "izquierda":
            for j in range(0, 63, 3):
                X_esp[i][j] = -X_esp[i][j]


def nuevo_modelo():
    # probability=True permite usar predict_proba (umbral de confianza)
    # StandardScaler pone todas las columnas en una escala parecida
    # SVC busca la frontera que mejor separa los gestos y C es lo estricto que es, comprobado que con C=10 trabaj practicamente igual q con 100
    return make_pipeline(StandardScaler(), SVC(kernel="rbf", C=10, probability=True))


# funcion para evaluar en las distintas pruebas
def evaluar(nombre, y_prueba, pred, archivo):
    print(f"=== {nombre} ===")
    print(f"Acierto: {accuracy_score(y_prueba, pred):.3f}\n") # compara reales con predichos y calcula el % de aciertos
    print(classification_report(y_prueba, pred, zero_division=0)) # imprime precision y recall por cada gesto (zero_division evita errores si algun gesto no aparece)
    ConfusionMatrixDisplay.from_predictions(y_prueba, pred, xticks_rotation=45) # dibuja matriz de confusion
    plt.title(nombre)
    plt.tight_layout()
    plt.savefig(archivo, dpi=150)
    plt.close()


# prediccion como en el juego: si la confianza maxima es menor que el umbral, se considera "ninguno"
def predecir_umbral(modelo, X_prueba, umbral):
    todas = modelo.predict_proba(X_prueba)  # una fila de probabilidades por foto
    resultados = []
    for probabilidades in todas:
        if probabilidades.max() < umbral:
            resultados.append("ninguno")  # poca confianza
        else:
            resultados.append(modelo.classes_[probabilidades.argmax()])
    return np.array(resultados)


# prueba 1: separacion al azar (entrena con el 80% y prueba con el 20%)
# optimista pq las fotos se toman cada 0,25s y hay muchas muy parecidas
X_tr, X_te, y_tr, y_te = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
modelo_prueba = nuevo_modelo().fit(X_tr, y_tr)
evaluar("Azar 80-20 (optimista)", y_te, modelo_prueba.predict(X_te), "matriz_azar.png")

# prueba 2: entrenar con una mano y probar con la otra
lista_manos = sorted(set(manos))
if len(lista_manos) >= 2:
    for mano_entreno in lista_manos:
        for mano_prueba in lista_manos:
            if mano_entreno == mano_prueba:
                continue
            # listas de True/False: True en las fotos de esa mano
            filas_entreno = manos == mano_entreno
            filas_prueba = manos == mano_prueba
            modelo_prueba = nuevo_modelo().fit(X_esp[filas_entreno], y[filas_entreno])
            evaluar(f"Entrenar {mano_entreno} -> probar {mano_prueba}",
                    y[filas_prueba], modelo_prueba.predict(X_esp[filas_prueba]),
                    f"matriz_{mano_entreno}_a_{mano_prueba}.png")
else:
    print("Solo hay una mano en el CSV: se omite la prueba entre manos.")

# prueba 3: entrenar con todas las personas menos 1 y probar con esa --> mas realista
lista_personas = sorted(set(personas))
if len(lista_personas) >= 3:
    for persona_prueba in lista_personas:
        filas_prueba = personas == persona_prueba # True en las fotos de la persona que se deja fuera
        filas_entreno = personas != persona_prueba # True en las fotos de todas las demas
        modelo_prueba = nuevo_modelo().fit(X[filas_entreno], y[filas_entreno])
        otras = " + ".join(p for p in lista_personas if p != persona_prueba)

        # sin umbral
        evaluar(f"Entrenar {otras} -> probar {persona_prueba}",
                y[filas_prueba], modelo_prueba.predict(X[filas_prueba]),
                f"matriz_sin_{persona_prueba}.png")

        # con umbral: se comparan varios umbrales (una linea por umbral)
        y_prueba = y[filas_prueba]
        print(f"--- Con umbral: {otras} -> {persona_prueba} ---")
        for u in UMBRALES_PRUEBA:
            pred_u = predecir_umbral(modelo_prueba, X[filas_prueba], u)

            # de los gestos validos, cuantos se quedan en "ninguno"
            total_validos = 0
            rechazados = 0
            for i in range(len(y_prueba)):
                if y_prueba[i] != "ninguno":
                    total_validos += 1
                    if pred_u[i] == "ninguno":
                        rechazados += 1
            porcentaje = rechazados / total_validos

            print(f"Umbral {u}: acierto {accuracy_score(y_prueba, pred_u):.3f} | "
                  f"gestos validos predichos como ninguno: {porcentaje:.1%}")

            # solo se guarda la matriz del umbral que usa el juego
            if u == UMBRAL:
                evaluar(f"Entrenar {otras} -> probar {persona_prueba} (umbral {u})",
                        y_prueba, pred_u, f"matriz_sin_{persona_prueba}_umbral.png")
        print()
else:
    print("Hacen falta al menos 3 personas en el CSV: se omite la prueba entre personas.")

# modelo final: entrena con todos los datos y lo guarda en modelo_gestos.joblib
modelo = nuevo_modelo().fit(X, y)
joblib.dump(modelo, "modelo_gestos.joblib")
print("Modelo final guardado en modelo_gestos.joblib")