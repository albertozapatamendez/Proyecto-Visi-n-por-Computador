from pathlib import Path

import cv2
import numpy as np

from vision_cartas import CardRecognizer


ROOT = Path(__file__).resolve().parent
recognizer = CardRecognizer(ROOT / "referencias")


def make_scene(card: np.ndarray, idx: int) -> np.ndarray:
    rng = np.random.default_rng(20261209 + idx)
    H, W = 720, 1280
    bg_value = int(rng.integers(45, 205))
    scene = np.full((H, W, 3), bg_value, np.uint8)

    # Un poco de textura de fondo para que el test no sea trivial.
    noise = rng.normal(0, 8, scene.shape).astype(np.int16)
    scene = np.clip(scene.astype(np.int16) + noise, 0, 255).astype(np.uint8)

    h, w = card.shape[:2]
    scale = float(rng.uniform(0.24, 0.47))
    cw = int(W * scale)
    ch = int(cw * h / w)
    if ch > int(H * 0.86):
        ch = int(H * 0.86)
        cw = int(ch * w / h)

    card_small = cv2.resize(card, (cw, ch), interpolation=cv2.INTER_AREA)

    margin = 35
    x = int(rng.integers(margin, max(margin + 1, W - cw - margin)))
    y = int(rng.integers(margin, max(margin + 1, H - ch - margin)))

    src = np.float32([[0, 0], [cw - 1, 0], [cw - 1, ch - 1], [0, ch - 1]])
    jitter = 0.09 * min(cw, ch)
    dst = np.float32(
        [
            [x + rng.uniform(-jitter, jitter), y + rng.uniform(-jitter, jitter)],
            [x + cw + rng.uniform(-jitter, jitter), y + rng.uniform(-jitter, jitter)],
            [x + cw + rng.uniform(-jitter, jitter), y + ch + rng.uniform(-jitter, jitter)],
            [x + rng.uniform(-jitter, jitter), y + ch + rng.uniform(-jitter, jitter)],
        ]
    )

    M = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(card_small, M, (W, H))
    mask = cv2.warpPerspective(np.full((ch, cw), 255, np.uint8), M, (W, H))
    mask3 = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
    scene = np.where(mask3 > 0, warped, scene)

    # Cambios moderados de luz/contraste y desenfoque, parecidos a webcam.
    alpha = float(rng.uniform(0.75, 1.25))
    beta = float(rng.uniform(-25, 25))
    scene = cv2.convertScaleAbs(scene, alpha=alpha, beta=beta)
    if rng.random() < 0.4:
        scene = cv2.GaussianBlur(scene, (3, 3), 0)

    # Reflejo suave ocasional.
    if rng.random() < 0.35:
        overlay = scene.copy()
        cx = int(rng.integers(x, min(W, x + cw)))
        cv2.ellipse(
            overlay,
            (cx, y + ch // 2),
            (max(20, cw // 8), max(40, ch // 3)),
            float(rng.uniform(-25, 25)),
            0,
            360,
            (255, 255, 255),
            -1,
        )
        scene = cv2.addWeighted(overlay, 0.16, scene, 0.84, 0)

    return scene


def main():
    total = 0
    ok = 0

    for name, ref in recognizer.references.items():
        # Escenas sinteticas variadas.
        for i in range(12):
            scene = make_scene(ref.image, i + 100 * list(recognizer.references).index(name))
            result, _ = recognizer.recognize(scene)
            total += 1
            passed = result is not None and result.name == name
            ok += int(passed)
            if not passed:
                got = result.name if result is not None else "SIN CARTA"
                print(f"  escena {i:02d}: FALLO -> {got}")

    # Fondos sin carta: no debe inventar ninguna.
    for value in (20, 80, 150, 230):
        blank = np.full((720, 1280, 3), value, np.uint8)
        result, _ = recognizer.recognize(blank)
        total += 1
        passed = result is None
        ok += int(passed)
        print(f"Fondo {value:3d}: {'OK' if passed else 'FALSO POSITIVO'}")

    print(f"\nResultado total: {ok}/{total} ({100.0 * ok / total:.1f}%)")


if __name__ == "__main__":
    main()
