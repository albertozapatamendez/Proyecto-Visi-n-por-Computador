from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np


CARD_NAMES = ["HONGO", "MAREA", "RAYO", "VENDAVAL", "VOLCAN"]


@dataclass
class MatchResult:
    name: str
    inliers: int
    good_matches: int
    inlier_ratio: float
    quad: np.ndarray
    score: float


@dataclass
class ReferenceCard:
    name: str
    image: np.ndarray
    gray: np.ndarray
    keypoints: list
    descriptors: np.ndarray
    width: int
    height: int


class CardRecognizer:
    """Reconocimiento de cartas mediante SIFT + homografia.

    La carta se identifica por caracteristicas locales de toda la ilustracion.
    Esto evita depender de que el borde exterior del papel sea perfectamente visible.
    """

    def __init__(
        self,
        cards_dir: str | Path,
        reference_width: int = 420,
        frame_width: int = 800,
        nfeatures: int = 1800,
        ratio_test: float = 0.72,
        min_inliers: int = 12,
        min_inlier_ratio: float = 0.45,
        min_area_ratio: float = 0.012,
        max_area_ratio: float = 0.88,
    ) -> None:
        self.cards_dir = Path(cards_dir)
        self.reference_width = reference_width
        self.frame_width = frame_width
        self.ratio_test = ratio_test
        self.min_inliers = min_inliers
        self.min_inlier_ratio = min_inlier_ratio
        self.min_area_ratio = min_area_ratio
        self.max_area_ratio = max_area_ratio

        if not hasattr(cv2, "SIFT_create"):
            raise RuntimeError(
                "Esta instalacion de OpenCV no incluye SIFT. "
                "Actualiza opencv-python (OpenCV 4.4+ / 5.x)."
            )

        self.sift = cv2.SIFT_create(
            nfeatures=nfeatures,
            contrastThreshold=0.02,
            edgeThreshold=10,
            sigma=1.6,
        )
        self.matcher = cv2.BFMatcher(cv2.NORM_L2)
        self.clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        self.references: Dict[str, ReferenceCard] = {}
        self._load_references()

    @staticmethod
    def _resize_to_width(image: np.ndarray, width: int) -> Tuple[np.ndarray, float]:
        h, w = image.shape[:2]
        if w <= width:
            return image.copy(), 1.0
        scale = width / float(w)
        resized = cv2.resize(
            image,
            (int(round(w * scale)), int(round(h * scale))),
            interpolation=cv2.INTER_AREA,
        )
        return resized, scale

    def _prepare_gray(self, image: np.ndarray) -> np.ndarray:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return self.clahe.apply(gray)

    def _load_references(self) -> None:
        files = {
            "HONGO": "hongo.png",
            "MAREA": "marea.png",
            "RAYO": "rayo.png",
            "VENDAVAL": "vendaval.png",
            "VOLCAN": "volcan.png",
        }

        for name, filename in files.items():
            path = self.cards_dir / filename
            image = cv2.imread(str(path))
            if image is None:
                raise FileNotFoundError(f"No se pudo cargar la carta de referencia: {path}")

            image, _ = self._resize_to_width(image, self.reference_width)
            gray = self._prepare_gray(image)
            keypoints, descriptors = self.sift.detectAndCompute(gray, None)
            if descriptors is None or len(keypoints) < 20:
                raise RuntimeError(f"Muy pocos puntos SIFT en la referencia {name}")

            h, w = image.shape[:2]
            self.references[name] = ReferenceCard(
                name=name,
                image=image,
                gray=gray,
                keypoints=keypoints,
                descriptors=descriptors,
                width=w,
                height=h,
            )

    @staticmethod
    def _quad_area(quad: np.ndarray) -> float:
        return abs(cv2.contourArea(quad.astype(np.float32)))

    @staticmethod
    def _is_reasonable_quad(
        quad: np.ndarray,
        frame_shape: tuple,
        min_area_ratio: float,
        max_area_ratio: float,
    ) -> bool:
        if quad is None or quad.shape != (4, 2):
            return False
        if not np.all(np.isfinite(quad)):
            return False

        h, w = frame_shape[:2]
        area = CardRecognizer._quad_area(quad)
        frame_area = float(h * w)
        if frame_area <= 0:
            return False
        ratio = area / frame_area
        if ratio < min_area_ratio or ratio > max_area_ratio:
            return False

        contour = quad.reshape(-1, 1, 2).astype(np.float32)
        if not cv2.isContourConvex(contour):
            return False

        # Permitimos algo de perspectiva y que una esquina quede ligeramente fuera.
        margin_x = 0.20 * w
        margin_y = 0.20 * h
        xs = quad[:, 0]
        ys = quad[:, 1]
        if np.any(xs < -margin_x) or np.any(xs > w + margin_x):
            return False
        if np.any(ys < -margin_y) or np.any(ys > h + margin_y):
            return False

        sides = []
        for i in range(4):
            p1 = quad[i]
            p2 = quad[(i + 1) % 4]
            sides.append(float(np.linalg.norm(p1 - p2)))
        if min(sides) < 35:
            return False
        if max(sides) / max(min(sides), 1.0) > 8.0:
            return False

        return True

    def recognize(self, frame: np.ndarray) -> Tuple[Optional[MatchResult], np.ndarray]:
        """Devuelve (mejor_resultado, frame_de_trabajo).

        Si no hay evidencia suficiente de una carta, mejor_resultado es None.
        """
        working, scale = self._resize_to_width(frame, self.frame_width)
        gray = self._prepare_gray(working)
        frame_kp, frame_desc = self.sift.detectAndCompute(gray, None)
        if frame_desc is None or len(frame_kp) < 10:
            return None, working

        candidates: List[MatchResult] = []

        for name, ref in self.references.items():
            knn = self.matcher.knnMatch(ref.descriptors, frame_desc, k=2)
            good = []
            for pair in knn:
                if len(pair) != 2:
                    continue
                m, n = pair
                if m.distance < self.ratio_test * n.distance:
                    good.append(m)

            if len(good) < 8:
                continue

            src_pts = np.float32(
                [ref.keypoints[m.queryIdx].pt for m in good]
            ).reshape(-1, 1, 2)
            dst_pts = np.float32(
                [frame_kp[m.trainIdx].pt for m in good]
            ).reshape(-1, 1, 2)

            H, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 4.0)
            if H is None or mask is None:
                continue

            inliers = int(mask.ravel().sum())
            inlier_ratio = inliers / float(len(good))
            if inliers < self.min_inliers or inlier_ratio < self.min_inlier_ratio:
                continue

            corners = np.float32(
                [
                    [0, 0],
                    [ref.width - 1, 0],
                    [ref.width - 1, ref.height - 1],
                    [0, ref.height - 1],
                ]
            ).reshape(-1, 1, 2)
            projected = cv2.perspectiveTransform(corners, H).reshape(4, 2)

            if not self._is_reasonable_quad(
                projected,
                working.shape,
                self.min_area_ratio,
                self.max_area_ratio,
            ):
                continue

            # Los inliers pesan mas que el numero bruto de matches.
            score = inliers + 8.0 * inlier_ratio + 0.03 * len(good)
            candidates.append(
                MatchResult(
                    name=name,
                    inliers=inliers,
                    good_matches=len(good),
                    inlier_ratio=inlier_ratio,
                    quad=projected,
                    score=score,
                )
            )

        if not candidates:
            return None, working

        candidates.sort(key=lambda c: c.score, reverse=True)
        best = candidates[0]

        # Rechazo extra si dos cartas quedan demasiado cerca.
        if len(candidates) > 1:
            second = candidates[1]
            inlier_margin = best.inliers - second.inliers
            score_margin = best.score - second.score
            if best.inliers < 20 and inlier_margin < 4 and score_margin < 5.0:
                return None, working

        # Volvemos a coordenadas del frame original para dibujar/recortar correctamente.
        if scale != 1.0:
            best.quad = best.quad / scale

        return best, working

    @staticmethod
    def warp_from_quad(frame: np.ndarray, quad: np.ndarray, width: int = 500) -> np.ndarray:
        """Normaliza la carta a formato vertical 2:3 usando las esquinas de la homografia."""
        height = int(round(width * 1.5))
        src = quad.astype(np.float32)
        dst = np.float32(
            [
                [0, 0],
                [width - 1, 0],
                [width - 1, height - 1],
                [0, height - 1],
            ]
        )
        M = cv2.getPerspectiveTransform(src, dst)
        return cv2.warpPerspective(frame, M, (width, height))

    @staticmethod
    def crop_medallion(card: np.ndarray) -> np.ndarray:
        """Recorte visual del medallon inferior. No se usa para decidir la carta."""
        h, w = card.shape[:2]
        x1 = int(0.18 * w)
        x2 = int(0.82 * w)
        y1 = int(0.60 * h)
        y2 = int(0.98 * h)
        return card[y1:y2, x1:x2].copy()
