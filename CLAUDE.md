Estudiante universitario, principiante con IA y Claude Code. Responder siempre en español.

## Reglas de trabajo
1. Preguntar todas las ambigüedades antes de actuar por mi cuenta.
2. No inventar nada. Si no sé cómo hacer algo, preguntar.
3. Usar el mínimo de tokens posible: respuestas cortas, sin trabajo extra.
4. Avisar y preguntar antes de tareas costosas (renderizar, mucho razonamiento, investigación larga).
5. Corregir sin miedo y proponer la mejor opción, aunque implique otra app o herramienta.
6. En todas las respuestas llamame por mi nombre, por ejemplo: "Alberto, ...."
7. Al terminar cada sesión: actualizar "Avances" y el estado de la parte en "Plan de trabajo", y subir los cambios a `main`.

Hay que ampliar este CLAUDE.md para utilizarlo durante todo el proyecto, definiendo objetivos, actualizando avances y recopilando el trabajo hecho.

---

# Proyecto: juego "Elementos y Acciones" controlado por webcam

## Objetivo general
Juego por turnos contra la máquina, en tiempo real con webcam. Reglas completas en `reglas_juego.pdf`.
El jugador elige su jugada mediante visión por computador:
- **Elemento** (5): mostrando una carta impresa. Cartas de diseño propio, con color y símbolo muy distintivos para facilitar el reconocimiento.
- **Acción** (5): haciendo un gesto con la mano (ver tabla de gestos en el apartado de visión).

El proyecto se divide en dos grandes apartados: **videojuego** y **visión por computador**.

## Requisitos de la asignatura (de `Instrucciones proyecto Visión por Computador.md`)
- **Entregables:** memoria del proyecto + exposición oral en clase de prácticas. Guardar resultados y capturas desde el principio.
- **Datos:** hay que crear base de datos propia (cartas y gestos son nuestros): fotos/vídeos de cartas y gestos, cada uno etiquetado. El profesor avisa de que esto es más complicado. Para gestos se usa MediaPipe (decidido).
- **Técnicas:** el profesor recomienda la metodología y asesora. MediaPipe permitido y decidido.
- **Evaluación (lo más importante):** no importa tanto acertar mucho como evaluar bien: % de acierto con imágenes no usadas para entrenar, qué cartas/gestos se confunden entre sí (matriz de confusión), pruebas con distinta luz y distintas personas. La nota depende sobre todo de la visión y su evaluación, no del juego.

## Apartado 1: Videojuego
- La máquina elige elemento y acción al azar (ver reglas).
- Interfaz: vista en primera persona (POV) de un jugador sentado a una mesa (casino/posada/escenario).
  - Franja inferior de la pantalla: la mesa.
  - Al otro lado, de frente, el oponente: **Ramón**, estilo pixel art (ver "Parte gráfica").
  - Fondo fijo (decidido por Alberto; un único fondo).
- **Poses de espera:** 3 (hechas). **Pose de acción:** por capas (hecha). Ver "Parte gráfica".
- **Emociones:** solo 1 (sonriente). Más emociones descartadas (sesión 4).
- **Animaciones:** muy modestas, si no cuestan mucho. Se decide al programar; si cuestan mucho, se prescinde.
- **Webcam en pantalla:** sí, en una ventanita, para que el jugador vea si se le reconoce.

### Parte gráfica (sesión 3)
**Resumen de cómo funciona:** el juego dibuja el fondo (que ya incluye la mesa) y encima a Ramón, escalado y centrado. Ramón es o una pose de espera (imagen completa) o la pose de acción, que se monta con 3 capas: gesto + carta + dedos. Todo lo necesario está en `parte_grafica/assets/` y `parte_grafica/herramientas/componer_escena.py` lo monta exactamente como se aprobó.

**Cómo se hacen las imágenes:** generadas con IA por Alberto, en estilo "pixel art" (no es pixel art real: ilustración en alta resolución con aspecto pixelado; no importa, solo cuenta el estilo visual). Se piden a la IA con **fondo magenta (#FF00FF)** y luego se quita por código. Para variantes de una misma imagen se usa la **edición de la IA sobre la imagen anterior** (cambiar solo una zona) para que no se mueva el resto.

**Lienzo común del personaje:** 1070×1470 px, PNG con transparencia. Todas las imágenes de Ramón y todas las capas tienen este tamaño: se superponen en (0,0) entre sí y **después** se escala el conjunto (o cada capa con el mismo factor y la misma posición) para colocarlo en el fondo.

**Prompts usados (para generar más):** se adjunta la imagen de referencia y se pide editar solo una zona, "keep everything exactly the same", fondo magenta plano. Cartas: redibujar en el estilo de Ramón, misma composición, simplificar mucho (formas grandes, paleta ~12–16 colores, emblema grande y claro), proporción 2:3. Gestos: sobre `ramon_gesto_defender` (maestra), cambiar solo la mano de la palma por el gesto pedido.

**Poses de espera (sin capas, imagen completa)** en `assets/personaje/espera/`: **espera 1** = `ramon_sentado_limpio.png` (manos en la mesa), **espera 2** = `ramon_sentado2_limpio.png` (mano levantada con dedos entrecerrados), **espera 3** = `ramon_sentado3_limpio.png` (mano detrás de la cabeza). La cabeza se mueve un poco entre poses: es normal y no importa (descartada la regla de "cabeza fija" y la de "cara en capa común").

**Pose de acción (por capas):** sale de la pose 2.
- **Su mano derecha** (la que vemos a la **izquierda**): siempre igual, con los dedos entrecerrados, **sostiene la carta**.
- **Su mano izquierda** (la que vemos a la **derecha**): hace el **gesto** de la acción.
- **5 imágenes completas, una por gesto:** `assets/personaje/accion/ramon_gesto_<accion>_limpio.png` (atacar, defender, curarse, huir, cargar). `ramon_gesto_defender` es la maestra; las otras 4 se generaron editándola y se **alinearon por código** con ella, para que la mano de la carta quede en el mismo sitio en las 5.
- **Capas de carta:** `assets/capas/capa_carta_<elemento>.png` (volcan, marea, vendaval, rayo, hongo). La carta ya colocada en el lienzo 1070×1470: recta, en la mano, con 330 px de alto y **pixelada ×3** para que no se vea más nítida que Ramón.
- **Capa de dedos:** `assets/capas/capa_dedos.png`. Solo los dedos de la mano de la carta; se dibuja encima para que la carta quede "agarrada" (tapa un poco el emblema, queda natural).
- **Orden de dibujo en el juego:** `ramon_gesto_<accion>_limpio.png` → `capa_carta_<elemento>.png` → `capa_dedos.png`. Vale para cualquier combinación (5×5 = 25) sin dibujar nada más.

**Cartas del juego:** diseños originales de Alberto (`assets/cartas/originales/<nombre>.jpeg`, 1024×1536) pasados con IA a estilo pixel art y simplificados (`carta_*_pixel.png`, originales con fondo magenta) → sin fondo: `assets/cartas/carta_<elemento>_limpio.png`. Estructura de cada carta: título arriba, ilustración en el centro y emblema redondo abajo con icono blanco; un color dominante por carta.

**Fondo:** salón tipo casino/bar, 1672×941 (16:9): `assets/fondo/fondo_prueba3.png` (incluye la mesa abajo). Prueba de composición: `comp_fondo3_grande.png`.
- **Composición (fijada):** orden fondo → Ramón (no hay capa de mesa: Ramón va **encima** de la mesa, con brazos y codos apoyados). Coordenadas sobre el fondo de 1672×941: Ramón escalado ×0.553 (lienzo 1070×1470 → 592×813), **centrado** (esquina superior izquierda en x = 540). Altura (y) ajustada a ojo por pose para que brazos/codos apoyen en el borde de la mesa (fila 748): espera 1 = −26, espera 2 = −23, espera 3 = −26; acción: atacar = −20, defender = −19, curarse = −17, huir = −14, cargar = −5. La carta y los dedos usan la misma y que el gesto.

**Herramientas (`parte_grafica/herramientas/`):**
- `limpiar_magenta.py`: alinea los gestos con la maestra y quita el fondo magenta de gestos y cartas (genera los `_limpio.png`).
- `capas_carta.py`: genera las capas de carta y la de dedos. Ajustes fijados arriba del script (alto, posición, pixelado).
- `componer_escena.py`: monta fondo + Ramón con la escala, posición y alturas fijadas (constantes arriba del script; **referencia para programar el juego**). Genera las 8 vistas previas aprobadas en `parte_grafica/previews/`.
- Dependencias de los scripts: Pillow, numpy y opencv-python.
- Si se genera una imagen nueva: subirla con fondo magenta y volver a ejecutar los scripts.

**Estado (fin sesión 4):** apartado gráfico e interfaz **dados por terminados por ahora**. Las cartas físicas impresas para la visión ya las tiene Alberto.

### Interfaz del juego (`parte_juego/juego.py`, antes `interfaz.py`; sesión 4) — cómo está montada
- **Capas de dibujo:** fondo → Ramón (pose de espera o acción por capas) → cuadro de diálogo → HUD.
- **Flujo de un turno:** Ramón piensa (pose de espera al azar, `ESPERA_MS` 1,5–3,5 s, meneo `MENEO`) → juega (pose de acción + saltito `SALTO`; cuadro: "Ramón juega X + Y.") → el jugador elige carta y gesto en cualquier orden → se resuelve: cuadro "Has jugado X + Y." (Ramón sigue en acción, `PAUSA_JUGADA`) → Ramón habla (otra pose de espera + meneo; frase de `FRASES` según vidas perdidas 0/1/2, editable por Alberto) → ESPACIO = turno siguiente.
- **Cuadro de diálogo:** abajo, sepia estilo Pokémon (`assets/interfaz/cuadro_texto.png`), fuente Pokemon Classic 32, texto tipo máquina de escribir (`LETRAS_POR_SEG`), flecha ▼ al terminar.
- **HUD arriba a la izquierda:** 3 corazones (2 vidas cada uno, se vacían de medio en medio; se sacuden al perder vida, `SACUDIDA`); PUNTOS (6 cifras, suben poco a poco `CONTAR_MS` + pop `POP`) y RACHA (+ multiplicador dorado con latido `LATIDO`, solo si > ×1); debajo TU CARTA / TU GESTO ("?" hasta elegir, verde/rojo + pop al resolver). Fuentes pixel OFL: números Press Start 2P (sin tildes), etiquetas Silkscreen; con contorno negro (`texto_borde`).
- **Arriba a la derecha: ventanita de la webcam + 2 barras de "detectando..." (Carta y Gesto)** (ventanita y barra de gestos de Claudia; barra de cartas y contorno verde de la carta de Claude, sesión 5).
- **Ayuda de teclas:** abajo a la derecha, oculta al arrancar; **F1** la muestra/oculta (`AYUDA_VISIBLE`). Las teclas siempre funcionan como modo prueba.
- **Pantalla:** arranca en pantalla completa; F11 = pantalla completa ↔ ventana; ESC = salir.
- Todos los tiempos y tamaños de efectos son constantes arriba del archivo.

### Pendientes del juego/interfaz
- ~~Ventanita de la webcam + barras de "detectando..."~~: hecha para carta y gesto.
- ~~Pantalla completa~~: hecho y probado (también en Lubuntu). El juego arranca en pantalla completa (`SCALED | FULLSCREEN`) y F11 cambia a ventana y vuelta.
- ~~Mostrar/ocultar la ayuda de teclas~~: hecho con F1.
- ~~Cambiar frases~~: hecho por Alberto (sesión 5).
- ~~`.exe`~~: descartado (sesión 5). En su lugar, **carpeta portable** (ver abajo).
- **Carpeta portable `proyecto/`: hecha (sesión 5).** Especificación decidida por Alberto:
  - Una carpeta nueva **dentro del repo** con **copias** de solo lo que el juego necesita. **El repo se queda igual: no se borra ni se mueve nada.**
  - Para mandarla a quien sea: esa persona crea su `.venv`, instala los requisitos y ejecuta `python parte_juego/juego.py` desde la carpeta.
  - **Confirmado por Alberto:** nombre `proyecto/` y **misma estructura de subcarpetas** que el repo (`parte_juego/`, `parte_vision/gestos/`, `parte_vision/cartas/`, `parte_grafica/assets/...`), así el código funciona sin tocar rutas.
  - **Sin script para regenerarla** (decidido por Alberto): se hará una sola vez, al final, con el código ya definitivo.
  - Incluye `LEEME.txt` corto (comandos de Windows y Linux) y `requirements.txt` solo con lo que usa el juego: pygame, opencv-python, numpy, mediapipe, joblib, scikit-learn==1.9.1 (sin pandas, matplotlib ni pillow). 43 archivos, ~44 MB.
  - **Si se cambia el código o un asset del juego en el repo, hay que copiarlo también a `proyecto/`** (no se actualiza sola).
  - Archivos necesarios: `parte_juego/juego.py` y `reglas.py`; `parte_vision/gestos/gestos.py`, `modelo_gestos.joblib`, `gesture_recognizer.task`; `parte_vision/cartas/detector_cartas.py`, `vision_cartas.py`, `referencias/`; `parte_grafica/assets/fondo/fondo_prueba3.png`, `personaje/espera/`, `personaje/accion/`, `capas/`, `interfaz/`, `fuentes/`. Comprobar antes de copiar que no falte nada (buscar rutas en el código).
- Descartado: más emociones de Ramón, respiración, sonidos, pantalla de fin de partida con récord, "cómo se juega" en la pantalla inicial.

## Apartado 2: Visión por computador
- Reconocer por webcam la carta (elemento) y el gesto (acción) del jugador.
- **Lógica de detección:** da igual el orden, la mano o si es simultáneo. El programa solo comprueba: ¿carta detectada? sí/no; ¿gesto detectado? sí/no. Cuando tiene ambos, se resuelve el turno.
- **Gestos:** fijos (posturas de mano, sin movimiento). Definidos:
  | Acción | Gesto |
  |---|---|
  | Atacar | Puño cerrado |
  | Defender | Palma abierta |
  | Curarse | Pulgar hacia arriba |
  | Huir | "Te quiero" 🤟 (índice, meñique y pulgar estirados; `ILoveYou` en MediaPipe) |
  | Cargar | Índice arriba |
  - Posibles confusiones a vigilar en la evaluación: puño ↔ pulgar arriba (solo cambia el pulgar) e índice arriba ↔ "te quiero" (comparten el índice estirado).
- **Hardware:** webcam del portátil o el móvil como webcam (p. ej. apps tipo DroidCam/Iriun). Gráfica AMD Radeon (sin CUDA): si se entrena una red, hacerlo en CPU o con modelos ligeros.
- **Gestos: hechos e integrados (sesión 5, subido por Claudia, PR #1).** Archivos en `parte_vision/gestos/` (los scripts usan rutas relativas: ejecutarlos desde esa carpeta):
  - `datos.py`: captura la base de datos con la webcam (pide persona y mano; 80 muestras en 20 s por gesto) y guarda los 21 puntos de MediaPipe en `dataset/puntos.csv` (columnas: gesto, persona, mano, foto, x0..z20).
  - `dataset/puntos.csv`: ~5370 muestras, 3 personas (claudia, ramon, aure), 6 clases: puno, palma, pulgar, tequiero, indice y **ninguno** (lectura falsa). Por persona: claudia y ramon ~320–480 por gesto; aure la mitad (~160). `datos.py` también guarda fotos en `dataset/fotos/` (el CSV las nombra en la columna `foto`), pero **no están subidas al repo**: el juego no las necesita, pero serían útiles para la memoria (pedírselas a Claudia).
  - `entrenar.py`: normaliza los puntos (respecto a la muñeca y escala), entrena **SVM** (StandardScaler + SVC) con 80/20 estratificado y además prueba "dejar una persona fuera" (más realista); saca matriz de confusión. Genera `modelo_gestos.joblib`.
  - `probar_modelo.py`: prueba el modelo en directo con la webcam.
  - `gestos.py`: clase `DetectorGestos` que usa el juego. Cada fotograma: `img, accion, progreso, estado = detector.actualizar(activo, frame)` (el juego le pasa el fotograma; sin `frame` lee la cámara él mismo). `UMBRAL` = 0.8 de confianza (si no, "ninguno"), `ESTABILIDAD` = 1 s manteniendo el gesto. Al volver a ser tu turno hay que quitar el gesto antes de que cuente otro.
  - `gesture_recognizer.task`: modelo de MediaPipe, solo se usa para sacar los 21 puntos.
  - En el juego: ventanita de la webcam arriba a la derecha (`CAM_TAM` 400×300) + barras de "detectando..." (`dibujar_camara`). La webcam solo cuenta en el turno del jugador. Las teclas siguen funcionando (modo prueba).
- **Cartas: hechas e integradas (sesión 5; código de Rodrigo, integración de Claude).** Carpeta `parte_vision/cartas/` (el .zip original se borró del repo, queda en el historial de Git):
  - `vision_cartas.py` (Rodrigo): clase `CardRecognizer`. **SIFT + homografía** sobre toda la carta, comparando con las 5 referencias (CLAHE en gris, ratio test 0.72, RANSAC; mínimo 12 inliers y ratio 0.45; descarta cuadriláteros raros y empates entre dos cartas). No necesita ver el borde del papel. No usa el color ni el medallón para decidir.
  - `referencias/`: las 5 cartas de referencia (= diseños originales de Alberto, 1024×1536; en el zip la carpeta se llamaba `cartas/`).
  - `reconocimiento_cartas.py` (Rodrigo): programa de prueba con su propia ventana de webcam (`--debug` muestra la carta enderezada).
  - `test_cartas.py` (Rodrigo): prueba sin webcam con escenas sintéticas (carta girada/escalada, luz, desenfoque, reflejos + fondos vacíos): **64/64 (100 %)**. Ojo: son escenas generadas, no fotos reales → para la evaluación hacen falta fotos/vídeos reales.
  - `detector_cartas.py` (Claude): clase `DetectorCartas` para el juego, igual que la de gestos: `elemento, progreso, estado, quad = detector.actualizar(activo, frame)`. Estabilidad 1 s (`ESTABILIDAD`), pérdidas < 0,3 s no reinician (`TOLERANCIA`), bloqueo "Quita la carta" al empezar el turno. SIFT tarda ~130 ms/fotograma → se ejecuta en un **hilo aparte** con el último fotograma para no bajar los fps del juego.
- **Cómo se integró el código de Rodrigo (sesión 5, Claude):**
  1. Se revisó el zip en una carpeta aparte (fuera del repo): detector SIFT, programa de prueba con webcam, test sintético y 5 referencias (= diseños originales de Alberto). Test ejecutado: 64/64.
  2. Se copió a `parte_vision/cartas/` **sin cambiar su lógica**; solo se renombró la carpeta de imágenes `cartas/` → `referencias/` (y su ruta en `reconocimiento_cartas.py`, `test_cartas.py` y `README_INICIO.txt`). Se borró el zip.
  3. Problemas resueltos: (a) **una sola webcam**: no se puede abrir dos veces → el juego lee el fotograma y se lo pasa a los dos detectores; (b) **velocidad**: SIFT ~130 ms/fotograma → hilo aparte que analiza siempre el último fotograma, así el juego no se traba (~30 fps); (c) **espejo**: SIFT no reconoce la carta volteada → cartas usan el fotograma original y gestos el volteado.
  4. Se creó `detector_cartas.py` con la misma interfaz que `gestos.py` (estabilidad 1 s, tolerancia 0,3 s, bloqueo al empezar el turno) y nombres traducidos (`VOLCAN` → "Volcán", etc.) a los de `reglas.ELEMENTOS`.
  5. Probado aquí sin webcam (imagen sintética como cámara, gestos simulados) y después por Alberto con la webcam real: funciona.
- **Integración visión–juego (sesión 5):** el juego lee la cámara **una sola vez** por fotograma (`detector.cap.read()`) y pasa el fotograma a los dos detectores: gestos lo voltea (espejo, como al grabar los datos); cartas lo usa **sin voltear** (SIFT no reconoce la carta en espejo). El contorno verde de la carta se dibuja en espejo sobre la ventanita. Debajo hay **dos barras** "detectando...": Carta y Gesto. `gestos.py` ahora acepta `actualizar(activo, frame)` (si no se pasa frame, lee la cámara él mismo, como antes).
- **Probado en real (sesión 5):** con la webcam funcionan cartas y gestos a la vez, sin que la mano de la carta moleste, y el juego va fluido.
- **Pendientes de visión (parte E, la que más nota da):**
  - **Base de datos de cartas reales:** fotos/vídeos etiquetados de las cartas impresas (ahora solo hay el test sintético).
  - **Fotos de gestos:** pedir a Claudia la carpeta `dataset/fotos/` (no está en el repo) para enseñar ejemplos en la memoria.
  - **Gestos de aure:** tiene la mitad de muestras que los demás; tenerlo en cuenta al evaluar (o grabar más).
  - **Evaluación** de cartas y gestos: % de acierto con datos no usados para entrenar, matriz de confusión, pruebas con distinta luz y distintas personas (para gestos, `entrenar.py` ya hace 80/20, "dejar una persona fuera" y matriz de confusión).
  - **Memoria y presentación.**

## Investigación (sesión 1) y propuesta técnica
Decidido: se sigue la recomendación global (gestos con opción B).

### Animaciones y capas (Pygame)
- **Animación = secuencia de frames.** Se guardan en un *sprite sheet* (una imagen con todos los frames) y el juego cambia de frame cada X ms. Método estándar, con tutoriales sencillos.
- **Capas = dibujar en orden:** fondo → oponente → manos → mesa → interfaz. Pygame lo hace sin herramientas especiales (también tiene grupos de sprites por capas).
- **Animaciones por código (sin dibujar más frames):** mover 1–2 px arriba/abajo ("respirar"), desplazar la carta al sacarla, temblor al enfadarse. Coste muy bajo. Encaja con "animaciones modestas". (Técnica conocida por Claude, no sacada de una fuente.)
- **Animaciones dibujadas:** solo pequeñas (p. ej. parpadeo de 2–3 frames). Las de gestos completos frame a frame cuestan más (sobre todo de dibujo).
- **Aseprite** exporta cada capa por separado (CLI `--split-layers`/`{layer}`, `{tag}`, `{frame}`; formato JSON array). No hay ejemplo de carga en Pygame, pero el código es corto.

### Proyectos parecidos
- Muchos proyectos de **piedra-papel-tijera con webcam + MediaPipe** contra la máquina (= nuestra parte de gestos).
- Idea útil: categoría **"lectura falsa / ningún gesto válido"**.
- No se encontró ninguno que combine MediaPipe con una interfaz completa en Pygame: aportación propia del proyecto.

### Gestos (MediaPipe: 21 puntos de la mano)
| Opción | Cómo | Valoración |
|---|---|---|
| A. Reglas a mano | "si índice estirado y resto doblados → pistola" | Rápido, pero frágil y poco evaluable |
| B. **Puntos + clasificador propio** | Guardar los 21 puntos de muchas fotos por gesto y entrenar un clasificador sencillo (scikit-learn: SVM / Random Forest) | **Recomendada.** CPU, sin GPU. Genera base de datos propia y evaluación (% acierto, matriz de confusión) |
| C. Gesture Recognizer de Google reentrenado | Herramienta oficial con gestos nuevos | Más "caja negra", menos trabajo propio visible |

### Cartas
- Método habitual: 1) **encontrar el contorno** de la carta; 2) **enderezarla** (corrección de perspectiva); 3) **identificarla** con plantillas (*template matching*, algo rígido) o por color dominante + forma del símbolo.
- Ventaja: las cartas son de diseño propio → 5 colores muy distintos + un símbolo cada una → basta **segmentación por color + contornos** (lo visto en clase). Evaluable por separado.
- Riesgo: piel o ropa pueden confundir el color → probar con distintas luces y fondos.
- Alternativa descartada como método principal: marcadores **ArUco** impresos (OpenCV los reconoce casi perfecto, pero quita mérito de visión).

### Recomendación global
- **Juego:** Pygame, oponente por capas, animaciones por código (respirar, mover carta) + algún parpadeo dibujado si da tiempo.
- **Gestos:** MediaPipe + clasificador entrenado con nuestros datos (opción B).
- **Cartas:** contornos + segmentación por color, con cartas diseñadas para facilitarlo.
- **Evaluación:** separada para gestos y cartas: % acierto, matriz de confusión, pruebas con varias luces y personas.

### Fuentes
- Animación Pygame: https://pythonprogramming.altervista.org/sprite-animation-with-sprite-sheets/ · https://www.101computing.net/?p=22126 · https://gurubase.io/g/python/implementing-multiple-animations-in-pygame · https://gamedevacademy.org/pygame-sprite-tutorial-complete-guide/
- Aseprite: https://www.aseprite.org/cli/ · https://community.aseprite.org/t/export-each-layer-of-a-file-in-a-different-sprite-sheet/2876 · https://mintlify.com/aseprite/aseprite/features/sprite-sheets
- Gestos MediaPipe: https://developers.google.com/edge/mediapipe/solutions/vision/gesture_recognizer/python · https://instructables.com/How-to-Train-Custom-Hand-Gestures-Using-Mediapipe
- Piedra-papel-tijera: https://github.com/freestyleabg/computer-vision-rock-paper-scissors · https://yashd-dev.vercel.app/posts/post1-rps · https://www.instructables.com/Rock-Paper-Scissors-With-Open-CV · https://awesome.ecosyste.ms/projects/github.com%2Fjakub-nowicki%2Frock-paper-scissors
- Cartas: https://forum.opencv.org/t/using-template-matching-to-identify-playing-cards/3390 · https://forum.opencv.org/t/recognizing-playing-cards/17403 · https://www.preprints.org/manuscript/202301.0030

## Logística (decidida)
- **Dónde programar:** Windows (decidido). VirtualBox y partición Linux descartados.
- **Herramientas:** VS Code + Python + entorno virtual (venv). En clase se usa Python + OpenCV.
- **Repositorio:** el código vive en este repo de GitHub; se clona en el PC y se trabaja ahí.
- **Qué es el juego:** un programa Python local, sin internet ni servidor. Sin motor gráfico (nada de Unity/Godot): se usa la librería **Pygame** para la ventana y el dibujo.
- **Llevarlo a otro PC:** copiar el proyecto e instalar librerías, o empaquetarlo en `.exe` con PyInstaller. Móvil/web fuera del alcance.
- **Instalar y jugar desde el repo (sesión 5):** pasos para Windows y Linux en `README.md` (lo primero que enseña GitHub). Resumen: clonar → `python -m venv .venv` → activar (`.venv\Scripts\activate` en Windows, `source .venv/bin/activate` en Linux) → `pip install -r requirements.txt` → `python parte_juego/juego.py`. En Linux antes: `sudo apt install python3-venv python3-pip git`.
- **Entorno virtual (`.venv`):** carpeta con un Python y librerías propias del proyecto. No se sube a GitHub (`.gitignore`): cada uno crea el suyo; lo que se comparte es `requirements.txt`. Quien juegue con el `.exe` no lo necesita.
- **Una compañera usa Lubuntu (Linux):** un `.exe` solo funciona en Windows; ella juega desde el código (o haría falta una versión Linux hecha con PyInstaller desde Linux). Mediapipe puede dar problemas con Python ≥ 3.13.
- **Cómo se junta visión y juego:** todo en un mismo programa, en bucle:
  1. OpenCV captura un fotograma de la webcam.
  2. Módulo de visión: detecta carta y gesto.
  3. Lógica del juego: aplica reglas (aciertos, vidas, puntos).
  4. Pygame dibuja la pantalla (fondo, mesa, oponente y quizá ventanita de webcam).
- **Estructura del código (propuesta):** archivos separados para visión, lógica e interfaz, para hacerlos y probarlos en sesiones distintas.

## Preguntas abiertas
1. ~~Formato y tamaño del pixel art~~: resuelto (lienzo 1070×1470, ver "Parte gráfica").
2. ~~Animaciones~~: resuelto (saltito, meneo, máquina de escribir, efectos del marcador).
3. ~~El diseño de las cartas~~: resuelto (diseños de Alberto).
4. ~~Estabilidad de la detección~~: resuelto (1 s para carta y gesto, con barras).
5. ~~Código de las cartas~~: resuelto (SIFT + homografía, Rodrigo). Pendiente: base de datos de fotos reales de cartas para evaluar.

## Decisiones tomadas
- Cartas de diseño propio, muy distintivas.
- La jugada se confirma sola al detectar carta y gesto (orden indiferente).
- Gestos fijos: atacar = puño, defender = palma, curarse = pulgar arriba, huir = "te quiero" 🤟, cargar = índice arriba.
- Gráficos: ver "Parte gráfica" (3 poses de espera + pose de acción por capas: 5 gestos completos + capa de carta + capa de dedos; 1 emoción; 1 fondo fijo).
- Webcam visible en pantalla en una ventanita.
- Puntuación (ya actualizada en el PDF): fallar no resta puntos, solo vidas (1 parte fallada −1 vida, 2 falladas −2). Solo puntúa acertar las dos partes: +10. Racha de aciertos perfectos seguidos: ×1.5 a los 3, ×2 a los 6, ×2.5 a los 9 (+0.5 cada 3); fallar una parte reinicia la racha. El multiplicador se aplica un turno después de alcanzar el escalón (a los 3 aciertos seguidos, el 4.º turno ya da ×1.5).
- Primer borrador del juego por terminal en `parte_juego/juego.py` (teclas: elementos v/m/e/r/h, acciones a/d/c/h/g).
- Juego en Pygame: `parte_juego/juego.py` (ejecutar `python parte_juego/juego.py`; antes se llamaba `interfaz.py`). Reglas en `parte_juego/reglas.py` (antes `juego.py`). Teclas provisionales hasta tener visión: elementos 1–5 (porque 'h' chocaba entre Hongo y Huir), acciones A/D/C/H/G.
- MediaPipe permitido y decidido.
- Programar en Windows.
- Base de datos de gestos con imágenes propias.
- Gestos: se entrenan con MediaPipe + clasificador propio con nuestros gestos (opción B). Alberto ya tiene código para ello; se irá subiendo al repo.
- Imágenes: las genera Alberto con IA (fondo magenta); Claude las limpia, alinea y monta las capas por código, y las integra en el juego.
- Grupo y fecha de entrega: no relevantes para el scope.

## Estructura del repositorio
- `parte_vision/`: código de visión (parte C), en dos subcarpetas: `gestos/` (`gestos.py`, `datos.py`, `entrenar.py`, `probar_modelo.py`, `dataset/`, modelos) y `cartas/`.
- `parte_juego/`: código del juego (parte B).
- `documentos/`: documentos de la entrega. `guion_memoria.pdf` = primer boceto del guion de la memoria (incompleto, sesión 5). `presentacion/` = todo el material para el PowerPoint (Claude la va ordenando con lo que sube Alberto): `guion_presentacion.md` (esqueleto e ideas; orden: intro, gestos, cartas, parte gráfica/interfaz/integración, cierre), `matrices_confusion_gestos/` (las 9 matrices de gestos de `entrenar.py`, de Claudia: azar 80/20, entre manos, dejar una persona fuera con y sin umbral) y `fotos_gestos/` (una foto de cada gesto: `puno`, `palma`, `pulgar`, `tequiero`, `indice`). `imagenes_gestos/` (`explicacion_mediapipe.jfif`, mano con los 21 puntos), `imagenes_cartas/` (capturas de Rodrigo por diapositiva: `01_diseno/`, `02_metodologia/`, `04_limitaciones/`; el zip se borró tras extraerlo) y **`presentacion.pptx`** (el PowerPoint, 23 diapositivas, hecho por Claude con pptxgenjs).
- `proyecto/`: carpeta portable con copias de lo necesario para jugar (ver "Pendientes del juego/interfaz").
- `parte_grafica/`: parte A. `assets/personaje/` (`espera/`, `accion/`, `originales/` con fondo), `assets/fondo/`, `assets/cartas/` (limpias; `originales/`), `assets/capas/` (capas de carta y dedos), `herramientas/` (scripts de limpieza, capas y composición), `previews/` (escenas aprobadas).

## Plan de trabajo (partes y estado)
Estados: ⬜ pendiente · 🟡 en curso · ✅ hecho. A, B y C se pueden hacer en paralelo; D y E al final.

| Parte | Contenido | Estado |
|---|---|---|
| **0. Entorno** | Python, VS Code, venv, librerías, clonar repo, probar webcam | ✅ |
| **A. Creación gráfica** (Alberto) | Pixel art (poses, manos con carta/gesto, caras, fondos) · Diseño e impresión de las 5 cartas | ✅ (poses, pose de acción por capas, cartas, fondo, cuadro de diálogo, corazones; cerrado por ahora) |
| **B. Programación del juego** | Lógica (reglas, vidas, puntos, racha, máquina) · Interfaz Pygame (capas, animaciones, ventanita webcam; jugable con teclado) | ✅ (partida completa, interfaz, animaciones, webcam con barras y pantalla completa hechas; carpeta portable hecha) |
| **C. Programación de la visión** | Gestos: base de datos de puntos con MediaPipe + entrenar clasificador · Cartas: contornos + color | ✅ (gestos con MediaPipe + SVM; cartas con SIFT + homografía) |
| **D. Integración** | Juntar juego y visión, estabilidad ~1 s | ✅ (gestos y cartas integrados y probados con la webcam real) |
| **E. Evaluación y entrega** | % acierto, matriz de confusión, pruebas con luces/personas · Memoria y presentación | ⬜ (falta base de datos de cartas reales, evaluación de cartas y gestos, memoria y presentación) |
| **Scope (sesión 1)** | Definición del proyecto | ✅ |

## Avances
- Sesión 1 (scope): lectura del repositorio, objetivo general, apartados videojuego y visión, logística, requisitos de la asignatura, investigación técnica, gestos definidos y plan de trabajo por partes. Hecho.
- Sesión 2 (juego básico): borrador del juego por terminal en `parte_juego/juego.py` (reglas, máquina al azar, vidas, puntos, racha). Puntuación cambiada: fallar no resta puntos. Sin probar aún.
- Sesión 2 (cambios): puntuación simplificada (+10 solo si aciertas las dos) y racha con multiplicador en `juego.py`.
- Sesión 2 (racha): multiplicador cada 3 aciertos perfectos seguidos (+0.5 por escalón) con efecto retrasado 1 turno. El juego por terminal sigue sin probarse en una partida completa.
- Sesión 3: `reglas_juego.pdf` regenerado con la puntuación y la racha nuevas. Se trabaja directamente en `main`.
- Sesión 3 (gráficos): cartas pasadas a estilo pixel art con IA y sin fondo; pose de acción completa (5 gestos generados con IA, alineados por código) con capas de carta (pixeladas ×3) y de dedos; scripts en `parte_grafica/herramientas/`. Detalle en "Parte gráfica".
- Sesión 4 (entorno): Python 3.12 + venv `.venv` + `requirements.txt` en Windows; repo clonado con VS Code (Git integrado, botón Sincronizar). `prueba_entorno.py` (Pygame + webcam) funciona. En PowerShell hizo falta `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` para activar el venv.
- Sesión 4 (interfaz): `parte_juego/interfaz.py` empezado: ventana 1920×1080 (`pygame.SCALED`) con fondo y Ramón en las 3 poses de espera (teclas 1/2/3) y en acción con gesto + carta al azar (ESPACIO). Valores de la parte gráfica escalados ×1920/1672.
- Sesión 4 (turnos): `interfaz.py` ya es una partida completa con teclado usando las reglas de `juego.py` (se importa): Ramón juega al azar en pose de acción; el jugador responde en cualquier orden (elementos 1–5: Volcán, Marea, Vendaval, Rayo, Hongo; acciones A/D/C/H/G); se colorea acierto/fallo, se aplican puntos, vidas y racha; ESPACIO = siguiente turno; al llegar a 0 vidas, Ramón en espera + "Fin de la partida" y R = nueva partida. Marcador en texto provisional (paso 6 = interfaz bonita).
- Sesión 4 (dinámica de turnos): pantalla inicial (Ramón en espera 1 + "Pulsa ESPACIO para jugar"). Al empezar cada turno Ramón está 2 s (`ESPERA_MS`) en una pose de espera al azar ("Ramón está pensando...") y después saca carta y gesto; durante esa espera las teclas del jugador no cuentan.
- Sesión 4 (frases): espera de Ramón al azar entre 1,5 y 3,5 s (`ESPERA_MS`). Tras resolver el turno, Ramón dice en un bocadillo una frase al azar según las vidas perdidas (0, 1 o 2), lista `FRASES` en `interfaz.py` (5 por caso, elegidas por Alberto).
- Sesión 4 (cuadro de diálogo): cuadro inferior estilo Pokémon en sepia, como capa `parte_grafica/assets/interfaz/cuadro_texto.png` (1840×190, generado con `herramientas/cuadro_texto.py`, pixelado ×4), dibujado en (40, 875). Dentro va lo que dice/hace Ramón ("Pulsa ESPACIO para jugar", "Ramón está pensando...", "Ramón juega X + Y.", la frase del resultado con flecha ▼ parpadeando, fin de partida). Sustituye al bocadillo. "Tu jugada" y el resultado pasan arriba a la derecha; marcador y ayuda de teclas arriba a la izquierda (todo provisional). Fuente: "Pokemon Classic" si hay un .ttf en `parte_grafica/assets/fuentes/` (si no, la de Pygame).
- Sesión 4 (fuente): fuente `Pokemon Classic.ttf` añadida en `parte_grafica/assets/fuentes/`; en el cuadro a tamaño 32. Las frases de Ramón empiezan por "Ramón: ". El resto de textos (marcador, tu jugada, ayuda) siguen con la fuente por defecto: se irán cambiando poco a poco.
- Sesión 4 (poses en el turno): flujo de Ramón = piensa (pose de espera al azar) → juega (pose de acción) → habla tras el turno (otra pose de espera al azar, puede repetirse) → turno siguiente (nueva pose de espera al azar).
- Sesión 4 (animaciones, prototipo): saltito de Ramón al sacar la carta (parábola de 24 px en 220 ms + rebote de 6 px en 120 ms, constante `SALTO`; sin squash & stretch, descartado) y texto del cuadro tipo máquina de escribir (`LETRAS_POR_SEG` = 40; la flecha ▼ sale al terminar). 
- Sesión 4 (respiración): probada y descartada por Alberto (código borrado).
- Sesión 4 (meneo): cada vez que Ramón entra en una pose de espera (al pensar y al hablar) hace un meneo horizontal muy rápido: −2, +2, −1, +1 px, 45 ms cada uno (constante `MENEO`; `[]` lo desactiva).
- Sesión 4 (marcador): decidido qué va en pantalla: cuadro de diálogo (diseño cerrado), vidas, puntos, racha, multiplicador, tu jugada y (temporal) ayuda de teclas. **Todo arriba a la izquierda; arriba a la derecha se reserva para la ventanita de la webcam.** Racha siempre visible; multiplicador solo cuando es > ×1. Vidas = 3 corazones pixel art (diseño de Alberto, 13×12 px ×5) que se vacían de medio en medio: `assets/interfaz/corazon_{lleno,medio,vacio}.png`, generados con `herramientas/corazones.py`; ya integrados. Pendiente: tipografía "más guay" para puntos/racha/multiplicador y decidir cómo y dónde va "tu jugada" (ahora provisional arriba a la derecha).
- Sesión 4 (marcador gamer): puntos y racha con fuentes pixel (OFL, en `assets/fuentes/`): números en Press Start 2P (32) y etiquetas "PUNTOS"/"RACHA" en Silkscreen (24), con contorno negro. Puntos con 6 cifras (000045) que suben poco a poco (`CONTAR_MS`) con un "pop" (`POP`); multiplicador dorado con latido al subir (`LATIDO`). Clase `Marcador` en `interfaz.py`; `fuente(tam, nombre)` elige la fuente por nombre de archivo.
- Sesión 4 (tu jugada en el cuadro): al resolver el turno el cuadro escribe primero "Has jugado X + Y." (Ramón sigue en pose de acción), espera `PAUSA_JUGADA` = 1 s tras terminar de escribirse y pasa solo a la frase de Ramón (pose de espera + meneo).
- Sesión 4 (tu jugada en el HUD): "Tu jugada" pasa arriba a la izquierda, debajo de puntos/racha, con el mismo estilo: etiquetas "CARTA" y "GESTO" (Silkscreen) y valor en mayúsculas (Press Start 2P, sin tildes en esa fuente), "?" hasta elegir; verde/rojo al resolver. Quitada la línea provisional "+X puntos / -X vidas". Ayuda de teclas bajada a y = 290/325.
- Sesión 4 (ajustes HUD): etiquetas "TU CARTA" / "TU GESTO" para que se entienda que es la jugada del jugador. Ayuda de teclas (temporal) abajo a la derecha, en 4 líneas cortas, entre Ramón y el cuadro.
- Sesión 4 (efectos al resolver): si pierdes vida, los 3 corazones se sacuden a izquierda y derecha (`SACUDIDA`: ±8, ±6, ±3 px, 50 ms cada uno). TU CARTA / TU GESTO hacen un "pop" (`POP`) al ponerse en verde o rojo.
- Sesión 4 (cierre): apartado gráfico e interfaz dados por terminados por ahora. Resumen de la interfaz y pendientes en "Interfaz del juego" y "Pendientes del juego/interfaz". Siguiente paso natural: parte C (visión).
- Sesión 5 (revisión): los compañeros subieron la visión sin actualizar este archivo. Gestos hechos e integrados en el juego (ver "Apartado 2"); cartas solo en un .zip, pendiente de revisar. Renombrado: `interfaz.py` → `juego.py` (el que se ejecuta) y `juego.py` → `reglas.py`. `requirements.txt` ampliado con mediapipe, joblib, scikit-learn, pandas y matplotlib. Pendiente: ordenar qué carpetas necesita el `.exe`, crear el `.exe` (PyInstaller, en Windows) y pantalla completa.
- Sesión 5 (pantalla completa): el juego arranca en pantalla completa y F11 alterna pantalla completa/ventana (en Lubuntu salía en ventana).
- Sesión 5 (cartas): revisado el zip de Rodrigo (SIFT + homografía, test sintético 64/64). Extraído a `parte_vision/cartas/` y zip borrado. Nuevo `DetectorCartas` (hilo aparte, estabilidad 1 s, bloqueo). El juego lee la cámara una vez y la pasa a los dos detectores; dos barras (Carta y Gesto) bajo la webcam. Probado aquí sin webcam real (con imagen sintética y gestos simulados): funciona. Falta probarlo con la webcam real.
- Sesión 5 (documentación): `README.md` con instalación paso a paso para Windows y Linux, controles y problemas típicos. Explicado qué es el `.venv` y el caso de Lubuntu (ver "Logística"). Siguientes pasos: probar con la webcam real, ordenar qué carpetas necesita el `.exe` y crearlo.
- Sesión 5 (pruebas reales): Alberto probó el juego con la webcam (cartas y gestos funcionan, va fluido) y la pantalla completa en Lubuntu (funciona). Parte D cerrada. Descartados: fin de partida con récord y "cómo se juega". Pendientes: tecla para mostrar/ocultar la ayuda de teclas, cambiar frases, base de datos de cartas reales, evaluación, memoria y presentación y, al final, el `.exe`.
- Sesión 5 (ayuda F1): la ayuda de teclas empieza oculta y F1 la muestra/oculta (constante `AYUDA_VISIBLE`).
- Sesión 5 (limpieza): borrado `prueba_entorno.py` (prueba de Pygame + webcam de la sesión 4; el juego ya hace lo mismo).
- Sesión 5 (repaso de visión): explicado a Alberto qué hace cada archivo de `parte_vision/`. Apuntado en CLAUDE.md cómo se integró el código de Rodrigo y los pendientes nuevos (fotos de gestos, pocas muestras de aure). Decidido no borrar nada del repo por ahora.
- Sesión 5 (orden de visión): los archivos de gestos pasan a `parte_vision/gestos/` (las cartas ya estaban en `parte_vision/cartas/`). Cambiada la ruta en `juego.py`.
- Sesión 5 (pantalla completa, revisión): el juego siempre dibuja en 1920×1080 y `pygame.SCALED` lo escala a la pantalla manteniendo 16:9 (bandas negras si la pantalla tiene otra proporción). En Windows F11 parece no cambiar a ventana: probablemente porque con `SCALED` la ventana mide al menos 1920×1080 y en un monitor de ese tamaño ocupa toda la pantalla (sin comprobar). En Linux (probado aquí con pantalla virtual) F11 sí cambia. Decidido dejarlo así. Bloqueo "Quita la carta/mano" al empezar el turno: se mantiene (lo más simple).
- Sesión 5 (frases y portable): Alberto cambió las frases (hecho). Descartado el `.exe`: en su lugar se hará una carpeta portable dentro del repo con copias de lo necesario (especificación en "Pendientes del juego/interfaz"; sin hacer todavía).
- Sesión 5 (repaso de código): revisado todo el código (juego, reglas, detectores, scripts de visión). Reglas = PDF; test de cartas 64/64. Sin cambios de lógica ("si funciona no lo toques"). Fijado `scikit-learn==1.9.1` en `requirements.txt` (el modelo de gestos se guardó con esa versión; con otra da aviso y podría fallar). Corregidos 4 comentarios desactualizados. Para la evaluación/memoria: MediaPipe solo detecta 1 mano (opción por defecto), podría fijarse en la mano de la carta; en real funcionó.
- Sesión 5 (carpeta portable): creada `proyecto/` con copias de lo necesario (misma estructura que el repo), `README.md` y `requirements.txt` reducido. Probada aquí arrancando el juego desde ella (con gestos y cámara simulados, porque mediapipe no funciona en este contenedor): carga todos los assets y las referencias de cartas y cierra sin errores. Parte B cerrada. Siguiente: parte E (evaluación, memoria y presentación).
- Sesión 5 (carpeta portable, ajustes): el README pasa a `LEEME.txt` mínimo (solo comandos de Windows y Linux con un comentario corto) y la carpeta se renombra de `juego_portable/` a `proyecto/`.
- Sesión 5 (memoria): creada `documentos/` con `guion_memoria.pdf` (primer boceto del guion de la memoria, incompleto). Nombre `proyecto/` de la carpeta portable confirmado por Alberto.
- Sesión 5 (presentación): `documentos/guion_presentacion.md` con el esqueleto del PowerPoint (intro, parte gráfica/integración/juego, gestos, cartas, cierre) e ideas de material para cada parte.
- Sesión 5 (matrices): las 9 matrices de confusión de gestos de Claudia, en `documentos/matrices_confusion_gestos/`.
- Sesión 5 (fotos de gestos): 5 fotos de gestos subidas por Alberto, en `documentos/fotos_gestos/`.
- Sesión 5 (presentación, carpeta): creada `documentos/presentacion/` para el material de las diapositivas; dentro van el guion, las matrices y las fotos de gestos. Lo que suba Alberto para la presentación se ordena ahí.
- Sesión 5 (PowerPoint): creado `documentos/presentacion/presentacion.pptx` (23 diapositivas, estilo oscuro tipo casino) con las especificaciones de Alberto: intro (sin GIF), gestos (3 matrices de Claudia: azar, sin aure y sin aure con umbral; porcentajes calculados de las matrices: 99,5 %, 95,0 % y 95,6 %; jugadas falsas 34 → 10), cartas (4 partes de Rodrigo; la evaluación se partió en «protocolo» y «resultados»; resultados y fotos que faltan quedan como huecos marcados «(añadir)» o «[ -- % ]»), parte gráfica/interfaz/integración (personaje base → poses + fondo, capas, interfaz, integración) y cierre (demo, conclusiones vacías para el grupo, preguntas). El script generador no está en el repo: los cambios se hacen a mano en PowerPoint.
- Sesión 6 (entrega): exposición hecha (gustó mucho). `proyecto/` pasa a ser la carpeta de entrega: además del juego, lleva los scripts de visión para que el profesor vea cómo se creó y evaluó todo: `parte_vision/gestos/` + `datos.py`, `entrenar.py`, `probar_modelo.py`, `dataset/puntos.csv`; `parte_vision/cartas/` + `test_cartas.py`, `reconocimiento_cartas.py` (sin `README_INICIO.txt`). `requirements.txt` de `proyecto/` + pandas y matplotlib (para `entrenar.py`). Misma estructura, sin tocar rutas; test de cartas desde `proyecto/`: 64/64. `entrenar.py` sobrescribe `modelo_gestos.joblib` (el original sigue en el repo). Alberto quitó la cabecera de `proyecto/parte_juego/juego.py` y 2 líneas del `LEEME.txt`. Pendiente: memoria.
- Sesión 6 (presentación final): la presentación que se usó en la exposición, en `documentos/presentacion/presentacion_final.pdf` (22 diapositivas, PDF subido por Alberto). `presentacion.pptx` queda como el borrador que hizo Claude. Siguiente: memoria.
- Sesión 6 (memoria): borrador completo de la memoria en Claude Docs (https://claude.ai/artifact/RPJtCoQxa7podfDhq58uCN), hecho a partir de `presentacion_final.pdf` + este CLAUDE.md: 1 Introducción (reglas), 2 Gestos, 3 Cartas, 4 Juego (gráficos, interfaz, código, integración), 5 Conclusiones y trabajo futuro; 12 figuras recortadas de la presentación. Datos de la presentación final: gestos 5 259 muestras válidas (filas del CSV con mano detectada), cartas 100/100 en 100 fotos reales (20 por carta, 4 condiciones). Pendiente: que el grupo lo revise.
- Sesión 6 (memoria, figuras): sustituidas las capturas de la presentación por imágenes originales del repo (`documentos/presentacion/` y `parte_grafica/assets/`): 13 figuras. Quitadas la de las 4 condiciones de prueba de cartas (no hay originales en el repo) y la del diagrama de integración (era una diapositiva).
