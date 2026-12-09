

const int PIN_LED_VERDE = 4;
const int PIN_LED_ROJO = 6;
const int PIN_BUZZER = 15;  

void setup() {
  Serial.begin(115200);
  pinMode(PIN_LED_VERDE, OUTPUT);
  pinMode(PIN_LED_ROJO, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);

  digitalWrite(PIN_LED_VERDE, LOW);
  digitalWrite(PIN_LED_ROJO, LOW);
  noTone(PIN_BUZZER);
}

void loop() {
  if (Serial.available() > 0) {
    String mensaje = Serial.readStringUntil('\n');
    mensaje.trim();

    if (mensaje == "1") {
      asistenciaValida();
    } else if (mensaje == "0") {
      asistenciaInvalida();
    }
  }
}

void asistenciaValida() {
  digitalWrite(PIN_LED_VERDE, HIGH);
  tone(PIN_BUZZER, 1000);
  delay(300);
  digitalWrite(PIN_LED_VERDE, LOW);
  noTone(PIN_BUZZER);
}

void asistenciaInvalida() {
  for (int i = 0; i < 3; i++) {
    digitalWrite(PIN_LED_ROJO, HIGH);
    tone(PIN_BUZZER, 400);
    delay(150);
    digitalWrite(PIN_LED_ROJO, LOW);
    noTone(PIN_BUZZER);
    delay(150);
  }
}
