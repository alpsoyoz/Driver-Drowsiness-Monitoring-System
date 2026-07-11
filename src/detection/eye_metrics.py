from __future__ import annotations

from typing import Sequence

import numpy as np

from src.config import EyeStatus, EyeThresholds


def _euclidean_distance(p1: np.ndarray, p2: np.ndarray) -> float:
    return float(np.linalg.norm(p1 - p2))


def compute_eye_aspect_ratio(eye_points: np.ndarray) -> float:
    """
    Eye Aspect Ratio (EAR) hesaplar.

    eye_points: shape (6, 2) olacak şekilde [p1, p2, p3, p4, p5, p6]
    """
    if eye_points.shape != (6, 2):
        raise ValueError(f"eye_points shape must be (6, 2), got {eye_points.shape}")

    p1, p2, p3, p4, p5, p6 = eye_points

    vertical_1 = _euclidean_distance(p2, p6)
    vertical_2 = _euclidean_distance(p3, p5)
    horizontal = _euclidean_distance(p1, p4)

    if horizontal == 0:
        return 0.0

    ear = (vertical_1 + vertical_2) / (2.0 * horizontal)
    return ear


def classify_eye_status(ear: float, thresholds: EyeThresholds) -> EyeStatus:
    """
    EAR değerini eşiklere göre sınıflandırır.
    """
    if ear >= thresholds.open_threshold:
        return EyeStatus.OPEN
    if ear <= thresholds.squint_threshold:
        return EyeStatus.CLOSED
    return EyeStatus.SQUINT

