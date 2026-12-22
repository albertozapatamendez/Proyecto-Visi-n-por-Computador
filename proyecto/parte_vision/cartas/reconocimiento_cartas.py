from __future__ import annotations

import argparse
import time
from pathlib import Path

import cv2
import numpy as np

from vision_cartas import CardRecognizer


CONFIRM_SECONDS = 1.0
MISS_TOLERANCE = 0.25
REMOVE_SECONDS = 0.55


def draw_text(img, text, org, color, scale=0.75, thickness=2):
    cv2.putText(
        img,
        text,
        org,
        cv2.FONT_HERSHEY_SIMPLEX,
        scale,
        color,
        thickness,
        cv2.LINE_AA,
    )


def main():
    parser = argparse.ArgumentParser(description="Reconocimiento robusto de cartas por webcam")
    parser.add_argument("--camera", type=int, default=0, help="Indice de webcam (por defecto 0)")
    parser.add_argument("--debug", action="store_true", help="Mostrar carta normalizada y medallon")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent
    recognizer = CardRecognizer(root / "referencias")

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise RuntimeError(
            f"No se pudo abrir la webcam {args.camera}. "
            "Comprueba VirtualBox > Dispositivos > Camaras web."
        )

    # Intentamos una resolucion razonable, pero no es obligatorio que la webcam la acepte.
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    current_name = None
    candidate_since = None
    last_seen = None
    confirmed_name = None
    confirmed_last_seen = None

    show_debug = args.debug

    print("Controles: q = salir, d = activar/desactivar ventanas debug")

    while True:
        ok, frame = cap.read()
        if not ok:
            print("No se pudo leer la webcam")
            break

        # Espejo solo para que la interfaz resulte natural. SIFT tolera esta vista si
        # las referencias se espejan? No. Por eso NO volteamos el frame antes de reconocer.
        display = frame.copy()
        now = time.monotonic()

        result, _ = recognizer.recognize(frame)

        normalized = None
        medallion = None

        if result is not None:
            last_seen = now
            confirmed_last_seen = now if confirmed_name == result.name else confirmed_last_seen

            if current_name != result.name:
                current_name = result.name
                candidate_since = now
            elif candidate_since is None:
                candidate_since = now

            stable = now - candidate_since

            quad = result.quad.astype(np.int32)
            cv2.polylines(display, [quad], True, (0, 255, 0), 3, cv2.LINE_AA)

            draw_text(display, f"Candidato: {result.name}", (20, 40), (0, 255, 255), 0.85, 2)
            draw_text(
                display,
                f"Inliers: {result.inliers}  ratio: {result.inlier_ratio:.2f}",
                (20, 72),
                (0, 255, 255),
                0.65,
                2,
            )
            draw_text(
                display,
                f"Estable: {min(stable, CONFIRM_SECONDS):.2f}/{CONFIRM_SECONDS:.2f} s",
                (20, 102),
                (0, 255, 255),
                0.65,
                2,
            )

            if stable >= CONFIRM_SECONDS:
                confirmed_name = result.name
                confirmed_last_seen = now

            try:
                normalized = recognizer.warp_from_quad(frame, result.quad)
                medallion = recognizer.crop_medallion(normalized)
            except cv2.error:
                normalized = None
                medallion = None
        else:
            # Permitimos perdidas muy breves sin reiniciar la estabilidad.
            if last_seen is None or (now - last_seen) > MISS_TOLERANCE:
                current_name = None
                candidate_since = None

            if confirmed_name is not None:
                if confirmed_last_seen is None or (now - confirmed_last_seen) > REMOVE_SECONDS:
                    confirmed_name = None
                    confirmed_last_seen = None

        if confirmed_name is not None:
            cv2.rectangle(display, (10, 118), (330, 175), (0, 0, 0), -1)
            draw_text(display, f"TIPO: {confirmed_name}", (20, 157), (0, 255, 0), 1.0, 3)
        elif result is None:
            draw_text(display, "SIN CARTA", (20, 45), (0, 0, 255), 0.95, 3)

        cv2.imshow("Reconocimiento de cartas - SIFT", display)

        if show_debug and normalized is not None:
            cv2.imshow("Carta normalizada", normalized)
            if medallion is not None and medallion.size:
                cv2.imshow("Medallon", medallion)
        elif not show_debug:
            # Cerrar ventanas de debug si estaban abiertas.
            for name in ("Carta normalizada", "Medallon"):
                try:
                    cv2.destroyWindow(name)
                except cv2.error:
                    pass

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key == ord("d"):
            show_debug = not show_debug

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
