from __future__ import annotations

from src.config import DrowsinessLevel, EspConfig
from src.hardware.esp32_client import Esp32Client
from src.logic.drowsiness_detector import DrowsinessState


class VibrationController:
    """
    Uykululuk seviyesini ESP32 komutlarina cevirir.
    """

    def __init__(self, esp_client: Esp32Client, config: EspConfig) -> None:
        self._esp_client = esp_client
        self._config = config
        self._last_command: str | None = None

    def update(self, state: DrowsinessState) -> None:
        command = self._map_level_to_command(state.level)
        if command == self._last_command:
            return

        self._esp_client.send_command(command)
        self._last_command = command

    def _map_level_to_command(self, level: DrowsinessLevel) -> str:
        if level == DrowsinessLevel.ALERT:
            return self._config.command_normal
        if level == DrowsinessLevel.DROWSY:
            return self._config.command_drowsy
        return self._config.command_danger
