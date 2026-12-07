"""Prueba del entorno: abre una ventana de Pygame y muestra la webcam dentro.

Uso (con el venv activado):  python prueba_entorno.py
Cerrar: ESC o la X de la ventana.
"""
import cv2
import pygame

pygame.init()
pantalla = pygame.display.set_mode((1920, 1080), pygame.SCALED)  # se reescala si no cabe
pygame.display.set_caption("Prueba de entorno: Pygame + OpenCV + webcam")
reloj = pygame.time.Clock()
fuente = pygame.font.SysFont(None, 48)

cam = cv2.VideoCapture(0)  # 0 = primera webcam; probar 1 si se usa el móvil como webcam

seguir = True
while seguir:
    for e in pygame.event.get():
        if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
            seguir = False

    pantalla.fill((30, 30, 30))
    ok, frame = cam.read()
    if ok:
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)           # OpenCV usa BGR, Pygame RGB
        img = pygame.image.frombuffer(frame.tobytes(), (frame.shape[1], frame.shape[0]), "RGB")
        pantalla.blit(img, img.get_rect(center=(960, 540)))
        texto = "Webcam OK"
    else:
        texto = "No se encuentra la webcam (prueba con VideoCapture(1))"
    pantalla.blit(fuente.render(texto + " - ESC para salir", True, (255, 255, 255)), (40, 40))

    pygame.display.flip()
    reloj.tick(30)

cam.release()
pygame.quit()
