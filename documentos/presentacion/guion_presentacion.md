# Guion inicial de la presentación (PowerPoint)

Primer esqueleto. Las ideas entre corchetes son material que ya existe en el repo o que hay que preparar.

## 0. Introducción (1–2 diapositivas)
- **Portada:** título "Elementos y Acciones", nombres del grupo, asignatura. Fondo con Ramón [`parte_grafica/previews/`].
- **Qué es el juego:** juego por turnos contra Ramón. Ramón juega elemento + acción; tú respondes con una **carta** (elemento) y un **gesto** (acción) delante de la webcam.
  - Tabla corta de counters [de `reglas_juego.pdf`] o un ejemplo de un turno.
  - Idea: GIF o vídeo corto de una partida real (grabarlo con OBS o la grabadora de Windows, `Win + Alt + R`).

## 1. Gestos
- **Los 5 gestos** + clase "ninguno": foto de cada uno [`presentacion/fotos_gestos/`].
- **Método:** MediaPipe saca 21 puntos de la mano → se normalizan (muñeca como origen, escala) → clasificador **SVM**.
  - Idea: imagen de una mano con los 21 puntos dibujados.
- **Base de datos propia:** ~5370 muestras, 3 personas, 2 manos [`dataset/puntos.csv`].
- **Evaluación** [matrices en `presentacion/matrices_confusion_gestos/`]:
  - 80/20 al azar (optimista: fotos muy parecidas entre sí).
  - Dejar una persona fuera (la más realista).
  - Matriz de confusión: ¿se confunden puño ↔ pulgar e índice ↔ "te quiero"?
  - Efecto del umbral de confianza (0.5–0.9).
- **Limitaciones:** pocas personas, aure con menos muestras, MediaPipe solo mira 1 mano.

## 2. Cartas
- **Las 5 cartas:** diseño propio, impresas [`parte_vision/cartas/referencias/`].
- **Método:** SIFT + homografía: busca puntos característicos y comprueba que encajan como una carta real (aunque esté girada o inclinada). No necesita entrenamiento.
  - Idea: imagen con los emparejamientos de puntos entre la referencia y la foto, y el contorno verde de la carta detectada.
- **Evaluación:**
  - Test sintético: 64/64 [`test_cartas.py`].
  - **Pendiente:** fotos reales de las cartas impresas → % de acierto y matriz de confusión, con distinta luz, distancia, ángulo y fondo.
- **Limitaciones:** lento (~130 ms por fotograma), reflejos, carta muy pequeña o tapada.

## 3. Parte gráfica, interfaz e integración
- **Estilo visual:** imágenes generadas con IA con fondo magenta → limpieza por código.
  - Idea: antes/después de una imagen [`personaje/originales/` vs `personaje/espera/`].
- **Ramón por capas:** gesto + carta + dedos → 25 combinaciones con solo 11 imágenes.
  - Idea: las 3 capas por separado y luego juntas.
- **Interfaz:** cuadro de diálogo, corazones, puntos, racha, tu jugada, webcam con barras.
  - Idea: captura de pantalla con flechas señalando cada parte.
- **Cómo se junta todo (integración):** diagrama del bucle de cada fotograma:
  webcam → gestos (MediaPipe + SVM) y cartas (SIFT, en un hilo aparte) → reglas → dibujo.
  - Problemas resueltos: una sola webcam para dos detectores, SIFT lento (hilo aparte), espejo (gestos volteados, cartas sin voltear), estabilidad de 1 s con barra.

## 4. Cierre
- **Demo en directo** (o el vídeo si falla la webcam).
- **Conclusiones:** qué funciona bien, qué mejoraríamos (más personas, más datos de cartas, detectar 2 manos).
- **Preguntas.**

## Ideas generales
- Pocas palabras por diapositiva; mejor imágenes, capturas y diagramas.
- Usar la fuente pixel del juego (Press Start 2P o Silkscreen) en los títulos para dar coherencia visual.
- Repartir la exposición por partes: cada uno presenta la suya.
- Guardar desde ya capturas y matrices de confusión en una carpeta (`documentos/presentacion/`).
