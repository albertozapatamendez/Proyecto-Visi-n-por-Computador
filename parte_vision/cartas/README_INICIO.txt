PROYECTOVISION - RECONOCIMIENTO DE CARTAS V7 (SIFT + HOMOGRAFIA)
================================================================

QUE CAMBIA
----------
Esta version NO intenta localizar la carta buscando primero un rectangulo de papel.
Reconoce directamente puntos caracteristicos de la ilustracion completa con SIFT,
calcula una homografia y, solo si hay suficientes coincidencias geometricamente
coherentes, acepta que hay una carta.

Esto esta pensado especificamente para solucionar el problema observado:
- con el movil se encontraba facilmente el rectangulo del telefono;
- en papel el borde exterior de la carta no siempre se detectaba;
- versiones posteriores acababan confundiendo fondo/cuerpo con una carta.

ARCHIVOS
--------
reconocimiento_cartas.py   Programa de webcam.
vision_cartas.py           Detector SIFT + homografia.
test_cartas.py             Pruebas offline con referencias y transformaciones.
referencias/               Las 5 referencias definitivas (en el zip original se llamaba cartas/).

PRIMERA PRUEBA
--------------
Desde esta carpeta:

    python3 test_cartas.py

Luego:

    python3 reconocimiento_cartas.py --debug

Controles:
    q  salir
    d  activar/desactivar Carta normalizada y Medallon

COMPORTAMIENTO ESPERADO
-----------------------
- Sin carta: SIN CARTA.
- Al enseñar una carta: aparece un cuadrilatero verde pegado a la carta.
- Muestra Candidato + numero de inliers + ratio.
- Si la misma carta permanece reconocida 1.0 s: TIPO: <CARTA>.
- Si se retira la carta, la confirmacion desaparece tras una breve tolerancia.

IMPORTANTE
----------
El medallon NO se usa para localizar la carta. Solo se muestra para depuracion.
La identificacion se hace con SIFT + homografia sobre toda la carta. Esto es
vision por computador clasica y permite trabajar con papel inclinado, cambios de
escala y luz sin depender de un borde exterior perfecto.

Si la webcam de VirtualBox no aparece:
Ctrl derecho + Home -> Dispositivos -> Camaras web -> HP True Vision FHD Camera
