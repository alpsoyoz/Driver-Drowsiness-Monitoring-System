from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from src.config import DrowsinessLevel, DrowsinessTiming, EyeStatus


@dataclass
class DrowsinessState:
    eye_status: EyeStatus
    level: DrowsinessLevel
    squint_duration: float
    closed_duration: float


class DrowsinessDetector:
    """
    Zaman içinde göz durumlarını takip ederek uykululuk seviyesini belirler.

    Tek sorumluluğu EyeStatus -> DrowsinessLevel dönüşümüdür.
    """

    def __init__(self, timing: DrowsinessTiming) -> None:
        self._timing = timing
        self._last_eye_status: Optional[EyeStatus] = None
        self._status_start_time: Optional[float] = None
        self._squint_duration: float = 0.0
        self._closed_duration: float = 0.0

    def update(self, eye_status: EyeStatus, timestamp: float) -> DrowsinessState:
        """
        Her kare için güncellenir.
        """
        if self._last_eye_status is None:
            self._last_eye_status = eye_status
            self._status_start_time = timestamp

        if self._status_start_time is None:
            self._status_start_time = timestamp

        # Durum değiştiyse süre sayaçlarını resetle veya güncelle
        if eye_status != self._last_eye_status:
            self._status_start_time = timestamp
            self._last_eye_status = eye_status
            self._squint_duration = 0.0
            self._closed_duration = 0.0

        elapsed = timestamp - (self._status_start_time or timestamp)

        if eye_status == EyeStatus.SQUINT:
            self._squint_duration = elapsed
            self._closed_duration = 0.0
        elif eye_status == EyeStatus.CLOSED:
            self._closed_duration = elapsed
            self._squint_duration = 0.0
        else:
            self._squint_duration = 0.0
            self._closed_duration = 0.0

        level = self._determine_level(eye_status)

        return DrowsinessState(
            eye_status=eye_status,
            level=level,
            squint_duration=self._squint_duration,
            closed_duration=self._closed_duration,
        )

    def _determine_level(self, eye_status: EyeStatus) -> DrowsinessLevel:
        """
        Uykululuk seviyesini göz durumu + bu durumun süresine göre belirler.

        - Göz AÇIK  -> her zaman ALERT  (NORMAL)
        - Göz KISIK -> en az min_squint_duration sürerse DROWSY (UYKULU), aksi halde ALERT
        - Göz KAPALI -> en az min_closed_duration sürerse SLEEP (TEHLIKE), aksi halde ALERT
        """
        if eye_status == EyeStatus.OPEN:
            return DrowsinessLevel.ALERT
        if eye_status == EyeStatus.SQUINT:
            if self._squint_duration >= self._timing.min_squint_duration:
                return DrowsinessLevel.DROWSY
            return DrowsinessLevel.ALERT
        if eye_status == EyeStatus.CLOSED:
            if self._closed_duration >= self._timing.min_closed_duration:
                return DrowsinessLevel.SLEEP
            return DrowsinessLevel.ALERT
        return DrowsinessLevel.ALERT

