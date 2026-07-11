from __future__ import annotations

import sys
import time
from typing import Optional

from src.config import AlarmConfig, DrowsinessLevel
from src.logic.drowsiness_detector import DrowsinessState

_IS_WINDOWS = sys.platform.startswith("win")

if _IS_WINDOWS:
    import winsound
else:
    winsound = None  # type: ignore[assignment]


class AlarmController:
    """
    Uykululuk seviyesine göre uygun alarm sesini yönetir.
    """

    def __init__(self, config: AlarmConfig) -> None:
        self._config = config
        self._last_short_alarm_time: Optional[float] = None
        self._last_long_alarm_time: Optional[float] = None

    def update(self, state: DrowsinessState, timestamp: float) -> None:
        if state.level == DrowsinessLevel.SLEEP:
            # Tehlikeli durumda kesintiye yakin, surekli alarm
            self._trigger_continuous_alarm()
        elif state.level == DrowsinessLevel.DROWSY:
            # Once tehlikeli durumda calan daha guclu/daha sik alarm,
            # artik uykulu (kısık goz) durumunda periyodik olarak caliyor.
            self._maybe_trigger_long_alarm(timestamp)

    def _maybe_trigger_short_alarm(self, timestamp: float) -> None:
        if (
            self._last_short_alarm_time is None
            or timestamp - self._last_short_alarm_time >= self._config.short_alarm_interval
        ):
            self._play_beep(
                self._config.short_alarm_frequency,
                self._config.short_alarm_duration_ms,
            )
            self._last_short_alarm_time = timestamp

    def _maybe_trigger_long_alarm(self, timestamp: float) -> None:
        if (
            self._last_long_alarm_time is None
            or timestamp - self._last_long_alarm_time >= self._config.long_alarm_interval
        ):
            self._play_beep(
                self._config.long_alarm_frequency,
                self._config.long_alarm_duration_ms,
            )
            self._last_long_alarm_time = timestamp

    def _trigger_continuous_alarm(self) -> None:
        """
        Tehlikeli durumda her cagrildiginda alarm calistirilir.
        Bu, gozler kapali kaldigi surece neredeyse kesintisiz bir ses olusmasini saglar.
        """
        self._play_beep(
            self._config.long_alarm_frequency,
            self._config.long_alarm_duration_ms,
        )

    @staticmethod
    def _play_beep(frequency: int, duration_ms: int) -> None:
        if winsound is not None:
            winsound.Beep(frequency, duration_ms)
        else:
            # Platform desteklemiyorsa en azından konsola yaz.
            print(f"[ALARM] freq={frequency}Hz duration={duration_ms}ms at {time.strftime('%H:%M:%S')}")

