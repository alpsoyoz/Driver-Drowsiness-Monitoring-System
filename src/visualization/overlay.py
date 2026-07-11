from __future__ import annotations

from typing import Tuple

import cv2

from src.config import DrowsinessLevel, EyeStatus
from src.logic.drowsiness_detector import DrowsinessState


def _status_color(level: DrowsinessLevel) -> Tuple[int, int, int]:
    if level == DrowsinessLevel.ALERT:
        return 0, 200, 0  # yeşil
    if level == DrowsinessLevel.DROWSY:
        return 0, 255, 255  # sarı
    return 0, 0, 255  # kırmızı


def _eye_status_text(eye_status: EyeStatus) -> str:
    if eye_status == EyeStatus.OPEN:
        return "GOZ: ACIK"
    if eye_status == EyeStatus.SQUINT:
        return "GOZ: KISIK"
    return "GOZ: KAPALI"


def _level_text(level: DrowsinessLevel) -> str:
    if level == DrowsinessLevel.ALERT:
        return "DURUM: NORMAL"
    if level == DrowsinessLevel.DROWSY:
        return "DURUM: UYKULU"
    return "DURUM: TEHLIKE"


def draw_overlay(
    frame,
    ear: float,
    state: DrowsinessState,
) -> None:
    """
    Kare üzerine uykululuk ve EAR bilgisini yazar.
    """
    color = _status_color(state.level)

    cv2.rectangle(frame, (10, 10), (330, 110), (0, 0, 0), thickness=-1)
    cv2.rectangle(frame, (10, 10), (330, 110), color, thickness=2)

    cv2.putText(
        frame,
        _eye_status_text(state.eye_status),
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        color,
        2,
        cv2.LINE_AA,
    )

    cv2.putText(
        frame,
        _level_text(state.level),
        (20, 70),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        color,
        2,
        cv2.LINE_AA,
    )

    cv2.putText(
        frame,
        f"EAR: {ear:.3f}",
        (20, 100),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        1,
        cv2.LINE_AA,
    )

