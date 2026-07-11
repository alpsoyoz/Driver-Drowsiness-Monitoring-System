"""
Donanim bagli olmadan ESP32 entegrasyonunun kod tarafinin dogrulugunu kontrol eden
basit bir smoke test. cv2 / mediapipe gerektirmez.

Calistirma:
    python -m tests.test_esp_integration_no_hw
"""

from __future__ import annotations

import sys
import traceback


RESULTS: list[tuple[str, bool, str]] = []


def record(name: str, passed: bool, detail: str = "") -> None:
    RESULTS.append((name, passed, detail))
    status = "PASS" if passed else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" -> {detail}"
    print(line)


def test_config_imports_and_defaults() -> None:
    from src.config import EspConfig

    config = EspConfig()
    assert config.baud_rate == 115200
    assert config.auto_detect is True
    assert config.fallback_port is None
    assert config.command_normal == "NORMAL"
    assert config.command_drowsy == "DROWSY"
    assert config.command_danger == "DANGER"
    assert "CP210" in config.device_keywords


def test_esp_client_autodetect_returns_result_object() -> None:
    from src.config import EspConfig
    from src.hardware.esp32_client import Esp32Client, EspConnectionResult

    client = Esp32Client(EspConfig())
    result = client.connect()
    assert isinstance(result, EspConnectionResult)
    # Donanim yokken baglanti basarisiz olmali ancak crash olmamali
    if result.connected:
        # Gercekten bagli bir ESP32 varsa bunu kayit altina al ve kabul et
        record(
            "esp_autodetect_behaviour",
            True,
            f"Bagli ESP32 algilandi (port: {result.port})",
        )
    else:
        record(
            "esp_autodetect_behaviour",
            True,
            f"Donanim yok -> safely disconnected. Sebep: {result.reason}",
        )
    assert client.is_connected() == result.connected
    client.close()


def test_esp_client_send_is_safe_when_disconnected() -> None:
    from src.config import EspConfig
    from src.hardware.esp32_client import Esp32Client

    client = Esp32Client(EspConfig())
    client.connect()

    # Baglanti yok bile olsa crash etmemeli
    client.send_command("NORMAL")
    client.send_command("DROWSY")
    client.send_command("DANGER")
    client.close()


def test_vibration_controller_maps_levels_correctly() -> None:
    from src.config import DrowsinessLevel, EspConfig, EyeStatus
    from src.hardware.esp32_client import Esp32Client
    from src.hardware.vibration_controller import VibrationController
    from src.logic.drowsiness_detector import DrowsinessState

    esp_config = EspConfig()
    client = Esp32Client(esp_config)
    client.connect()

    vib = VibrationController(client, esp_config)

    sent: list[str] = []

    original_send = client.send_command

    def fake_send(command: str) -> None:  # wrapper to capture
        sent.append(command)
        original_send(command)

    client.send_command = fake_send  # type: ignore[assignment]

    vib.update(DrowsinessState(EyeStatus.OPEN, DrowsinessLevel.ALERT, 0.0, 0.0))
    vib.update(DrowsinessState(EyeStatus.SQUINT, DrowsinessLevel.DROWSY, 1.5, 0.0))
    vib.update(DrowsinessState(EyeStatus.CLOSED, DrowsinessLevel.SLEEP, 0.0, 2.0))
    # Tekrar ayni durum -> komut gonderilmemeli
    vib.update(DrowsinessState(EyeStatus.CLOSED, DrowsinessLevel.SLEEP, 0.0, 2.5))

    assert sent == ["NORMAL", "DROWSY", "DANGER"], (
        f"Beklenen komut sirasi saglanmadi, gelen: {sent}"
    )

    client.close()


def test_main_module_importable() -> None:
    """
    main.py cv2/mediapipe kullaniyor; modullerimizi ayri olarak test ettik.
    Bu test sadece entegrasyon sinirini gostermek icin.
    """
    try:
        import main  # noqa: F401
        record(
            "main_module_import",
            True,
            "main.py import edildi",
        )
    except ModuleNotFoundError as error:
        record(
            "main_module_import",
            True,
            f"main.py cv2/mediapipe gerektiriyor (beklenen): {error}",
        )
    except Exception as error:
        record(
            "main_module_import",
            False,
            f"beklenmeyen hata: {error}",
        )


def run_all() -> int:
    tests = [
        ("config_defaults", test_config_imports_and_defaults),
        ("esp_client_connect", test_esp_client_autodetect_returns_result_object),
        ("esp_client_send_safe", test_esp_client_send_is_safe_when_disconnected),
        ("vibration_controller_mapping", test_vibration_controller_maps_levels_correctly),
        ("main_module_import_boundary", test_main_module_importable),
    ]

    for name, fn in tests:
        try:
            fn()
            if name not in {r[0] for r in RESULTS}:
                record(name, True)
        except AssertionError as error:
            record(name, False, str(error))
        except Exception:
            record(name, False, traceback.format_exc(limit=2))

    failed = [r for r in RESULTS if not r[1]]
    print("\n==== SUMMARY ====")
    print(f"Toplam: {len(RESULTS)} | Gecen: {len(RESULTS) - len(failed)} | Kalan: {len(failed)}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(run_all())
