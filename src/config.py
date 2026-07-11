from dataclasses import dataclass
from enum import Enum
from typing import Optional, Tuple


class EyeStatus(Enum):
    OPEN = "open"
    SQUINT = "squint"
    CLOSED = "closed"


class DrowsinessLevel(Enum):
    ALERT = "alert"
    DROWSY = "drowsy"
    SLEEP = "sleep"


@dataclass(frozen=True)
class EyeThresholds:
    """
    EAR eşik değerleri:
    - open_threshold: Bunun üzeri göz açık kabul edilir.
    - squint_threshold: Bunun altı tamamen kapalı, arası kısık kabul edilir.
    """

    open_threshold: float = 0.28
    squint_threshold: float = 0.22


@dataclass(frozen=True)
class CalibrationConfig:
    """
    Kalibrasyon süresi ve kişiye özel oranlar.

    EAR eşikleri, kalibrasyonda ölçülen ortalama EAR (baseline) üzerinden
    oranlarla hesaplanır:

    - EAR >= baseline * open_ratio  -> göz AÇIK
    - EAR <= baseline * closed_ratio -> göz KAPALI
    - aradaki değerler -> göz KISIK
    """

    duration_seconds: float = 3.0
    min_samples: int = 15
    # EAR >= baseline * open_ratio  -> goz acik
    # EAR <= baseline * closed_ratio -> goz kapali
    # Arasi -> goz kisimli (kısık)
    #
    # Pratikte goz kapaliyken EAR, acik goz EAR'inin yaklasik %20–40'i civarina
    # dusuyor. 0.3 degeri bu gercege daha yakin bir alt sinir saglar.
    open_ratio: float = 0.7
    closed_ratio: float = 0.3


@dataclass(frozen=True)
class DrowsinessTiming:
    """
    Zaman eşikleri saniye cinsindendir.
    """

    # Göz en az bu kadar süre kisik/kapali kalirsa uyarı verilir.
    min_squint_duration: float = 1.0
    min_closed_duration: float = 1.0


@dataclass(frozen=True)
class VideoConfig:
    camera_index: int = 0
    frame_width: int = 640
    frame_height: int = 480


@dataclass(frozen=True)
class AlarmConfig:
    """
    Alarm davranışına yönelik parametreler.
    """

    short_alarm_interval: float = 2.0
    long_alarm_interval: float = 1.0
    short_alarm_frequency: int = 800
    short_alarm_duration_ms: int = 200
    long_alarm_frequency: int = 1000
    long_alarm_duration_ms: int = 600


@dataclass(frozen=True)
class EspConfig:
    """
    ESP32 seri haberlesme ayarlari.
    """

    auto_detect: bool = True
    fallback_port: Optional[str] = None
    baud_rate: int = 115200
    write_timeout: float = 0.1
    device_keywords: Tuple[str, ...] = (
        "CP210",
        "CH340",
        "FTDI",
        "USB Serial",
        "Silicon Labs",
    )
    command_normal: str = "NORMAL"
    command_drowsy: str = "DROWSY"
    command_danger: str = "DANGER"

