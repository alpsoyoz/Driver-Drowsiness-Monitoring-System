from __future__ import annotations

import time
from typing import List

import cv2

from src.alarm.alarm_controller import AlarmController
from src.config import AlarmConfig, CalibrationConfig, DrowsinessTiming, EspConfig, EyeThresholds, VideoConfig
from src.detection.eye_metrics import classify_eye_status, compute_eye_aspect_ratio
from src.face.mediapipe_face_landmarks import EyeLandmarks, FaceLandmarkDetector
from src.hardware.esp32_client import Esp32Client
from src.hardware.vibration_controller import VibrationController
from src.logic.drowsiness_detector import DrowsinessDetector
from src.video.camera import Camera
from src.visualization.overlay import draw_overlay


def _compute_average_ear(eye_landmarks: EyeLandmarks) -> float:
    left_ear = compute_eye_aspect_ratio(eye_landmarks.left_eye)
    right_ear = compute_eye_aspect_ratio(eye_landmarks.right_eye)
    return (left_ear + right_ear) / 2.0


def _draw_calibration_overlay(frame, progress: float) -> None:
    height, width, _ = frame.shape
    cv2.rectangle(frame, (0, 0), (width, 80), (0, 0, 0), thickness=-1)
    cv2.putText(
        frame,
        "Kalibrasyon: Lutfen normal sekilde kameraya bakin",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        2,
        cv2.LINE_AA,
    )
    cv2.putText(
        frame,
        f"Ilerleme: {int(progress * 100)}%",
        (10, 60),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 255, 255),
        2,
        cv2.LINE_AA,
    )


def _calibrate_thresholds(
    camera: Camera,
    face_detector: FaceLandmarkDetector,
    config: CalibrationConfig,
) -> EyeThresholds:
    print("Kalibrasyon başlatildi. Lütfen yaklaşik 3 saniye boyunca normal bakişla kameraya bakin.")

    start_time = time.time()
    ears: List[float] = []

    while True:
        frame_result = camera.read()
        if frame_result is None:
            continue

        _, frame = frame_result
        now = time.time()
        elapsed = now - start_time
        progress = min(1.0, elapsed / config.duration_seconds)

        eye_landmarks = face_detector.detect_eye_landmarks(frame)
        if eye_landmarks is not None:
            ear = _compute_average_ear(eye_landmarks)
            ears.append(ear)

        _draw_calibration_overlay(frame, progress)
        cv2.imshow("Driver Drowsiness (Vize) - Kalibrasyon", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

        if elapsed >= config.duration_seconds:
            break

    cv2.destroyWindow("Driver Drowsiness (Vize) - Kalibrasyon")

    if len(ears) < config.min_samples:
        print(
            "Kalibrasyon için yeterli veri toplanamadi. Varsayilan eşik değerleri kullanilacak."
        )
        return EyeThresholds()

    baseline_ear = sum(ears) / len(ears)
    open_threshold = baseline_ear * config.open_ratio
    squint_threshold = baseline_ear * config.closed_ratio

    print(
        f"Kalibrasyon tamamlandi. Ortalama EAR={baseline_ear:.3f}, "
        f"open_threshold(baseline*{config.open_ratio})={open_threshold:.3f}, "
        f"squint_threshold(baseline*{config.closed_ratio})={squint_threshold:.3f}"
    )

    return EyeThresholds(open_threshold=open_threshold, squint_threshold=squint_threshold)


def _wait_for_user_ready(camera: Camera) -> bool:
    """
    Kullanici hazir oldugunda kalibrasyonu baslatmak icin bekler.
    'c' tusuna basilirsa True, 'q' tusuna basilirsa False dondurur.
    """
    print(
        "Uygulama acildi. Kamerada kendinizi duzgun gorebileceginiz bir pozisyon alin.\n"
        "Kalibrasyonu baslatmak icin penceredeyken 'c' tusuna basin. Cikmak icin 'q'."
    )

    while True:
        frame_result = camera.read()
        if frame_result is None:
            continue

        _, frame = frame_result

        height, width, _ = frame.shape
        cv2.rectangle(frame, (0, 0), (width, 80), (0, 0, 0), thickness=-1)
        cv2.putText(
            frame,
            "Hazir oldugunuzda 'c' tusuna basin",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )
        cv2.putText(
            frame,
            "Cikmak icin 'q' tusuna basin",
            (10, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 255),
            2,
            cv2.LINE_AA,
        )

        cv2.imshow("Driver Drowsiness (Vize) - Hazirlik", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("c"):
            cv2.destroyWindow("Driver Drowsiness (Vize) - Hazirlik")
            return True
        if key == ord("q"):
            cv2.destroyAllWindows()
            return False


def run() -> None:
    video_config = VideoConfig()
    calibration_config = CalibrationConfig()
    timing = DrowsinessTiming()
    alarm_config = AlarmConfig()
    esp_config = EspConfig()

    camera = Camera(video_config)
    face_detector = FaceLandmarkDetector()
    drowsiness_detector = DrowsinessDetector(timing)
    alarm_controller = AlarmController(alarm_config)
    esp_client = Esp32Client(esp_config)
    vibration_controller = VibrationController(esp_client, esp_config)

    camera.open()
    esp_connection = esp_client.connect()
    if esp_connection.connected:
        print(f"ESP32 baglandi: {esp_connection.port}")
    else:
        print(f"ESP32 bulunamadi. Sadece sesli alarm aktif olacak. Detay: {esp_connection.reason}")

    user_ready = _wait_for_user_ready(camera)
    if not user_ready:
        camera.release()
        face_detector.close()
        esp_client.close()
        return

    thresholds = _calibrate_thresholds(camera, face_detector, calibration_config)

    try:
        while True:
            frame_result = camera.read()
            if frame_result is None:
                continue

            _, frame = frame_result
            timestamp = time.time()

            eye_landmarks = face_detector.detect_eye_landmarks(frame)
            if eye_landmarks is None:
                cv2.imshow("Driver Drowsiness (Vize)", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
                continue

            ear = _compute_average_ear(eye_landmarks)
            eye_status = classify_eye_status(ear, thresholds)
            state = drowsiness_detector.update(eye_status, timestamp)

            alarm_controller.update(state, timestamp)
            vibration_controller.update(state)

            draw_overlay(frame, ear, state)
            cv2.imshow("Driver Drowsiness (Vize)", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        esp_client.send_command(esp_config.command_normal)
        esp_client.close()
        camera.release()
        face_detector.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    run()

