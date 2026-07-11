from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import cv2
import numpy as np
import mediapipe as mp


_FACE_MESH = mp.solutions.face_mesh


# MediaPipe Face Mesh ile göz çevresi için yaygın kullanılan 6 nokta
# Sıra: [p1, p2, p3, p4, p5, p6] (EAR formülü ile uyumlu)
LEFT_EYE_INDICES = (33, 160, 158, 133, 153, 144)
RIGHT_EYE_INDICES = (263, 387, 385, 362, 380, 373)


@dataclass
class EyeLandmarks:
    left_eye: np.ndarray  # shape: (6, 2) - (x, y)
    right_eye: np.ndarray  # shape: (6, 2) - (x, y)


class FaceLandmarkDetector:
    """
    MediaPipe Face Mesh kullanarak tek sürücü yüzünden landmark çıkarır.
    """

    def __init__(self) -> None:
        self._face_mesh = _FACE_MESH.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )

    def detect_eye_landmarks(self, frame_bgr: "cv2.Mat") -> Optional[EyeLandmarks]:
        """
        Girdideki BGR kareden sol ve sağ göz için 6'şar nokta döndürür.
        Landmark bulunamazsa None döner.
        """
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        results = self._face_mesh.process(rgb)

        if not results.multi_face_landmarks:
            return None

        face_landmarks = results.multi_face_landmarks[0]
        h, w, _ = frame_bgr.shape

        # Tüm landmark'ları piksel koordinatına çevir
        points = np.array(
            [(int(lm.x * w), int(lm.y * h)) for lm in face_landmarks.landmark],
            dtype=np.float32,
        )

        left_eye = points[list(LEFT_EYE_INDICES), :]
        right_eye = points[list(RIGHT_EYE_INDICES), :]

        return EyeLandmarks(left_eye=left_eye, right_eye=right_eye)

    def close(self) -> None:
        self._face_mesh.close()

