// ESP32 Titreşim Motoru Kontrol Kodu - GÜNCELLENMİŞ
// Komutlar: NORMAL, DROWSY, KISIK, DANGER, TEHLIKE

// Senin bağladığın ve çalışan pin
const int RELAY_PIN = 26; 

// Role modulu LOW sinyaliyle tetikleniyor (active-LOW).
// LED IN=LOW iken yaniyor, IN=HIGH iken sonuyor.
const bool RELAY_ACTIVE_LOW = true;

// Motor kablosu rolenin NC (Normally Closed) terminalinde.
// NC mantigi: bobin BIRAKINCA kontak KAPALI -> motor calisir.
// Bu yuzden "enabled" oldugunda bobini birakmamiz gerekiyor.
const bool MOTOR_ON_NC = true;

enum DriverState {
  STATE_NORMAL,
  STATE_DROWSY,
  STATE_DANGER
};

DriverState currentState = STATE_NORMAL;
unsigned long lastVibrationToggleTime = 0;
bool vibrationOn = false;

// Uykulu durum titreşim deseni (300ms açık, 700ms kapalı)
const unsigned long DROWSY_ON_TIME_MS = 300;
const unsigned long DROWSY_OFF_TIME_MS = 700;

void setup() {
  Serial.begin(115200);
  pinMode(RELAY_PIN, OUTPUT);
  
  // Başlangıçta motor kapalı başlasın
  setVibration(false);

  Serial.println("ESP32 titresim sistemi hazir.");
  Serial.println("Komutlar: NORMAL, DROWSY, KISIK, DANGER, TEHLIKE");
}

void loop() {
  readSerialCommand();
  updateVibrationPattern();
}

void readSerialCommand() {
  if (!Serial.available()) return;

  String command = Serial.readStringUntil('\n');
  command.trim();
  command.toUpperCase();

  if (command == "NORMAL" || command == "STOP") {
    currentState = STATE_NORMAL;
    setVibration(false);
    Serial.println("Durum: NORMAL - titresim kapali");
  }
  else if (command == "DROWSY" || command == "KISIK" || command == "UYKULU") {
    currentState = STATE_DROWSY;
    lastVibrationToggleTime = millis();
    vibrationOn = false;
    Serial.println("Durum: UYKULU - kesikli titresim");
  }
  else if (command == "DANGER" || command == "TEHLIKE") {
    currentState = STATE_DANGER;
    setVibration(true);
    Serial.println("Durum: TEHLIKE - surekli titresim");
  }
}

void updateVibrationPattern() {
  if (currentState == STATE_NORMAL) {
    setVibration(false);
    return;
  }

  if (currentState == STATE_DANGER) {
    setVibration(true);
    return;
  }

  if (currentState == STATE_DROWSY) {
    unsigned long now = millis();
    if (vibrationOn && now - lastVibrationToggleTime >= DROWSY_ON_TIME_MS) {
      setVibration(false);
      lastVibrationToggleTime = now;
    }
    else if (!vibrationOn && now - lastVibrationToggleTime >= DROWSY_OFF_TIME_MS) {
      setVibration(true);
      lastVibrationToggleTime = now;
    }
  }
}

void setVibration(bool enabled) {
  vibrationOn = enabled;

  // NC'ye bagliysak motor "bobin birakinca" calisir, yani mantigi tersine ceviriyoruz.
  bool energizeCoil = MOTOR_ON_NC ? !enabled : enabled;

  // active-LOW role: bobini cekmek icin LOW, birakmak icin HIGH gondeririz.
  if (RELAY_ACTIVE_LOW) {
    digitalWrite(RELAY_PIN, energizeCoil ? LOW : HIGH);
  } else {
    digitalWrite(RELAY_PIN, energizeCoil ? HIGH : LOW);
  }
}