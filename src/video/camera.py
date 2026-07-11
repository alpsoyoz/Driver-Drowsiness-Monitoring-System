from __future__ import annotations

from typing import Optional, Tuple

import cv2

from src.config import VideoConfig


class Camera:
    """
    VideoCapture soyutlaması.

    Tek sorumluluğu kameradan kare okumaktır.
    """

    def __init__(self, config: VideoConfig) -> None:
        self._config = config
        self._capture: Optional[cv2.VideoCapture] = None

    def open(self) -> None:
        if self._capture is not None:
            return

        self._capture = cv2.VideoCapture(self._config.camera_index)
        self._capture.set(cv2.CAP_PROP_FRAME_WIDTH, self._config.frame_width)
        self._capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self._config.frame_height)

        if not self._capture.isOpened():
            raise RuntimeError("Kamera açılamadı. Doğru kamera indexi kullanıldığından emin olun.")

    def read(self) -> Optional[Tuple[bool, "cv2.Mat"]]:
        if self._capture is None:
            raise RuntimeError("Kamera açılmadan kare okunamaz. Önce open() çağırın.")

        success, frame = self._capture.read()
        if not success:
            return None
        return success, frame

    def release(self) -> None:
        if self._capture is not None:
            self._capture.release()
            self._capture = None

