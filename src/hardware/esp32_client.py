from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import serial
from serial.tools import list_ports

from src.config import EspConfig


@dataclass
class EspConnectionResult:
    connected: bool
    port: Optional[str]
    reason: str


class Esp32Client:
    """
    ESP32 ile seri port haberlesmesini yonetir.
    """

    def __init__(self, config: EspConfig) -> None:
        self._config = config
        self._serial: Optional[serial.Serial] = None
        self._last_command: Optional[str] = None
        self._connected_port: Optional[str] = None

    def connect(self) -> EspConnectionResult:
        port = None
        if self._config.auto_detect:
            port = self._auto_detect_port()

        if port is None and self._config.fallback_port:
            port = self._config.fallback_port

        if port is None:
            return EspConnectionResult(
                connected=False,
                port=None,
                reason="ESP32 portu bulunamadi",
            )

        try:
            self._serial = serial.Serial(
                port=port,
                baudrate=self._config.baud_rate,
                timeout=0.1,
                write_timeout=self._config.write_timeout,
            )
            self._connected_port = port
            self._last_command = None
            return EspConnectionResult(
                connected=True,
                port=port,
                reason="Baglanti basarili",
            )
        except Exception as error:  # pragma: no cover - cihaza bagli
            self._serial = None
            self._connected_port = None
            return EspConnectionResult(
                connected=False,
                port=port,
                reason=f"Baglanti hatasi: {error}",
            )

    def is_connected(self) -> bool:
        return self._serial is not None and self._serial.is_open

    def send_command(self, command: str) -> None:
        """
        Komutu yalnizca baglanti varsa ve son komuttan farkliysa yollar.
        """
        normalized = command.strip().upper()
        if not normalized:
            return

        if normalized == self._last_command:
            return

        if not self.is_connected():
            return

        try:
            assert self._serial is not None
            self._serial.write(f"{normalized}\n".encode("utf-8"))
            self._last_command = normalized
        except Exception:  # pragma: no cover - cihaza bagli
            # Haberlesme hatasi olursa uygulamayi durdurmayiz.
            self._serial = None
            self._connected_port = None

    def close(self) -> None:
        if self._serial is not None:
            try:
                self._serial.close()
            finally:
                self._serial = None
                self._connected_port = None

    def _auto_detect_port(self) -> Optional[str]:
        keywords = tuple(keyword.lower() for keyword in self._config.device_keywords)
        for port_info in list_ports.comports():
            haystack = " ".join(
                [
                    port_info.device or "",
                    port_info.description or "",
                    port_info.manufacturer or "",
                    port_info.hwid or "",
                ]
            ).lower()

            if any(keyword in haystack for keyword in keywords):
                return port_info.device

        return None
