# Sürücü Uykululuk Tespit Sistemi (Vize + ESP32 Titreşim)

Bu proje, araç içi kameradan alınan görüntü ile **sürücünün göz durumuna** bakarak uykululuk tespiti yapmayı amaçlar. Sistem, göz tabanlı durum tespiti sonrası hem **sesli alarm** hem de **ESP32 + titreşim motoru** ile fiziksel uyarı verebilir.

## Özellikler

- Kameradan gerçek zamanlı görüntü alma
- MediaPipe Face Mesh ile yüz ve göz landmark tespiti
- Göz Aspect Ratio (EAR) hesaplama
- Göz durumu sınıfları:
  - Açık
  - Kısık (yarı kapalı)
  - Kapalı
- Kullanıcıya özel EAR kalibrasyonu (3 saniye)
- Zaman tabanlı uykululuk mantığı (1 saniye eşik)
- Durum bilgisini ekranda renkli olarak gösterme
- Sesli alarm (winsound)
- ESP32 seri port entegrasyonu:
  - `DROWSY` için kesikli titreşim
  - `DANGER` için sürekli titreşim
  - ESP32 bağlı değilse sistem sesli alarmla çalışmaya devam eder

## Kurulum

Python 3.9+ kullanmanız tavsiye edilir.

```bash
pip install -r requirements.txt
```

## Çalıştırma

```bash
python main.py
```

## ESP32 Donanım Bağlantısı

- `ESP32 GPIO26` -> Röle `IN`
- `ESP32 GND` -> Röle `GND`
- `ESP32 5V/VIN` -> Röle `VCC` (modül destekliyorsa 3.3V de kullanılabilir)
- `Pil +` -> Röle `COM`
- `Röle NO` -> Titreşim motoru `+`
- `Motor -` -> `Pil -`

Not: Röle modülü LOW trigger ise Arduino kodundaki `RELAY_ACTIVE_LOW = true` kalmalıdır.

## ESP32 Kodunu Yükleme

- Arduino kodu: `arduino/vibration_controller/vibration_controller.ino`
- Kart: ESP32
- Baud rate: `115200`
- Serial komutları:
  - `NORMAL`: titreşim kapalı
  - `DROWSY`: kesikli titreşim
  - `DANGER`: sürekli titreşim

Python uygulaması bu komutları otomatik gönderir.

## Mimarinin Özeti

- `main.py`: Uygulamanın giriş noktası, tüm bileşenleri birbirine bağlar.
- `src/config.py`: Eşikler ve zaman parametreleri gibi yapılandırma sınıfları.
- `src/video/camera.py`: Kameradan kare okuma soyutlaması.
- `src/face/mediapipe_face_landmarks.py`: MediaPipe kullanarak yüz/göz landmark tespiti.
- `src/detection/eye_metrics.py`: EAR hesapları gibi metrik fonksiyonları.
- `src/logic/drowsiness_detector.py`: EAR ve zaman bilgisine göre uykululuk durumu kararı.
- `src/alarm/alarm_controller.py`: Uykululuk durumuna göre uygun alarmın çalınmasını yönetir.
- `src/hardware/esp32_client.py`: ESP32 seri port bağlantısı ve komut gönderimi.
- `src/hardware/vibration_controller.py`: Uykululuk durumunu titreşim komutuna çevirir.
- `src/visualization/overlay.py`: Kamera görüntüsü üzerine durum bilgisinin çizilmesi.

